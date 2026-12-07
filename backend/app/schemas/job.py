from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class JobBase(BaseModel):
    title: str = Field(..., example="Senior Python Developer")
    department: Optional[str] = Field("Engineering", example="Backend Engineering")
    raw_description: str = Field(..., example="We are looking for a Python Developer with FastAPI and Docker experience...")


class JobCreate(JobBase):
    pass


class JobResponse(JobBase):
    id: int
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    min_experience_years: int = 0
    education_requirement: str = "Bachelor's degree"
    extracted_requirements: Dict[str, Any] = {}
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
