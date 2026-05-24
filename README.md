# Medical Report Analyzer

AI-powered health report analysis using **LangGraph multi-agent** pipeline,
**FastAPI** backend, and **React** frontend.

## Architecture

```
User uploads PDF
      │
      ▼
FastAPI  POST /api/analyze
      │
      ▼
LangGraph Pipeline (4 agents)
  ┌─────────────────────────────┐
  │ Agent 1 – PDF Extractor     │  pdfplumber → raw text + tables
  │ Agent 2 – Medical Parser    │  Claude → structured parameters JSON
  │ Agent 3 – Gap Analyzer      │  Claude + reference DB → deviations
  │ Agent 4 – Recommendation    │  Claude → diet/lifestyle/meds/tests
  └─────────────────────────────┘
      │
      ▼
React UI  (Critical Gaps · Recommendations · Full Parameter Table)
```

## Quick Start

### 1 — Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt

# Set your Anthropic API key
copy .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...

uvicorn main:app --reload --port 8000
```

Backend runs at http://localhost:8000
Interactive docs: http://localhost:8000/docs

### 2 — Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173

Open http://localhost:5173 and upload any medical lab report PDF.

## Supported Parameters

The reference database covers:

| System              | Parameters                                      |
|---------------------|-------------------------------------------------|
| Liver               | ALT, AST, ALP, GGT, Bilirubin, Albumin         |
| Kidney              | Creatinine, BUN, Uric Acid, eGFR               |
| Blood Glucose       | Fasting glucose, Postprandial, HbA1c           |
| Lipid Profile       | Total cholesterol, LDL, HDL, Triglycerides     |
| CBC                 | Hemoglobin, RBC, WBC, Platelets, Hematocrit    |
| Thyroid             | TSH, T3, T4, Free T4                           |
| Vitamins & Minerals | Vitamin D, B12, Iron, Ferritin, Calcium        |
| Inflammation        | CRP, ESR                                       |
| Electrolytes        | Sodium, Potassium, Chloride                    |

## Output

- **Critical Gaps** — parameters significantly outside normal range, colour-coded by severity
- **Recommendations** — actionable advice per gap: diet, lifestyle, medication hints, follow-up tests
- **All Parameters** — complete table of every extracted value with status

> Disclaimer: This tool is for informational purposes only. Always consult a qualified
> healthcare professional before making any health decisions.
