"""
True two-agent reflection for gap_analyzer.

Each iteration makes two separate LLM calls:
  1. Reviewer call  (Agent 2) — reads current output, produces ONLY feedback
  2. Generator call (Agent 1) — reads full history + new feedback, produces ONLY revised output

Both agents maintain their own growing chat histories across iterations.
"""
import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from graph.state import MedicalAnalysisState
from agents.gap_analyzer import SYSTEM_PROMPT as GENERATOR_SYSTEM_PROMPT
from utils.reference_ranges import get_reference_ranges_summary

_MAX_ITERATIONS = 1

# Agent 1 — Generator (same prompt as gap_analyzer, produces revised gaps only)
_generator_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0, max_tokens=8192)

# Agent 2 — Reviewer (separate prompt, produces feedback only — never a revised output)
_reviewer_llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0, max_tokens=4096)

_REVIEWER_SYSTEM_PROMPT = """You are a senior clinical pathologist whose ONLY job is to review
gap analyses produced by another AI agent and provide precise, actionable feedback.

You do NOT produce a revised analysis. You ONLY identify problems.

Look for:
- Parameters outside normal range that were completely missed
- Severity under-classified (should be "critical" but marked "warning", or missing entirely)
- Severity over-classified (normal value flagged as abnormal)
- Wrong deviation_direction (HIGH vs LOW reversed)
- Incorrect percentage_deviation calculation
- Clinically inaccurate or misleading descriptions

Return ONLY valid JSON – no markdown, no prose:
{
  "feedback": [
    "<specific issue — include parameter name and exactly what is wrong>"
  ]
}

If the analysis is correct and complete, return: {"feedback": ["No issues found"]}
"""

_GENERATOR_REVISION_PROMPT = """\
A clinical reviewer examined your analysis and found the following issues:

{feedback}

Revise your analysis to address every point above.
Return ONLY valid JSON with the complete corrected list – no markdown, no prose:
{{
  "critical_gaps": []
}}"""


def _strip_fences(raw: str) -> str:
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return raw.strip()


def gap_reflector_node(state: MedicalAnalysisState) -> dict:
    if state.get("error"):
        return {"processing_steps": ["gap_reflector: skipped due to prior error"]}

    parameters = state.get("parameters", [])
    current_gaps = state.get("critical_gaps", [])

    if not parameters:
        return {"processing_steps": ["gap_reflector: skipped – no parameters available"]}

    try:
        ref_summary = get_reference_ranges_summary()
        params_json = json.dumps(parameters, indent=2)

        # ── Agent 2 (Reviewer) — conversation history ─────────────────────────
        # Starts with the first output to review
        reviewer_messages = [
            SystemMessage(content=_REVIEWER_SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"PATIENT PARAMETERS:\n{params_json}\n\n"
                    f"REFERENCE RANGES:\n{ref_summary}\n\n"
                    f"GAP ANALYSIS TO REVIEW:\n"
                    f"{json.dumps({'critical_gaps': current_gaps}, indent=2)}\n\n"
                    "Identify all issues with this analysis."
                )
            ),
        ]

        # ── Agent 1 (Generator) — conversation history ────────────────────────
        # Seeded with the original generation turn from gap_analyzer
        original_input = (
            f"REFERENCE RANGES DATABASE:\n{ref_summary}\n\n"
            f"PATIENT PARAMETERS:\n{params_json}\n\n"
            "Identify all parameters outside normal range."
        )
        generator_messages = [
            SystemMessage(content=GENERATOR_SYSTEM_PROMPT),
            HumanMessage(content=original_input),
            AIMessage(content=json.dumps({"critical_gaps": current_gaps}, indent=2)),
        ]

        all_feedback: list[str] = []
        iterations_run = 0

        for iteration in range(1, _MAX_ITERATIONS + 1):
            iterations_run = iteration

            # ── Step 1: Agent 2 (Reviewer) call ──────────────────────────────
            reviewer_raw = _strip_fences(
                _reviewer_llm.invoke(reviewer_messages).content.strip()
            )
            feedback: list[str] = json.loads(reviewer_raw).get("feedback", [])
            issues_found = [f for f in feedback if f.lower() != "no issues found"]

            # Reviewer is satisfied — stop
            if not issues_found:
                break

            all_feedback.extend(issues_found)
            feedback_text = "\n".join(f"- {f}" for f in issues_found)

            # ── Step 2: Agent 1 (Generator) revision call ─────────────────────
            generator_messages.append(
                HumanMessage(
                    content=_GENERATOR_REVISION_PROMPT.format(feedback=feedback_text)
                )
            )
            generator_raw = _strip_fences(
                _generator_llm.invoke(generator_messages).content.strip()
            )
            current_gaps = json.loads(generator_raw).get("critical_gaps", current_gaps)

            # Grow generator history with its revision
            generator_messages.append(AIMessage(content=generator_raw))

            # Grow reviewer history: append its feedback + the new output to review
            reviewer_messages.append(AIMessage(content=reviewer_raw))
            reviewer_messages.append(
                HumanMessage(
                    content=(
                        f"The generator revised its analysis based on your feedback.\n\n"
                        f"REVISED ANALYSIS:\n"
                        f"{json.dumps({'critical_gaps': current_gaps}, indent=2)}\n\n"
                        "Are there any remaining issues?"
                    )
                )
            )

        step = (
            f"gap_reflector: {iterations_run} iteration(s), "
            f"{len(all_feedback)} issue(s) corrected"
            if all_feedback
            else f"gap_reflector: {iterations_run} iteration(s), reviewer found no issues"
        )

        return {
            "critical_gaps": current_gaps,
            "processing_steps": [step],
        }

    except json.JSONDecodeError as exc:
        return {
            "processing_steps": [f"gap_reflector: JSON parse error, keeping original – {exc}"],
        }
    except Exception as exc:
        return {
            "processing_steps": [f"gap_reflector: exception, keeping original – {exc}"],
        }
