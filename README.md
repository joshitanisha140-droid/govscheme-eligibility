# govscheme-eligibility
This project builds an AI agent that takes a citizen's basic profile once and instantly checks it against 100 real Central and State government schemes
# Yojana Sathi — Government Scheme Eligibility AI Assistant

**Subject 504 — Artificial Intelligence Application using Opensource Tools**
**Topic:** Government Scheme Eligibility Checker

Workflow implemented (as required by the syllabus):
`User problem → Prompt → Open-source LLM → Agent/workflow → AI output → UI → Responsible AI`

---

## 1. The real-world problem
Millions of Indian citizens are unaware of government schemes they already
qualify for, because eligibility rules are scattered across 100+ scheme
websites in dense legal language. This project builds an AI agent that takes
a citizen's basic profile once and instantly checks it against **100 real
Central and State government schemes**, explaining *why* they do or don't
qualify.

## 2. Project structure
```
govscheme-eligibility/
├── backend/
│   ├── main.py                 # FastAPI app (all REST endpoints)
│   ├── eligibility_engine.py   # The AI agent / reasoning workflow
│   ├── generate_data.py        # Generates schemes.json (100 schemes)
│   ├── schemes.json            # Generated dataset (100 schemes, full eligibility rules)
│   └── requirements.txt
├── frontend/
│   └── index.html              # Colourful, interactive single-page UI
└── README.md
```

## 3. How the "AI agent/workflow" works (`eligibility_engine.py`)
1. **Prompt construction** — the citizen's profile + a scheme's rules are
   turned into a structured natural-language prompt (`build_prompt`).
2. **Open-source LLM integration (optional)** — if you run a local
   [Ollama](https://ollama.com) model (e.g. `ollama run llama3.2`) and set
   `USE_LLM=true`, the agent calls it to generate the plain-language
   explanation for each scheme.
3. **Deterministic rule-based reasoning core** — every scheme is scored
   against the profile's age, income, gender, social category, state,
   occupation, education, disability, BPL, student and farmer status. This
   is what makes results transparent and auditable, and it means **the
   project runs perfectly even with no internet and no LLM installed** —
   the fallback template generator always produces the explanation.
4. **Responsible AI guardrails** (`responsible_ai_filters`) — every output is
   length-capped, always carries an "AI-assisted, verify officially"
   disclaimer, and the same rules are applied identically to every user
   (fairness). No profile data is ever written to disk (privacy).

## 4. Setup & Run

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# (schemes.json is already generated, but you can regenerate it anytime)
python generate_data.py

uvicorn main:app --reload --port 8000
```
Backend will run at **http://127.0.0.1:8000** — interactive API docs at
**http://127.0.0.1:8000/docs**.

The backend also serves the frontend directly at **http://127.0.0.1:8000/app**
(no separate server needed), or you can open `frontend/index.html` directly
in your browser (the file already points at `http://127.0.0.1:8000`).

### Optional: enable the open-source LLM layer
```bash
# 1. install Ollama: https://ollama.com/download
ollama run llama3.2          # pulls & runs the model locally, once

# 2. in a new terminal, before starting the backend:
export USE_LLM=true          # Windows (PowerShell): $env:USE_LLM="true"
uvicorn main:app --reload --port 8000
```
If Ollama isn't running, the agent automatically and silently falls back
to the template-based explanation generator — nothing breaks.

## 5. API Endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/schemes` | List all 100 schemes (filter by `category`, `level`, `search`) |
| GET | `/api/schemes/{id}` | Get one scheme's full details |
| GET | `/api/categories` | List all scheme categories |
| GET | `/api/stats` | Dataset statistics |
| POST | `/api/check-eligibility` | **Core AI agent** — run a profile against all 100 schemes |
| POST | `/api/check-single/{id}` | Check eligibility for one specific scheme |

Example request body for `/api/check-eligibility`:
```json
{
  "age": 22, "gender": "Female", "annual_income": 150000,
  "social_category": "OBC", "state": "Gujarat", "occupation": "Student",
  "education": "Undergraduate", "disability": false, "bpl": false,
  "student": true, "farmer": false
}
```

## 6. Frontend
`frontend/index.html` is a single self-contained, colourful, interactive
page (no build step needed) with two views:
- **Check Eligibility** — a profile form, animated eligible/partial/not-eligible
  summary counters, filter chips, and expandable scheme cards showing the
  match score, AI explanation, benefits, documents, application mode and a
  clickable **official scheme website** link. The default "Eligible" tab
  groups results **category-wise** (Education, Health, Agriculture, Women &
  Child, etc.) so a citizen instantly sees which life-areas they qualify in.
- **Browse All Schemes** — search + category filter across all 100 schemes,
  each card also linking to its official government website.

### Official links
Every one of the 100 schemes in `schemes.json` carries an `official_url`
field pointing to its official `.gov.in` (or equivalent) portal — e.g.
`pmkisan.gov.in` for PM-KISAN, `pmjay.gov.in` for Ayushman Bharat. Where a
scheme-specific page could not be confirmed, the field falls back to the
relevant ministry's official portal, or to `myscheme.gov.in` (the
government's own scheme-discovery site) as a last resort. Government URLs
occasionally get restructured — verify links before citing them in a final
report.

## 7. Responsible AI principles covered
| Principle | How it's implemented |
|---|---|
| Fairness | Identical rule-set applied to every user; no proxy discrimination |
| Transparency | Every result shows matched/failed criteria + match score, not a black box |
| Privacy | Profile data is never logged or persisted to disk |
| Safety | Output length-capped, disclaimer attached, no unverified claims generated |

## 8. Extending the project
- Swap `generate_data.py` output for a live government open-data API.
- Add authentication + saved profiles (would need explicit consent + storage).
- Replace the rule engine's explanation step with a fine-tuned open-source
  LLM (e.g. Llama 3 via Ollama, already wired in) for richer natural language.
