from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from .candidate import CandidateResponse
from .job import JobResponse


class ScoreWeights(BaseModel):
    skills_weight: float = Field(0.40, ge=0.0, le=1.0)
    experience_weight: float = Field(0.25, ge=0.0, le=1.0)
    education_weight: float = Field(0.15, ge=0.0, le=1.0)
    projects_weight: float = Field(0.10, ge=0.0, le=1.0)
    semantic_weight: float = Field(0.10, ge=0.0, le=1.0)


class ScreeningTriggerRequest(BaseModel):
    job_id: int
    weights: Optional[ScoreWeights] = None


class RecruiterFeedbackUpdate(BaseModel):
    recruiter_feedback: str = Field(..., example="SHORTLIST")  # SHORTLIST, REVIEW, REJECT
    recruiter_notes: Optional[str] = Field(None, example="Strong technical fit, candidate has solid FastAPI background.")


class ScreeningResultResponse(BaseModel):
    id: int
    job_id: int
    candidate_id: int
    overall_score: float
    skills_score: float
    experience_score: float
    education_score: float
    projects_score: float
    semantic_score: float
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    strengths: List[str] = []
    gaps: List[str] = []
    ai_summary: str = ""
    recommendation: str = "REVIEW"
    recruiter_feedback: Optional[str] = None
    recruiter_notes: Optional[str] = None
    candidate: Optional[CandidateResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CandidateComparisonResponse(BaseModel):
    job_id: int
    job_title: str
    required_skills: List[str]
    candidates: List[Dict[str, Any]]
