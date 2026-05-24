"""
Agent 2 – Medical Parser
Sends raw PDF text to Claude and asks it to extract structured lab parameters
plus basic patient information.
"""
import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from graph.state import MedicalAnalysisState

_llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0,
    max_tokens=8192,
)

SYSTEM_PROMPT = """You are a medical data extraction expert.
Your job is to read a medical lab report and extract:
1. Patient information (name, age, gender, date of report, lab/hospital name).
2. All lab test parameters with their measured values, units, and reference ranges
   (as printed in the report, if available).

Return ONLY valid JSON in this exact format – no prose, no markdown fences:
{
  "patient_info": {
    "name": "...",
    "age": "...",
    "gender": "male|female|unknown",
    "report_date": "...",
    "lab_name": "..."
  },
  "parameters": [
    {
      "name": "<SHORT_KEY>",
      "full_name": "<human-readable test name>",
      "value": "<numeric value as string>",
      "unit": "<unit>",
      "reference_range": "<low-high or text from report, empty string if not found>",
      "status": "normal|high|low|unknown"
    }
  ]
}

Rules:
- Use uppercase SHORT_KEY names matching common abbreviations
  (e.g. ALT, HEMOGLOBIN, HBA1C, TSH).
- If a value or unit is missing, use an empty string "".
- Do not fabricate values; only report what is in the document.
- status should reflect the report's own flags (H/L/Normal) if present,
  otherwise use "unknown".
"""


def medical_parser_node(state: MedicalAnalysisState) -> dict:
    if state.get("error"):
        return {"processing_steps": ["medical_parser: skipped due to prior error"]}

    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=f"Extract all lab parameters from the following report text:\n\n"
                        f"{state['pdf_text'][:12000]}"  # stay within context limits
            ),
        ]
        response = _llm.invoke(messages)
        raw = response.content.strip()

        # Strip accidental markdown fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        parsed = json.loads(raw)
        patient_info = parsed.get("patient_info", {})
        parameters = parsed.get("parameters", [])

        return {
            "patient_info": patient_info,
            "parameters": parameters,
            "error": None,
            "processing_steps": [
                f"medical_parser: extracted {len(parameters)} parameters, "
                f"patient={patient_info.get('name', 'unknown')}"
            ],
        }

    except json.JSONDecodeError as exc:
        return {
            "patient_info": {},
            "parameters": [],
            "error": f"Failed to parse medical parameters: {exc}",
            "processing_steps": [f"medical_parser: JSON parse error – {exc}"],
        }
    except Exception as exc:
        return {
            "patient_info": {},
            "parameters": [],
            "error": f"Medical parser error: {exc}",
            "processing_steps": [f"medical_parser: exception – {exc}"],
        }
