from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.job import Job
from ..schemas.job import JobCreate, JobResponse
from ..services.jd_parser import parse_job_description

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    """Create a new job and automatically parse requirements from raw description."""
    parsed = parse_job_description(job_in.raw_description, title=job_in.title)
    
    new_job = Job(
        title=parsed["title"] or job_in.title,
        department=job_in.department,
        raw_description=job_in.raw_description,
        min_experience_years=parsed["min_experience_years"],
        education_requirement=parsed["education_requirement"],
    )
    new_job.required_skills = parsed["required_skills"]
    new_job.preferred_skills = parsed["preferred_skills"]
    new_job.extracted_requirements = parsed["extracted_requirements"]
    
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job


@router.get("", response_model=List[JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    """List all available jobs."""
    return db.query(Job).order_by(Job.created_at.desc()).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get single job by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a job and its associated screening records."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    return None
