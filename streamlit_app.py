import sys
import pathlib
import asyncio
import os

# Make backend packages importable from repo root
sys.path.insert(0, str(pathlib.Path(__file__).parent / "backend"))

import streamlit as st

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="MedAnalyzer",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject API key before importing agents (they init the client at import) ───
os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]

# ── Global font & typography ──────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

h1 { font-size: 2rem !important; font-weight: 700 !important; letter-spacing: -0.03em !important; }
h2 { font-size: 1.35rem !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
h3 { font-size: 1.1rem !important; font-weight: 600 !important; }

/* Metric cards — smaller so long names don't truncate */
[data-testid="stMetricLabel"] {
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.07em !important;
    text-transform: uppercase !important;
    color: #6b7280 !important;
}
[data-testid="stMetricValue"] {
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    white-space: normal !important;
    word-break: break-word !important;
}

/* Tab labels */
[data-testid="stTab"] p { font-weight: 500 !important; }

/* Sidebar title */
[data-testid="stSidebar"] h1 { font-size: 1.3rem !important; }

/* Tighten caption / small text */
[data-testid="stCaptionContainer"] p {
    font-size: 0.78rem !important;
    line-height: 1.5 !important;
    color: #6b7280 !important;
}

/* Border cards — slightly more padding */
[data-testid="stVerticalBlockBorderWrapper"] {
    padding: 4px 4px !important;
}
</style>
""", unsafe_allow_html=True)

from graph.medical_graph import run_medical_analysis  # type: ignore[import]  # noqa: E402


# ── Helpers ───────────────────────────────────────────────────────────────────

_STATUS_COLOURS = {"high": "🔴", "low": "🔵", "normal": "🟢", "unknown": "⚪"}
_SEVERITY_COLOURS = {"critical": "🔴", "warning": "🟡"}
_PRIORITY_COLOURS = {"high": "🔴", "medium": "🟡", "low": "🟢"}
_CATEGORY_ICONS = {"diet": "🥗", "lifestyle": "🏃", "medication": "💊", "tests": "🧪"}


def _render_patient_info(info: dict) -> None:
    cols = st.columns(5)
    fields = [
        ("Name", info.get("name", "—")),
        ("Age", info.get("age", "—")),
        ("Gender", info.get("gender", "—").capitalize()),
        ("Report Date", info.get("report_date", "—")),
        ("Lab / Hospital", info.get("lab_name", "—")),
    ]
    for col, (label, value) in zip(cols, fields):
        col.metric(label, value)


def _render_critical_gaps(gaps: list) -> None:
    if not gaps:
        st.success("No critical deviations detected — all parameters appear within normal range.")
        return

    for gap in gaps:
        severity = gap.get("severity", "warning")
        icon = _SEVERITY_COLOURS.get(severity, "🟡")
        direction = gap.get("deviation_direction", "")
        arrow = "▲" if direction == "HIGH" else "▼"

        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            c1.markdown(
                f"<span style='font-size:0.95rem;font-weight:600'>{icon} {gap.get('full_name', gap.get('parameter', ''))}</span><br>"
                f"<span style='font-size:0.75rem;color:#6b7280'>{gap.get('organ_system','')}</span>",
                unsafe_allow_html=True,
            )
            # value already contains the unit per LLM output format — don't append unit again
            c2.markdown(
                f"<span style='font-size:0.78rem;color:#6b7280'>VALUE</span><br>"
                f"<span style='font-size:0.92rem;font-weight:500'>{gap.get('value', '')}</span>",
                unsafe_allow_html=True,
            )
            c3.markdown(
                f"<span style='font-size:0.78rem;color:#6b7280'>NORMAL</span><br>"
                f"<span style='font-size:0.92rem;font-weight:500'>{gap.get('normal_range', '—')}</span>",
                unsafe_allow_html=True,
            )
            pct = gap.get("percentage_deviation")
            pct_str = f"{pct:.1f}%" if pct is not None else "—"
            c4.markdown(
                f"<span style='font-size:0.78rem;color:#6b7280'>{arrow} DEVIATION</span><br>"
                f"<span style='font-size:0.92rem;font-weight:500'>{pct_str}</span><br>"
                f"<span style='font-size:0.72rem;color:#9ca3af'>{severity.upper()}</span>",
                unsafe_allow_html=True,
            )
            st.caption(gap.get("description", ""))


def _render_recommendations(recs: list) -> None:
    if not recs:
        st.info("No specific recommendations — all parameters within range.")
        return

    by_category: dict[str, list] = {}
    for r in recs:
        by_category.setdefault(r.get("category", "other"), []).append(r)

    for cat, items in by_category.items():
        icon = _CATEGORY_ICONS.get(cat, "📌")
        st.subheader(f"{icon} {cat.capitalize()}")
        for r in items:
            priority = r.get("priority", "medium")
            p_icon = _PRIORITY_COLOURS.get(priority, "🟡")
            with st.container(border=True):
                st.markdown(
                    f"{p_icon} **{r.get('gap_parameter', '')}** — "
                    f"<span style='font-size:0.85em;color:grey'>{r.get('timeframe','')}</span>",
                    unsafe_allow_html=True,
                )
                st.write(r.get("recommendation", ""))


def _render_parameters(params: list) -> None:
    if not params:
        st.info("No parameters extracted.")
        return

    import pandas as pd

    rows = []
    for p in params:
        status = p.get("status", "unknown")
        rows.append({
            "Status": _STATUS_COLOURS.get(status, "⚪") + " " + status,
            "Test": p.get("full_name", p.get("name", "")),
            "Value": p.get("value", ""),
            "Unit": p.get("unit", ""),
            "Reference Range": p.get("reference_range", ""),
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("🩺 MedAnalyzer")
    st.caption("AI-powered blood report analysis")
    st.divider()
    st.info(
        "**Disclaimer:** This tool is for informational purposes only. "
        "Always consult a qualified healthcare professional before making health decisions.",
        icon="⚠️",
    )
    st.divider()
    # Processing log filled in after analysis
    log_placeholder = st.empty()


# ── Main ──────────────────────────────────────────────────────────────────────

st.title("Understand Your Health Report")
st.write("Upload a blood-test PDF and our multi-agent AI will identify critical deviations "
         "and give you clear, actionable recommendations.")

uploaded = st.file_uploader(
    "Drop your lab report here",
    type=["pdf"],
    help="PDF up to 20 MB. Text-based or scanned reports are both supported.",
)

if uploaded is not None:
    pdf_bytes = uploaded.read()

    if len(pdf_bytes) == 0:
        st.error("The uploaded file is empty. Please upload a valid PDF.")
        st.stop()

    if len(pdf_bytes) > 20 * 1024 * 1024:
        st.error("File exceeds the 20 MB limit.")
        st.stop()

    with st.spinner("Analyzing your report through 5 AI agents — this takes 30–60 seconds…"):
        result = asyncio.run(run_medical_analysis(pdf_bytes, uploaded.name))

    if result.get("status") == "error":
        st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
        st.stop()

    # ── Processing log in sidebar ─────────────────────────────────────────────
    steps = result.get("processing_steps", [])
    with log_placeholder.container():
        st.markdown("**Pipeline log**")
        for step in steps:
            st.caption(f"• {step}")

    # ── Summary banner ────────────────────────────────────────────────────────
    summary = result.get("summary", "")
    if summary:
        st.info(summary, icon="📋")

    # ── Patient info ──────────────────────────────────────────────────────────
    patient = result.get("patient_info", {})
    if any(patient.values()):
        st.subheader("Patient Information")
        _render_patient_info(patient)
        st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    gaps = result.get("critical_gaps", [])
    recs = result.get("recommendations", [])
    params = result.get("parameters", [])

    tab_gaps, tab_recs, tab_params = st.tabs([
        f"🔴 Critical Gaps ({len(gaps)})",
        f"💡 Recommendations ({len(recs)})",
        f"📊 All Parameters ({len(params)})",
    ])

    with tab_gaps:
        _render_critical_gaps(gaps)

    with tab_recs:
        _render_recommendations(recs)

    with tab_params:
        _render_parameters(params)
