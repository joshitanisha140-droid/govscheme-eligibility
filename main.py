"""
main.py - FastAPI backend for the Government Scheme Eligibility AI Assistant
Subject: 504 - Artificial Intelligence application using Opensource tools

Run:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000

Docs:
    http://127.0.0.1:8000/docs
"""

import json
import os
from typing import Optional, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from eligibility_engine import run_eligibility_agent, evaluate_scheme

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "schemes.json")

app = FastAPI(
    title="Government Scheme Eligibility AI Assistant",
    description="AI-powered agent that checks a citizen's eligibility across 100 Indian "
                "government schemes and explains the decision (Responsible AI: fairness, "
                "transparency, privacy, safety).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_schemes():
    if not os.path.exists(DATA_FILE):
        raise RuntimeError("schemes.json not found. Run generate_data.py first.")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


SCHEMES = load_schemes()


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------
class UserProfile(BaseModel):
    age: Optional[int] = Field(None, ge=0, le=120)
    gender: Optional[str] = Field(None, description="Male / Female / Transgender")
    annual_income: Optional[int] = Field(None, ge=0)
    social_category: Optional[str] = Field(None, description="General/OBC/SC/ST/EWS")
    state: Optional[str] = None
    occupation: Optional[str] = None
    education: Optional[str] = None
    disability: Optional[bool] = False
    bpl: Optional[bool] = False
    student: Optional[bool] = False
    farmer: Optional[bool] = False

    class Config:
        json_schema_extra = {
            "example": {
                "age": 22,
                "gender": "Female",
                "annual_income": 150000,
                "social_category": "OBC",
                "state": "Gujarat",
                "occupation": "Student",
                "education": "Undergraduate",
                "disability": False,
                "bpl": False,
                "student": True,
                "farmer": False,
            }
        }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Government Scheme Eligibility AI Assistant API is running.",
        "total_schemes": len(SCHEMES),
        "docs": "/docs",
    }


@app.get("/api/schemes", tags=["Schemes"])
def get_all_schemes(category: Optional[str] = None, level: Optional[str] = None, search: Optional[str] = None):
    """Return all 100 schemes, optionally filtered by category/level/search text."""
    results = SCHEMES
    if category:
        results = [s for s in results if s["category"].lower() == category.lower()]
    if level:
        results = [s for s in results if s["level"].lower() == level.lower()]
    if search:
        q = search.lower()
        results = [s for s in results if q in s["name"].lower() or q in s["description"].lower() or any(q in t for t in s["tags"])]
    return {"count": len(results), "schemes": results}


@app.get("/api/schemes/{scheme_id}", tags=["Schemes"])
def get_scheme(scheme_id: int):
    for s in SCHEMES:
        if s["id"] == scheme_id:
            return s
    raise HTTPException(status_code=404, detail="Scheme not found")


@app.get("/api/categories", tags=["Schemes"])
def get_categories():
    cats = sorted({s["category"] for s in SCHEMES})
    return {"categories": cats}


@app.get("/api/stats", tags=["Schemes"])
def get_stats():
    from collections import Counter
    cat_counts = Counter(s["category"] for s in SCHEMES)
    level_counts = Counter(s["level"] for s in SCHEMES)
    return {
        "total_schemes": len(SCHEMES),
        "by_category": cat_counts,
        "by_level": level_counts,
    }


@app.post("/api/check-eligibility", tags=["AI Agent"])
def check_eligibility(profile: UserProfile):
    """
    Core AI Agent endpoint.
    Workflow: profile -> prompt -> (open-source LLM if enabled / rule-engine fallback)
              -> agent reasoning -> ranked AI output with explanations.
    """
    profile_dict = profile.dict()
    results = run_eligibility_agent(profile_dict, SCHEMES)

    eligible = [r for r in results if r["status"] == "Eligible"]
    partial = [r for r in results if r["status"] == "Partially Eligible"]
    not_eligible = [r for r in results if r["status"] == "Not Eligible"]

    return {
        "profile_used": profile_dict,
        "summary": {
            "eligible_count": len(eligible),
            "partially_eligible_count": len(partial),
            "not_eligible_count": len(not_eligible),
            "total_checked": len(results),
        },
        "eligible_schemes": eligible,
        "partially_eligible_schemes": partial,
        "not_eligible_schemes": not_eligible,
        "responsible_ai_notice": (
            "This is AI-assisted guidance generated by a transparent rule-based "
            "reasoning agent (with optional open-source LLM explanation layer). "
            "Your profile data is not stored. Please verify final eligibility on "
            "the respective official government portal before applying."
        ),
    }


@app.post("/api/check-single/{scheme_id}", tags=["AI Agent"])
def check_single_scheme(scheme_id: int, profile: UserProfile):
    """Check eligibility for just one specific scheme (used by the 'View details' modal)."""
    scheme = next((s for s in SCHEMES if s["id"] == scheme_id), None)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return evaluate_scheme(profile.dict(), scheme)


# Serve the frontend (optional convenience: run backend + open http://127.0.0.1:8000/app)
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
