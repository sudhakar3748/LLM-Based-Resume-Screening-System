import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .models.database import Base, engine, SessionLocal
from .models.job import Job
from .api import jobs, resumes, screening, reports, seed

load_dotenv()

# Initialize database schema
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LLM-Based Resume Screening System",
    description="Intelligent recruitment-assistance platform with multi-signal scoring, semantic matching, and AI explainability.",
    version="1.0.0"
)

# CORS Configuration
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(jobs.router)
app.include_router(resumes.router)
app.include_router(screening.router)
app.include_router(reports.router)
app.include_router(seed.router)


@app.on_event("startup")
def startup_event():
    """Seed sample data on startup if database has no jobs yet."""
    db = SessionLocal()
    try:
        if db.query(Job).count() == 0:
            from .api.seed import seed_demo_data
            seed_demo_data(db)
            print("Successfully auto-seeded initial benchmark jobs and candidates.")
    except Exception as e:
        print(f"Startup seeding warning: {e}")
    finally:
        db.close()


@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "LLM-Based Resume Screening System",
        "version": "2.0.0",
        "docs_url": "/docs"
    }


@app.get("/api/status")
def system_status():
    """Returns current AI backend configuration — useful for UI status indicators."""
    from .services.embeddings import get_embedding_backend
    from .services.llm_service import get_llm_provider
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    return {
        "embedding_backend": get_embedding_backend(),
        "llm_provider": get_llm_provider(),
        "gemini_configured": bool(gemini_key),
        "gemini_key_preview": f"{gemini_key[:8]}…" if gemini_key else None,
    }
