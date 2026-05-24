"""
LangGraph multi-agent pipeline for medical report analysis.

Graph topology (linear pipeline with gap reflection and early-exit on error):

  START
    │
    ▼
  pdf_extractor          Agent 1 – pdfplumber / Claude Vision extraction
    │
    ▼
  medical_parser         Agent 2 – Claude: extract structured parameters
    │
    ▼
  gap_analyzer           Agent 3 – Claude: identify critical deviations
    │
    ▼
  gap_reflector          Reflect  – Claude: review & correct gap analysis
    │
    ▼
  recommendation_agent   Agent 4 – Claude: generate recommendations
    │
    ▼
  END
"""
from langgraph.graph import StateGraph, END
from graph.state import MedicalAnalysisState
from agents.pdf_extractor import pdf_extractor_node
from agents.medical_parser import medical_parser_node
from agents.gap_analyzer import gap_analyzer_node
from agents.gap_reflector import gap_reflector_node
from agents.recommendation_agent import recommendation_agent_node


def _should_continue(state: MedicalAnalysisState) -> str:
    """Route to END early if an unrecoverable error occurred."""
    return "end" if state.get("error") else "continue"


def _build_graph():
    graph = StateGraph(MedicalAnalysisState)

    # ── Register nodes ───────────────────────────────────────────────────────
    graph.add_node("pdf_extractor", pdf_extractor_node)
    graph.add_node("medical_parser", medical_parser_node)
    graph.add_node("gap_analyzer", gap_analyzer_node)
    graph.add_node("gap_reflector", gap_reflector_node)
    graph.add_node("recommendation_agent", recommendation_agent_node)

    # ── Edges ────────────────────────────────────────────────────────────────
    graph.set_entry_point("pdf_extractor")

    # After extraction: continue to parser, or bail on error
    graph.add_conditional_edges(
        "pdf_extractor",
        _should_continue,
        {"continue": "medical_parser", "end": END},
    )

    # After parsing: continue to gap analysis, or bail on error
    graph.add_conditional_edges(
        "medical_parser",
        _should_continue,
        {"continue": "gap_analyzer", "end": END},
    )

    # After gap analysis: always reflect (even if 0 gaps found)
    graph.add_edge("gap_analyzer", "gap_reflector")

    # Gap reflection never sets error — always continues to recommendations
    graph.add_edge("gap_reflector", "recommendation_agent")

    graph.add_edge("recommendation_agent", END)

    return graph.compile()


# Singleton – compiled once at import time
_pipeline = _build_graph()


async def run_medical_analysis(pdf_bytes: bytes, file_name: str) -> dict:
    """Entry point called by FastAPI; returns a serialisable result dict."""
    initial_state: MedicalAnalysisState = {
        "pdf_bytes": pdf_bytes,
        "file_name": file_name,
        "pdf_text": "",
        "patient_info": {},
        "parameters": [],
        "critical_gaps": [],
        "recommendations": [],
        "summary": "",
        "error": None,
        "processing_steps": [f"pipeline_start: processing '{file_name}'"],
    }

    final_state = await _pipeline.ainvoke(initial_state)

    # Strip raw bytes before returning to the API layer
    return {
        "status": "error" if final_state.get("error") else "success",
        "file_name": final_state["file_name"],
        "patient_info": final_state.get("patient_info", {}),
        "parameters": final_state.get("parameters", []),
        "critical_gaps": final_state.get("critical_gaps", []),
        "recommendations": final_state.get("recommendations", []),
        "summary": final_state.get("summary", ""),
        "error": final_state.get("error"),
        "processing_steps": final_state.get("processing_steps", []),
    }
