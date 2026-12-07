import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from .database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(100), nullable=True)
    raw_text = Column(Text, nullable=False)
    file_path = Column(String(500), nullable=True)
    file_name = Column(String(255), nullable=True)
    
    # Parsed attributes
    _skills = Column("skills", Text, default="[]")
    experience_years = Column(Float, default=0.0)
    education_level = Column(String(255), default="Bachelor's")
    _experience_details = Column("experience_details", Text, default="[]")
    _education_details = Column("education_details", Text, default="[]")
    _projects_details = Column("projects_details", Text, default="[]")
    
    created_at = Column(DateTime, default=datetime.utcnow)

    @property
    def skills(self):
        try:
            return json.loads(self._skills or "[]")
        except Exception:
            return []

    @skills.setter
    def skills(self, value):
        self._skills = json.dumps(value or [])

    @property
    def experience_details(self):
        try:
            return json.loads(self._experience_details or "[]")
        except Exception:
            return []

    @experience_details.setter
    def experience_details(self, value):
        self._experience_details = json.dumps(value or [])

    @property
    def education_details(self):
        try:
            return json.loads(self._education_details or "[]")
        except Exception:
            return []

    @education_details.setter
    def education_details(self, value):
        self._education_details = json.dumps(value or [])

    @property
    def projects_details(self):
        try:
            return json.loads(self._projects_details or "[]")
        except Exception:
            return []

    @projects_details.setter
    def projects_details(self, value):
        self._projects_details = json.dumps(value or [])
