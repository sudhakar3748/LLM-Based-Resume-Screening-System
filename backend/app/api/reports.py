from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.job import Job
from ..models.screening import ScreeningResult

router = APIRouter(prefix="/api/reports", tags=["Reports & Analytics"])


@router.get("/summary/{job_id}")
def generate_screening_report(job_id: int, db: Session = Depends(get_db)):
    """
    Generate a comprehensive recruitment screening summary report for a job.
    Includes score distribution, shortlist counts, top candidate breakdown.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    screenings = db.query(ScreeningResult).filter(ScreeningResult.job_id == job_id).all()
    screenings.sort(key=lambda s: s.overall_score, reverse=True)

    total_screened = len(screenings)
    shortlisted = sum(1 for s in screenings if (s.recruiter_feedback or s.recommendation) == "SHORTLIST")
    in_review = sum(1 for s in screenings if (s.recruiter_feedback or s.recommendation) == "REVIEW")
    rejected = sum(1 for s in screenings if (s.recruiter_feedback or s.recommendation) == "REJECT")

    avg_score = round(sum(s.overall_score for s in screenings) / total_screened, 1) if total_screened else 0.0

    candidates_summary = []
    for rank, s in enumerate(screenings, start=1):
        candidates_summary.append({
            "rank": rank,
            "name": s.candidate.name,
            "overall_score": s.overall_score,
            "recommendation": s.recommendation,
            "recruiter_feedback": s.recruiter_feedback,
            "matched_skills": s.matched_skills,
            "missing_skills": s.missing_skills,
            "ai_summary": s.ai_summary,
            "experience_years": s.candidate.experience_years
        })

    return {
        "job": {
            "id": job.id,
            "title": job.title,
            "department": job.department,
            "min_experience_years": job.min_experience_years,
            "required_skills": job.required_skills,
        },
        "metrics": {
            "total_screened": total_screened,
            "shortlisted_count": shortlisted,
            "in_review_count": in_review,
            "rejected_count": rejected,
            "average_score": avg_score
        },
        "ranked_candidates": candidates_summary
    }
