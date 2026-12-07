# LLM-Based Resume Screening System

An intelligent, transparent recruitment-assistance platform that parses resumes and job descriptions, calculates multi-signal candidate match scores, performs semantic similarity matching with embeddings, and generates structured AI explanations to assist recruiters in making faster, evidence-based shortlisting decisions.

---

## Architecture Overview

```text
               ┌─────────────────────────────────────────┐
               │    React + Vite Recruiter Dashboard     │
               │  • Requisition / Job Management         │
               │  • Batch Resume Upload (PDF / DOCX)     │
               │  • Ranked Leaderboard & Filters         │
               │  • Multi-Signal Radar & Sub-Scores      │
               │  • Candidate Side-by-Side Comparison    │
               │  • Recruiter Feedback & Screening Report│
               └────────────────────┬────────────────────┘
                                    │ REST API
               ┌────────────────────▼────────────────────┐
               │         FastAPI Backend Server          │
               │  • Routes: /api/jobs, /resumes, /screen │
               │  • Async batch parsing & extraction     │
               └───────────┬─────────────────┬───────────┘
                           │                 │
            ┌──────────────▼──────┐   ┌──────▼──────────────────┐
            │ Document Processors │   │  Multi-Signal Scorer    │
            │ • PyMuPDF (PDF)     │   │ • Skills Match (40%)    │
            │ • python-docx (DOCX)│   │ • Experience (25%)      │
            │ • NLP Normalizer    │   │ • Education (15%)       │
            │ • Skill Taxonomy    │   │ • Projects Depth (10%)  │
            └─────────────────────┘   │ • Semantic Cosine (10%) │
                                      └───────────┬─────────────┘
                                                  │
                                      ┌───────────▼─────────────┐
                                      │   AI Explanation Layer  │
                                      │ • Executive Summary     │
                                      │ • Strengths & Gaps      │
                                      │ • Interview Questions   │
                                      │ • Recruiter Verdict     │
                                      └───────────┬─────────────┘
                                                  │
                                      ┌───────────▼─────────────┐
                                      │  SQLAlchemy / SQLite    │
                                      │  (Switchable to Postgres)│
                                      └─────────────────────────┘
```

---

## Key Features

1. **Document AI & Text Extraction**:
   - High-performance text extraction from PDF (PyMuPDF) and DOCX (`python-docx`).
   - Heuristic metadata parsing for candidate name, email, phone, and degrees.
2. **Canonical Skill Taxonomy & NLP Normalization**:
   - Handles synonyms and abbreviations (e.g. `ML` ↔ `Machine Learning`, `Postgres` ↔ `PostgreSQL`, `K8s` ↔ `Kubernetes`, `FastAPI` ↔ `Fast-API`).
3. **Multi-Signal Transparent Scoring Engine**:
   - Skills Match (40%)
   - Experience Alignment (25%)
   - Education Suitability (15%)
   - Projects Relevance (10%)
   - Semantic Cosine Similarity (10%)
   - Fully customizable weights configurable by the recruiter in the UI.
4. **AI Explanations & Recruiter Copilot**:
   - Structured JSON output with executive summaries, key strengths, potential gaps, and recommended interview questions.
   - Built-in offline evidence synthesis engine (works 100% out of the box with zero external API key requirements), with pluggable support for Gemini and OpenAI.
5. **Recruiter-in-the-Loop Decision Support**:
   - Direct verdict tagging (`SHORTLIST`, `REVIEW`, `REJECT`) with recruiter notes.
   - Side-by-side comparative matrix comparing up to 4 candidates simultaneously.
   - Printable screening summary reports.

---

## Quick Start Guide

### 1. One-Command Launch

Run the launcher script from the project root:

```bash
./start.sh
```

- **Web Dashboard**: [http://localhost:5173](http://localhost:5173)
- **FastAPI Interactive Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

### 2. Manual Start (Optional)

**Backend:**
```bash
# In project root
source .venv/bin/activate
PYTHONPATH=. uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm run dev
```

---

## Demo Benchmark Data

The platform automatically seeds realistic benchmark candidates and jobs on initial startup:
- **Sample Jobs**: Senior Python Developer, Machine Learning Engineer, Senior Frontend Engineer.
- **Sample Candidates**: Rahul Sharma (Python/FastAPI), Priya Singh (Django/AWS), Aman Kumar (Junior Flask), Dr. Rohit Patel (ML/NLP), Neha Gupta (React/TS).
- Pre-generated sample PDF and TXT resumes are stored in `data/sample_resumes/`.

---

## Running Tests

Execute the automated test suite verifying parser accuracy and scoring calculations:

```bash
.venv/bin/python -m unittest discover -s backend/tests
```
# LLM-Based-Resume-Screening-System
