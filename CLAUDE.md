# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A full-stack medical report analyzer: users upload a blood-test PDF, and a 5-node LangGraph pipeline extracts, parses, analyzes, reflects, and generates recommendations using Claude. Backend is FastAPI + LangGraph; frontend is React + TypeScript + Vite.

## Commands

### Backend

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Copy .env.example to .env and add ANTHROPIC_API_KEY
uvicorn main:app --reload --port 8000
```

API docs: `http://localhost:8000/docs` · Health check: `GET /health`

### Frontend

```powershell
cd frontend
npm install
npm run dev       # dev server on :5173
npm run build     # tsc && vite build
npm run preview
```

### Environment

Only `ANTHROPIC_API_KEY` is required (`backend/.env`, see `backend/.env.example`).

## Architecture

### LangGraph Pipeline (`backend/graph/`)

5-node `StateGraph` defined in [backend/graph/medical_graph.py](backend/graph/medical_graph.py). Shared state is `MedicalAnalysisState` TypedDict in [backend/graph/state.py](backend/graph/state.py).

```
pdf_extractor → medical_parser → gap_analyzer → gap_reflector → recommendation_agent
```

- **pdf_extractor** ([agents/pdf_extractor.py](backend/agents/pdf_extractor.py)): Extracts text/tables with `pdfplumber`. If no text layer is found (scanned PDF), falls back to Claude Vision OCR via `pymupdf` — renders up to 20 pages at 144 DPI and sends them to `claude-sonnet-4-6`. No LLM call for text-based PDFs.
- **medical_parser** ([agents/medical_parser.py](backend/agents/medical_parser.py)): Claude call that turns raw text (truncated to 12 000 chars) into structured `Parameter` objects (name, full_name, value, unit, reference_range, status).
- **gap_analyzer** ([agents/gap_analyzer.py](backend/agents/gap_analyzer.py)): Claude call that identifies `CriticalGap` deviations by comparing extracted parameters against [utils/reference_ranges.py](backend/utils/reference_ranges.py). Classifies severity as `critical` (>25% deviation or clinically dangerous) or `warning` (5–25%).
- **gap_reflector** ([agents/gap_reflector.py](backend/agents/gap_reflector.py)): Two-agent self-reflection loop (configurable via `_MAX_ITERATIONS`, default 1). A separate **Reviewer** LLM audits the gap list and produces structured feedback; a **Generator** LLM revises the output against that feedback. Both maintain growing chat histories across iterations. Never sets `error` — always passes through to recommendations.
- **recommendation_agent** ([agents/recommendation_agent.py](backend/agents/recommendation_agent.py)): Claude call (`temperature=0.2`) that produces categorized recommendations (diet, lifestyle, medication, tests) and an overall `summary` string.

### Routing / error handling

Conditional edges exit to `END` early if `pdf_extractor` or `medical_parser` sets `state["error"]`. After `gap_analyzer`, the graph always proceeds through `gap_reflector` to `recommendation_agent`. If a node catches an exception it sets `state["error"]` and appends to `processing_steps`; downstream nodes check `state.get("error")` and skip.

### State Schema (`MedicalAnalysisState`)

```
pdf_bytes, file_name          # input
pdf_text, patient_info        # after extraction / parsing
parameters                    # List[Parameter] — all extracted lab values
critical_gaps                 # List[CriticalGap] — deviations, refined by reflector
recommendations               # List[Recommendation]
summary, error                # output
processing_steps              # Annotated[List[str], add] — audit log, appended per node
```

### Backend API (`backend/main.py`)

- `GET  /health` — liveness probe, returns model name.
- `POST /api/analyze` — multipart/form-data, field `file`. Validates `.pdf` extension and 20 MB limit, then calls `run_medical_analysis()`. Returns the full state dict (minus `pdf_bytes`) with a `status` field (`"success"` or `"error"`). CORS allows `localhost:5173`, `localhost:3000`, and `127.0.0.1:5173`.

### Frontend (`frontend/src/`)

- [App.tsx](frontend/src/App.tsx): top-level state machine (`idle → loading → result | error`).
- [api/client.ts](frontend/src/api/client.ts): Axios instance pointing to `http://localhost:8000`.
- [types/index.ts](frontend/src/types/index.ts): TypeScript interfaces mirroring the backend schema (`PatientInfo`, `Parameter`, `CriticalGap`, `Recommendation`, `AnalysisResult`).
- Components in [components/](frontend/src/components/) are purely presentational, one per result section.

### LLM Configuration

All agents use `ChatAnthropic(model="claude-sonnet-4-6")`. Structured-extraction agents (parser, gap_analyzer, gap_reflector) use `temperature=0`; recommendation_agent uses `temperature=0.2`. All agents strip markdown fences before JSON parsing.

### Reference Data

[utils/reference_ranges.py](backend/utils/reference_ranges.py) is the sole source of truth for normal ranges — 48+ parameters with gender-specific ranges, units, organ systems, and clinical significance. `get_reference_ranges_summary()` serialises it for LLM prompts.
