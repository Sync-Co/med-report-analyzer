from typing import Optional, List
from typing_extensions import TypedDict, Annotated
from operator import add


class Parameter(TypedDict):
    name: str
    value: str
    unit: str
    reference_range: str
    status: str          # normal | high | low | unknown


class CriticalGap(TypedDict):
    parameter: str
    full_name: str
    value: str
    unit: str
    normal_range: str
    deviation_direction: str   # HIGH | LOW
    severity: str              # critical | warning
    percentage_deviation: Optional[float]
    organ_system: str
    description: str


class Recommendation(TypedDict):
    gap_parameter: str
    category: str        # diet | lifestyle | medication | tests
    recommendation: str
    priority: str        # high | medium | low
    timeframe: str


class MedicalAnalysisState(TypedDict):
    # ── Input ────────────────────────────────────────────────────────────────
    pdf_bytes: bytes
    file_name: str

    # ── Intermediate ─────────────────────────────────────────────────────────
    pdf_text: str
    patient_info: dict                  # name, age, gender, date, lab name …

    # ── Analysis ─────────────────────────────────────────────────────────────
    parameters: List[Parameter]         # all extracted parameters
    critical_gaps: List[CriticalGap]    # deviations from normal
    recommendations: List[Recommendation]

    # ── Output ───────────────────────────────────────────────────────────────
    summary: str
    error: Optional[str]
    processing_steps: Annotated[List[str], add]   # audit log, appended per node
