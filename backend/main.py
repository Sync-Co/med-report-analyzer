import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from graph.medical_graph import run_medical_analysis

app = FastAPI(
    title="Medical Report Analyzer",
    description="Upload a health checkup PDF and receive AI-powered gap analysis and recommendations.",
    version="1.0.0",
)

_cors_env = os.getenv("CORS_ORIGINS", "")
_cors_origins = (
    [o.strip() for o in _cors_env.split(",") if o.strip()]
    if _cors_env
    else ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_TYPES = {"application/pdf", "application/octet-stream"}
MAX_FILE_SIZE_MB = 20


@app.get("/health")
async def health_check():
    return {"status": "healthy", "model": "claude-sonnet-4-6"}


@app.post("/api/analyze")
async def analyze_report(file: UploadFile = File(...)):
    # Validate file type
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted. Please upload a .pdf file.",
        )

    content = await file.read()

    # Validate file size
    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File size {size_mb:.1f} MB exceeds the {MAX_FILE_SIZE_MB} MB limit.",
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    result = await run_medical_analysis(content, file.filename or "report.pdf")

    if result["status"] == "error":
        raise HTTPException(status_code=422, detail=result["error"])

    return result
