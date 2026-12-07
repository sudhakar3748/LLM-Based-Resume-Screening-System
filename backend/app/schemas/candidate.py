from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class CandidateBase(BaseModel):
    name: str = Field(..., example="Rahul Sharma")
    email: Optional[str] = Field(None, example="rahul.sharma@example.com")
    phone: Optional[str] = Field(None, example="+91 9876543210")


class CandidateCreate(CandidateBase):
    raw_text: str
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    skills: List[str] = []
    experience_years: float = 0.0
    education_level: str = "Bachelor's"
    experience_details: List[Dict[str, Any]] = []
    education_details: List[str] = []
    projects_details: List[Dict[str, Any]] = []


class CandidateResponse(CandidateBase):
    id: int
    file_name: Optional[str] = None
    skills: List[str] = []
    experience_years: float = 0.0
    education_level: str = "Bachelor's"
    experience_details: List[Dict[str, Any]] = []
    education_details: List[str] = []
    projects_details: List[Dict[str, Any]] = []
    created_at: datetime

    class Config:
        from_attributes = True
