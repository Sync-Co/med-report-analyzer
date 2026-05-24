"""
Agent 4 – Recommendation Generator
For each critical/warning gap, Claude generates actionable recommendations
across diet, lifestyle, medication (advisory only), and follow-up tests.
"""
import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from graph.state import MedicalAnalysisState

_llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0.2,   # slight creativity for recommendation variety
    max_tokens=6000,
)

SYSTEM_PROMPT = """You are a preventive-health advisor working alongside a doctor.
Given a list of abnormal lab findings, generate practical, evidence-based recommendations
to help the patient improve their health.

For EACH abnormal finding produce recommendations in these categories where relevant:
- diet         → specific foods to eat / avoid
- lifestyle    → exercise, sleep, stress, habits
- medication   → OTC supplements or prescription hints (always advise consulting a doctor)
- tests        → follow-up investigations or monitoring schedule

Return ONLY valid JSON – no markdown, no prose:
{
  "recommendations": [
    {
      "gap_parameter": "<SHORT_KEY>",
      "category": "diet|lifestyle|medication|tests",
      "recommendation": "<specific, actionable advice in 1-3 sentences>",
      "priority": "high|medium|low",
      "timeframe": "<e.g. 'immediately', 'within 2 weeks', 'within 3 months'>"
    }
  ],
  "summary": "<2-3 sentence overall health summary for this patient>"
}

Rules:
- Be specific, practical, and empathetic.
- Never say a diagnosis is confirmed; say 'may indicate' or 'suggests'.
- Always recommend consulting a physician before starting medications.
- Order by priority (high first).
"""


def recommendation_agent_node(state: MedicalAnalysisState) -> dict:
    if state.get("error"):
        return {"processing_steps": ["recommendation_agent: skipped due to prior error"]}

    critical_gaps = state.get("critical_gaps", [])
    if not critical_gaps:
        return {
            "recommendations": [],
            "summary": (
                "All measured parameters appear to be within normal ranges. "
                "Continue maintaining a healthy diet and active lifestyle. "
                "Schedule regular annual checkups."
            ),
            "processing_steps": ["recommendation_agent: no gaps found – all normal"],
        }

    gaps_json = json.dumps(critical_gaps, indent=2)
    patient = state.get("patient_info", {})
    patient_context = (
        f"Patient: {patient.get('name', 'Unknown')}, "
        f"Age: {patient.get('age', 'Unknown')}, "
        f"Gender: {patient.get('gender', 'unknown')}"
    )

    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"{patient_context}\n\n"
                    f"ABNORMAL FINDINGS:\n{gaps_json}\n\n"
                    "Generate recommendations and an overall summary."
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
        recommendations = parsed.get("recommendations", [])
        summary = parsed.get("summary", "")

        return {
            "recommendations": recommendations,
            "summary": summary,
            "error": None,
            "processing_steps": [
                f"recommendation_agent: generated {len(recommendations)} recommendation(s)"
            ],
        }

    except json.JSONDecodeError as exc:
        return {
            "recommendations": [],
            "summary": "",
            "error": f"Recommendation JSON parse error: {exc}",
            "processing_steps": [f"recommendation_agent: JSON parse error – {exc}"],
        }
    except Exception as exc:
        return {
            "recommendations": [],
            "summary": "",
            "error": f"Recommendation agent error: {exc}",
            "processing_steps": [f"recommendation_agent: exception – {exc}"],
        }
