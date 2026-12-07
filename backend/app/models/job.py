import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from .database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    department = Column(String(100), default="Engineering")
    raw_description = Column(Text, nullable=False)
    
    # Stored as JSON strings
    _required_skills = Column("required_skills", Text, default="[]")
    _preferred_skills = Column("preferred_skills", Text, default="[]")
    min_experience_years = Column(Integer, default=0)
    education_requirement = Column(String(255), default="Bachelor's degree")
    _extracted_requirements = Column("extracted_requirements", Text, default="{}")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def required_skills(self):
        try:
            return json.loads(self._required_skills or "[]")
        except Exception:
            return []

    @required_skills.setter
    def required_skills(self, value):
        self._required_skills = json.dumps(value or [])

    @property
    def preferred_skills(self):
        try:
            return json.loads(self._preferred_skills or "[]")
        except Exception:
            return []

    @preferred_skills.setter
    def preferred_skills(self, value):
        self._preferred_skills = json.dumps(value or [])

    @property
    def extracted_requirements(self):
        try:
            return json.loads(self._extracted_requirements or "{}")
        except Exception:
            return {}

    @extracted_requirements.setter
    def extracted_requirements(self, value):
        self._extracted_requirements = json.dumps(value or {})
