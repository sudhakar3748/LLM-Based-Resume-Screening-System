import os
import shutil
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.candidate import Candidate
from ..models.screening import ScreeningResult
from ..schemas.candidate import CandidateResponse
from ..services.resume_parser import extract_text_from_file, parse_resume_content

router = APIRouter(prefix="/api/resumes", tags=["Resumes & Candidates"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=List[CandidateResponse], status_code=status.HTTP_201_CREATED)
async def upload_resumes(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload one or multiple resumes in PDF, DOCX, or TXT format.
    Extracts text, parses candidate entities, and stores them in the database.
    """
    created_candidates = []

    for file in files:
        # Validate extension
        filename = file.filename or "resume.txt"
        ext = os.path.splitext(filename)[1].lower()
        if ext not in [".pdf", ".docx", ".doc", ".txt", ".md"]:
            continue

        # Save file to disk
        dest_path = os.path.join(UPLOAD_DIR, filename)
        with open(dest_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract and parse content
        try:
            raw_text = extract_text_from_file(dest_path)
            parsed = parse_resume_content(raw_text, file_path=dest_path, file_name=filename)
            
            candidate = Candidate(
                name=parsed["name"],
                email=parsed["email"],
                phone=parsed["phone"],
                raw_text=raw_text,
                file_path=dest_path,
                file_name=filename,
                experience_years=parsed["experience_years"],
                education_level=parsed["education_level"],
            )
            candidate.skills = parsed.get("skills", [])
            candidate.experience_details = parsed.get("experience_details", [])
            candidate.education_details = parsed.get("education_details", [])
            candidate.projects_details = parsed.get("projects_details", [])
            
            db.add(candidate)
            db.commit()
            db.refresh(candidate)
            created_candidates.append(candidate)
        except Exception as e:
            print(f"Error parsing {filename}: {e}")
            continue

    if not created_candidates:
        raise HTTPException(
            status_code=400,
            detail="No valid resumes could be processed. Allowed types: .pdf, .docx, .txt"
        )

    return created_candidates


@router.get("", response_model=List[CandidateResponse])
def list_candidates(db: Session = Depends(get_db)):
    """List all candidate profiles in the database."""
    return db.query(Candidate).order_by(Candidate.created_at.desc()).all()


@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    """Retrieve single candidate profile."""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    """Delete candidate, their uploaded file, and their screening results."""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # Clean up associated screening results
    db.query(ScreeningResult).filter(ScreeningResult.candidate_id == candidate_id).delete()
    
    # Remove uploaded resume file if present
    if candidate.file_path and os.path.exists(candidate.file_path) and not candidate.file_path.startswith("data/"):
        try:
            os.remove(candidate.file_path)
        except OSError:
            pass

    db.delete(candidate)
    db.commit()
    return None
