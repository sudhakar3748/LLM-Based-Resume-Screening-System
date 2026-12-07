import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


class ScreeningResult(Base):
    __tablename__ = "screening_results"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False, index=True)

    # Multi-signal scores (0 to 100)
    overall_score = Column(Float, nullable=False, default=0.0)
    skills_score = Column(Float, default=0.0)
    experience_score = Column(Float, default=0.0)
    education_score = Column(Float, default=0.0)
    projects_score = Column(Float, default=0.0)
    semantic_score = Column(Float, default=0.0)

    # Analysis data
    _matched_skills = Column("matched_skills", Text, default="[]")
    _missing_skills = Column("missing_skills", Text, default="[]")
    _strengths = Column("strengths", Text, default="[]")
    _gaps = Column("gaps", Text, default="[]")
    
    ai_summary = Column(Text, default="")
    recommendation = Column(String(50), default="REVIEW")  # SHORTLIST, REVIEW, REJECT
    
    # Recruiter review & feedback
    recruiter_feedback = Column(String(50), nullable=True)  # SHORTLIST, REVIEW, REJECT
    recruiter_notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    job = relationship("Job", backref="screenings")
    candidate = relationship("Candidate", backref="screenings")

    @property
    def matched_skills(self):
        try:
            return json.loads(self._matched_skills or "[]")
        except Exception:
            return []

    @matched_skills.setter
    def matched_skills(self, value):
        self._matched_skills = json.dumps(value or [])

    @property
    def missing_skills(self):
        try:
            return json.loads(self._missing_skills or "[]")
        except Exception:
            return []

    @missing_skills.setter
    def missing_skills(self, value):
        self._missing_skills = json.dumps(value or [])

    @property
    def strengths(self):
        try:
            return json.loads(self._strengths or "[]")
        except Exception:
            return []

    @strengths.setter
    def strengths(self, value):
        self._strengths = json.dumps(value or [])

    @property
    def gaps(self):
        try:
            return json.loads(self._gaps or "[]")
        except Exception:
            return []

    @gaps.setter
    def gaps(self, value):
        self._gaps = json.dumps(value or [])
