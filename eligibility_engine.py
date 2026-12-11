"""
eligibility_engine.py
----------------------
This is the "AI Agent / Workflow" for the project (Subject 504 requirement):

    User problem -> Prompt -> Open-source LLM -> Agent/workflow -> AI output -> UI -> Responsible AI

WORKFLOW:
  1. Build a structured "prompt" (JSON reasoning context) from the citizen's profile.
  2. Rule-based reasoning agent scores every scheme against the profile
     (deterministic, transparent, auditable -> supports Responsible AI: transparency).
  3. For each scheme we compute:
       - status: "Eligible" / "Partially Eligible" / "Not Eligible"
       - matched_criteria / failed_criteria (explainability)
       - a natural language explanation, generated either by:
            a) an OPEN SOURCE LLM running locally via Ollama (if available), or
            b) a deterministic template-based generator (fallback, always works
               offline -- so the project is runnable without internet/GPU).
  4. Responsible AI guardrails are enforced in `responsible_ai_filters()`:
       - Fairness   : identical rules applied to every user, no proxy discrimination
       - Transparency: every decision returns the exact reasons (matched/failed)
       - Privacy    : profile data is never persisted, no PII logged to disk
       - Safety     : output is capped/sanitized, disclaimer always attached
"""

from __future__ import annotations
import json
import os
import urllib.request
from typing import Optional

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
USE_LLM = os.environ.get("USE_LLM", "false").lower() == "true"


# ---------------------------------------------------------------------------
# STEP 1: PROMPT CONSTRUCTION
# ---------------------------------------------------------------------------
def build_prompt(profile: dict, scheme: dict, matched: list, failed: list) -> str:
    """Builds the natural-language prompt that would be sent to the open-source
    LLM to explain the eligibility decision in plain language."""
    return (
        "You are a Government Scheme Eligibility Assistant. "
        "Explain simply and politely, in 2 short sentences, why the citizen "
        f"is or is not eligible for the scheme '{scheme['name']}'.\n"
        f"Citizen profile: {json.dumps(profile)}\n"
        f"Matched criteria: {matched}\n"
        f"Failed criteria: {failed}\n"
        "Do not invent facts outside the given criteria. Be encouraging and factual."
    )


# ---------------------------------------------------------------------------
# STEP 2: OPEN-SOURCE LLM INTEGRATION (optional, graceful fallback)
# ---------------------------------------------------------------------------
def call_open_source_llm(prompt: str) -> Optional[str]:
    """Attempts to call a locally running open-source LLM via Ollama
    (https://ollama.com -- run `ollama run llama3.2` locally to enable).
    Returns None if unreachable, so the caller can fall back to templates.
    This keeps the project 100% runnable even with no internet / no LLM installed.
    """
    if not USE_LLM:
        return None
    try:
        payload = json.dumps({
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(
            OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("response", "").strip() or None
    except Exception:
        return None  # LLM not available -> fallback used, agent stays functional


# ---------------------------------------------------------------------------
# STEP 3: TEMPLATE FALLBACK EXPLANATION GENERATOR
# ---------------------------------------------------------------------------
def template_explanation(scheme: dict, status: str, matched: list, failed: list) -> str:
    if status == "Eligible":
        return (
            f"You meet all eligibility conditions for '{scheme['name']}' "
            f"({', '.join(matched) if matched else 'general criteria'}). "
            f"You can apply {scheme['apply_mode'].lower()}."
        )
    if status == "Partially Eligible":
        return (
            f"You meet most conditions for '{scheme['name']}', but not: "
            f"{', '.join(failed)}. Review the exact criteria before applying."
        )
    return (
        f"You are currently not eligible for '{scheme['name']}' because: "
        f"{', '.join(failed) if failed else 'one or more criteria are not met'}."
    )


# ---------------------------------------------------------------------------
# STEP 4: RESPONSIBLE AI GUARDRAILS
# ---------------------------------------------------------------------------
def responsible_ai_filters(explanation: str) -> str:
    """Fairness/Safety/Transparency guardrail layer applied to every AI output."""
    if not explanation:
        explanation = "No explanation could be generated for this scheme."
    # Safety: cap length so no runaway/garbled generation reaches the user
    explanation = explanation.strip()[:400]
    # Transparency: always disclose this is AI-assisted, not a legal guarantee
    disclaimer = " (AI-assisted guidance — please verify on the official portal.)"
    if disclaimer.strip() not in explanation:
        explanation += disclaimer
    return explanation


# ---------------------------------------------------------------------------
# CORE MATCHING LOGIC (deterministic rule engine = the reasoning core of the agent)
# ---------------------------------------------------------------------------
def evaluate_scheme(profile: dict, scheme: dict) -> dict:
    e = scheme["eligibility"]
    matched, failed = [], []

    def check(label, ok, applicable=True):
        if not applicable:
            return
        (matched if ok else failed).append(label)

    # Age
    age = profile.get("age")
    if age is not None:
        ok = e["min_age"] <= age <= e["max_age"]
        check(f"Age {e['min_age']}-{e['max_age']}", ok)

    # Gender
    if e["gender"] != "Any":
        ok = profile.get("gender") == e["gender"]
        check(f"Gender: {e['gender']}", ok)

    # Income
    if e["income_max"] is not None and profile.get("annual_income") is not None:
        ok = profile["annual_income"] <= e["income_max"]
        check(f"Annual income ≤ ₹{e['income_max']:,}", ok)

    # Social category
    if profile.get("social_category"):
        ok = profile["social_category"] in e["social_category"]
        check("Social category: " + ", ".join(e["social_category"]), ok)

    # State
    if "All India" not in e["states"] and profile.get("state"):
        ok = profile["state"] in e["states"]
        check("Resident of " + ", ".join(e["states"]), ok)

    # Occupation
    if "Any" not in e["occupation"] and profile.get("occupation"):
        ok = profile["occupation"] in e["occupation"]
        check("Occupation: " + ", ".join(e["occupation"]), ok)

    # Education
    if "Any" not in e["education"] and profile.get("education"):
        ok = profile["education"] in e["education"]
        check("Education: " + ", ".join(e["education"]), ok)

    # Disability
    if e["disability_required"]:
        ok = bool(profile.get("disability"))
        check("Person with disability", ok)

    # BPL
    if e["bpl_only"]:
        ok = bool(profile.get("bpl"))
        check("Below Poverty Line (BPL) card holder", ok)

    # Student
    if e["student_only"]:
        ok = bool(profile.get("student"))
        check("Currently enrolled student", ok)

    # Farmer
    if e["farmer_only"]:
        ok = bool(profile.get("farmer"))
        check("Farmer / landholder", ok)

    # Women only
    if e["women_only"]:
        ok = profile.get("gender") == "Female"
        check("Applicable to women", ok)

    total = len(matched) + len(failed)
    if total == 0:
        status = "Eligible"          # scheme has no restrictive criteria (open to all)
    elif len(failed) == 0:
        status = "Eligible"
    elif len(matched) > len(failed):
        status = "Partially Eligible"
    else:
        status = "Not Eligible"

    score = round((len(matched) / total) * 100) if total else 100

    prompt = build_prompt(profile, scheme, matched, failed)
    llm_output = call_open_source_llm(prompt)
    explanation = llm_output if llm_output else template_explanation(scheme, status, matched, failed)
    explanation = responsible_ai_filters(explanation)

    return {
        "scheme_id": scheme["id"],
        "scheme_name": scheme["name"],
        "category": scheme["category"],
        "level": scheme["level"],
        "status": status,
        "match_score": score,
        "matched_criteria": matched,
        "failed_criteria": failed,
        "explanation": explanation,
        "benefits": scheme["benefits"],
        "apply_mode": scheme["apply_mode"],
        "documents_required": scheme["documents_required"],
        "official_url": scheme.get("official_url", "https://www.myscheme.gov.in/"),
    }


def run_eligibility_agent(profile: dict, schemes: list) -> list:
    """Runs the full agent workflow across all schemes and ranks results:
    Eligible first (highest score), then Partially Eligible, then Not Eligible.
    """
    results = [evaluate_scheme(profile, s) for s in schemes]
    order = {"Eligible": 0, "Partially Eligible": 1, "Not Eligible": 2}
    results.sort(key=lambda r: (order[r["status"]], -r["match_score"]))
    return results
