"""FastAPI REST API for ResumeIQ.

Run locally:
    uvicorn resumeiq.api:app --reload --port 8000

Then open http://127.0.0.1:8000/docs for interactive API documentation.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import __version__
from .analyzer import analyze
from .skills import SKILL_TAXONOMY, total_known_skills

app = FastAPI(
    title="ResumeIQ — AI Resume Analyzer",
    description=("Scores a resume against a job description with a "
                 "transparent skill/keyword-matching engine: overall "
                 "score, breakdown, matched/missing skills and "
                 "actionable suggestions."),
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=1,
                             description="Resume content as plain text")
    job_description: str = Field(..., min_length=1,
                                 description="Job description as plain text")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "resume_text": "Jane Doe\nSkills: Python, FastAPI, Docker\n"
                               "Experience: Built REST APIs...",
                "job_description": "We need a Python developer with "
                                   "FastAPI and AWS experience.",
            }]
        }
    }


@app.get("/")
def root() -> dict:
    return {
        "service": "ResumeIQ — AI Resume Analyzer",
        "version": __version__,
        "docs": "/docs",
        "endpoints": ["GET /health", "POST /analyze", "GET /skills"],
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/skills")
def skills() -> dict:
    """The full skill taxonomy the engine can recognise."""
    return {
        "total_skills": total_known_skills(),
        "categories": {
            category: sorted(names) for category, names in
            SKILL_TAXONOMY.items()
        },
    }


@app.post("/analyze")
def analyze_resume(payload: AnalyzeRequest) -> dict:
    """Analyze a resume against a job description."""
    return analyze(payload.resume_text, payload.job_description)
