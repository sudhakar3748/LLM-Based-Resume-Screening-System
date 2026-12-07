import re
import os
from typing import Dict, Any, List, Optional
import pymupdf as fitz
import docx
from .nlp_normalizer import extract_skills_from_text, clean_text


def extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from PDF document using PyMuPDF."""
    text_chunks = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_chunks.append(page.get_text())
    return clean_text("\n".join(text_chunks))


def extract_text_from_docx(file_path: str) -> str:
    """Extract raw text from DOCX document."""
    doc = docx.Document(file_path)
    text_chunks = [p.text for p in doc.paragraphs if p.text]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    text_chunks.append(cell.text)
    return clean_text("\n".join(text_chunks))


def extract_text_from_file(file_path: str) -> str:
    """Detect file type and extract clean text."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_docx(file_path)
    else:
        # Fallback to UTF-8 text read
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return clean_text(f.read())


def extract_email(text: str) -> Optional[str]:
    """Find email address in text."""
    email_regex = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"
    matches = re.findall(email_regex, text)
    return matches[0] if matches else None


def extract_phone(text: str) -> Optional[str]:
    """Find phone number in text."""
    phone_regex = r"(?:(?:\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}|\+?\d{10,13})"
    matches = re.findall(phone_regex, text)
    for match in matches:
        digits = re.sub(r"\D", "", match)
        if len(digits) >= 10:
            return match.strip()
    return None


def extract_name(text: str) -> str:
    """Heuristic extraction of candidate name from the top header lines."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    ignore_words = {
        "resume", "curriculum", "vitae", "cv", "profile", "contact", "summary",
        "experience", "education", "skills", "email", "phone", "address"
    }
    for line in lines[:6]:
        # Filter lines that are emails, links, or section titles
        if "@" in line or "http" in line or "/" in line:
            continue
        cleaned = re.sub(r"[^a-zA-Z\s]", "", line).strip()
        words = cleaned.split()
        if 1 <= len(words) <= 4:
            if not any(w.lower() in ignore_words for w in words):
                return cleaned.title()
    return "Candidate"


def estimate_experience_years(text: str) -> float:
    """
    Extract work experience years from explicit phrases (e.g. '4+ years of experience')
    or calculated from date ranges (e.g. '2020 - 2024', '2019 - Present').
    """
    # 1. Check for direct mentions: "4.5 years", "3+ years", "5 yrs"
    phrase_pattern = r"(\d+(?:\.\d+)?)\s*(?:\+|-)?\s*(?:years?|yrs?)(?:\s+of)?\s+experience"
    matches = re.findall(phrase_pattern, text, re.IGNORECASE)
    if matches:
        try:
            return float(matches[0])
        except ValueError:
            pass

    # 2. Date ranges (e.g. 2019 - 2023, 2021 - Present)
    current_year = 2026
    year_range_pattern = r"\b(20\d{2}|19\d{2})\s*(?:-|–|to)\s*(20\d{2}|present|current)\b"
    year_matches = re.findall(year_range_pattern, text, re.IGNORECASE)
    total_months = 0

    for start_str, end_str in year_matches:
        try:
            start_yr = int(start_str)
            if end_str.lower() in ["present", "current"]:
                end_yr = current_year
            else:
                end_yr = int(end_str)
            
            diff = max(0, min(end_yr - start_yr, 35))
            # Rough estimate: diff years
            total_months += diff * 12
        except Exception:
            continue

    if total_months > 0:
        # Avoid overlapping double counts by capping at sensible value
        years = min(round(total_months / 12, 1), 30.0)
        return max(years, 0.5)

    return 1.0  # Default fallback


def extract_education(text: str) -> Dict[str, Any]:
    """Detect highest education level and degrees."""
    degrees = []
    level = "Bachelor's"
    
    edu_patterns = [
        (r"\b(ph\.?d|doctorate)\b", "Doctorate"),
        (r"\b(m\.?s|m\.?tech|m\.?sc|master'?s|mca|mba)\b", "Master's"),
        (r"\b(b\.?s|b\.?tech|b\.?e|b\.?sc|bachelor'?s|bca|bba)\b", "Bachelor's"),
        (r"\b(associate'?s|diploma)\b", "Associate / Diploma")
    ]
    
    found_levels = []
    for pattern, deg_name in edu_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            found_levels.append(deg_name)
            # Find the line containing the degree for context
            for line in text.split("\n"):
                if re.search(pattern, line, re.IGNORECASE) and len(line.strip()) < 120:
                    degrees.append(line.strip())
                    break
                    
    if "Doctorate" in found_levels:
        level = "Doctorate"
    elif "Master's" in found_levels:
        level = "Master's"
    elif "Bachelor's" in found_levels:
        level = "Bachelor's"
    elif "Associate / Diploma" in found_levels:
        level = "Associate"
        
    return {
        "level": level,
        "degrees": degrees if degrees else [level]
    }


def parse_resume_content(raw_text: str, file_path: Optional[str] = None, file_name: Optional[str] = None) -> Dict[str, Any]:
    """Parse complete resume text into structured candidate profile."""
    name = extract_name(raw_text)
    email = extract_email(raw_text)
    phone = extract_phone(raw_text)
    skills = extract_skills_from_text(raw_text)
    experience_years = estimate_experience_years(raw_text)
    education = extract_education(raw_text)
    
    # Extract project indicators
    projects = []
    for line in raw_text.split("\n"):
        if re.search(r"\b(project|developed|implemented|built|engineered|architected)\b", line, re.IGNORECASE):
            cleaned_line = line.strip()
            if 20 < len(cleaned_line) < 200:
                projects.append({"summary": cleaned_line})
        if len(projects) >= 4:
            break
            
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "experience_years": experience_years,
        "education_level": education["level"],
        "education_details": education["degrees"],
        "experience_details": [],
        "projects_details": projects,
        "raw_text": raw_text,
        "file_path": file_path,
        "file_name": file_name or (os.path.basename(file_path) if file_path else "resume.txt")
    }
