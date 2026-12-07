from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.job import Job
from ..models.candidate import Candidate
from ..models.screening import ScreeningResult
from ..schemas.screening import (
    ScreeningTriggerRequest,
    ScreeningResultResponse,
    RecruiterFeedbackUpdate,
    CandidateComparisonResponse,
)
from ..services.embeddings import compute_semantic_similarity
from ..services.scorer import calculate_candidate_score
from ..services.llm_service import generate_candidate_explanation

router = APIRouter(prefix="/api/screening", tags=["Screening & Ranking"])


@router.post("/run", response_model=List[ScreeningResultResponse])
def run_screening_for_job(req: ScreeningTriggerRequest, db: Session = Depends(get_db)):
    """
    Execute AI screening for all candidates in the database against the specified job.
    Computes semantic similarity, multi-factor scores, and LLM explanation.
    """
    job = db.query(Job).filter(Job.id == req.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidates = db.query(Candidate).all()
    if not candidates:
        raise HTTPException(status_code=400, detail="No candidates found. Please upload resumes first.")

    results = []
    for candidate in candidates:
        # Compute semantic similarity using embeddings
        semantic_sim = compute_semantic_similarity(job.raw_description, candidate.raw_text)

        # Multi-signal scoring engine
        score_eval = calculate_candidate_score(
            candidate=candidate,
            job=job,
            semantic_score=semantic_sim,
            weights=req.weights
        )

        # LLM explanation synthesis
        explanation = generate_candidate_explanation(
            candidate_data={
                "name": candidate.name,
                "experience_years": candidate.experience_years,
                "skills": candidate.skills,
                "education_level": candidate.education_level,
            },
            job_data={
                "title": job.title,
                "department": getattr(job, "department", ""),
                "min_experience_years": job.min_experience_years,
                "required_skills": job.required_skills,
                "preferred_skills": getattr(job, "preferred_skills", []),
            },
            score_data=score_eval
        )

        # Look for existing screening result or create new
        screening = db.query(ScreeningResult).filter(
            ScreeningResult.job_id == job.id,
            ScreeningResult.candidate_id == candidate.id
        ).first()

        if not screening:
            screening = ScreeningResult(job_id=job.id, candidate_id=candidate.id)
            db.add(screening)

        screening.overall_score = score_eval["overall_score"]
        screening.skills_score = score_eval["skills_score"]
        screening.experience_score = score_eval["experience_score"]
        screening.education_score = score_eval["education_score"]
        screening.projects_score = score_eval["projects_score"]
        screening.semantic_score = score_eval["semantic_score"]
        
        screening.matched_skills = score_eval["matched_skills"]
        screening.missing_skills = score_eval["missing_skills"]
        screening.strengths = explanation.get("strengths", score_eval["strengths"])
        screening.gaps = explanation.get("gaps", score_eval["gaps"])
        screening.ai_summary = explanation.get("ai_summary", "")
        screening.recommendation = explanation.get("recommendation", score_eval["recommendation"])

        db.commit()
        db.refresh(screening)
        results.append(screening)

    # Sort candidates by overall score descending (ranking)
    results.sort(key=lambda s: s.overall_score, reverse=True)
    return results


@router.get("/job/{job_id}", response_model=List[ScreeningResultResponse])
def get_screenings_for_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve ranked screening results for a specific job."""
    results = db.query(ScreeningResult).filter(ScreeningResult.job_id == job_id).all()
    results.sort(key=lambda s: s.overall_score, reverse=True)
    return results


@router.patch("/{screening_id}/feedback", response_model=ScreeningResultResponse)
def update_recruiter_feedback(
    screening_id: int,
    feedback: RecruiterFeedbackUpdate,
    db: Session = Depends(get_db)
):
    """
    Update recruiter decision (SHORTLIST, REVIEW, REJECT) and notes for a candidate.
    """
    screening = db.query(ScreeningResult).filter(ScreeningResult.id == screening_id).first()
    if not screening:
        raise HTTPException(status_code=404, detail="Screening record not found")

    screening.recruiter_feedback = feedback.recruiter_feedback.upper()
    if feedback.recruiter_notes is not None:
        screening.recruiter_notes = feedback.recruiter_notes

    db.commit()
    db.refresh(screening)
    return screening


@router.post("/compare", response_model=CandidateComparisonResponse)
def compare_candidates(
    payload: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Generate side-by-side comparison matrix for 2 to 4 candidates against a job.
    Payload: {"job_id": int, "candidate_ids": [int, int, ...]}
    """
    job_id = payload.get("job_id")
    candidate_ids = payload.get("candidate_ids", [])
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if not candidate_ids or len(candidate_ids) < 2:
        raise HTTPException(status_code=400, detail="Select at least 2 candidates to compare")

    comparison_candidates = []
    for cid in candidate_ids:
        candidate = db.query(Candidate).filter(Candidate.id == cid).first()
        if not candidate:
            continue
            
        screening = db.query(ScreeningResult).filter(
            ScreeningResult.job_id == job_id,
            ScreeningResult.candidate_id == cid
        ).first()

        comparison_candidates.append({
            "id": candidate.id,
            "name": candidate.name,
            "experience_years": candidate.experience_years,
            "education_level": candidate.education_level,
            "overall_score": screening.overall_score if screening else 0.0,
            "skills_score": screening.skills_score if screening else 0.0,
            "experience_score": screening.experience_score if screening else 0.0,
            "education_score": screening.education_score if screening else 0.0,
            "projects_score": screening.projects_score if screening else 0.0,
            "semantic_score": screening.semantic_score if screening else 0.0,
            "matched_skills": screening.matched_skills if screening else [],
            "missing_skills": screening.missing_skills if screening else [],
            "recommendation": screening.recommendation if screening else "REVIEW",
            "recruiter_feedback": screening.recruiter_feedback if screening else None,
            "ai_summary": screening.ai_summary if screening else "",
        })

    return {
        "job_id": job.id,
        "job_title": job.title,
        "required_skills": job.required_skills,
        "candidates": comparison_candidates
    }


@router.delete("/{screening_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_screening_result(screening_id: int, db: Session = Depends(get_db)):
    """Remove a candidate's screening result from this job requisition."""
    screening = db.query(ScreeningResult).filter(ScreeningResult.id == screening_id).first()
    if not screening:
        raise HTTPException(status_code=404, detail="Screening record not found")
    db.delete(screening)
    db.commit()
    return None

