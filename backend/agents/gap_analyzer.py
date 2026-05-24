"""
Agent 3 – Gap Analyzer
Compares extracted parameters against standard reference ranges and identifies
critical/warning deviations using Claude for nuanced clinical interpretation.
"""
import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from graph.state import MedicalAnalysisState
from utils.reference_ranges import get_reference_ranges_summary

_llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0,
    max_tokens=8192,
)

SYSTEM_PROMPT = """You are a clinical pathologist analyzing lab results.
Given a list of lab parameters with their values and a reference database,
identify parameters that are OUTSIDE normal range.

Classify each deviation:
- severity "critical"  → value is significantly outside range (>25% deviation OR clinically dangerous)
- severity "warning"   → mild deviation (5-25% outside range)

Return ONLY valid JSON – no markdown, no prose:
{
  "critical_gaps": [
    {
      "parameter": "<SHORT_KEY>",
      "full_name": "<test name>",
      "value": "<value with unit>",
      "unit": "<unit>",
      "normal_range": "<low-high unit>",
      "deviation_direction": "HIGH|LOW",
      "severity": "critical|warning",
      "percentage_deviation": <number or null>,
      "organ_system": "<organ system>",
      "description": "<1-2 sentence clinical interpretation>"
    }
  ]
}

Rules:
- Only include parameters that are outside normal range.
- If the reference range is not in the database, use clinical judgment from the report's own flags.
- Be clinically accurate and conservative; do not over-alarm.
- percentage_deviation = abs((value - nearest_limit) / nearest_limit) * 100, or null if not numeric.
"""


def gap_analyzer_node(state: MedicalAnalysisState) -> dict:
    if state.get("error"):
        return {"processing_steps": ["gap_analyzer: skipped due to prior error"]}

    parameters = state.get("parameters", [])
    if not parameters:
        return {
            "critical_gaps": [],
            "processing_steps": ["gap_analyzer: no parameters to analyze"],
        }

    ref_summary = get_reference_ranges_summary()
    params_json = json.dumps(parameters, indent=2)

    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"REFERENCE RANGES DATABASE:\n{ref_summary}\n\n"
                    f"PATIENT PARAMETERS:\n{params_json}\n\n"
                    "Identify all parameters outside normal range."
                )
            ),
        ]
        response = _llm.invoke(messages)
        raw = response.content.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        parsed = json.loads(raw)
        critical_gaps = parsed.get("critical_gaps", [])

        return {
            "critical_gaps": critical_gaps,
            "error": None,
            "processing_steps": [
                f"gap_analyzer: found {len(critical_gaps)} deviation(s)"
            ],
        }

    except json.JSONDecodeError as exc:
        return {
            "critical_gaps": [],
            "error": f"Gap analysis JSON parse error: {exc}",
            "processing_steps": [f"gap_analyzer: JSON parse error – {exc}"],
        }
    except Exception as exc:
        return {
            "critical_gaps": [],
            "error": f"Gap analyzer error: {exc}",
            "processing_steps": [f"gap_analyzer: exception – {exc}"],
        }
