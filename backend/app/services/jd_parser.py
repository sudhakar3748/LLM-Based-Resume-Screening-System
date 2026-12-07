import re
from typing import Dict, Any, List
from .nlp_normalizer import extract_skills_from_text, clean_text


def parse_job_description(raw_text: str, title: str = "") -> Dict[str, Any]:
    """Parse a job description into structured requirements."""
    cleaned = clean_text(raw_text)
    
    # 1. Determine Title
    extracted_title = title.strip()
    if not extracted_title:
        # Check first non-empty lines
        for line in cleaned.split("\n")[:4]:
            if any(term in line.lower() for term in ["engineer", "developer", "architect", "lead", "specialist", "scientist", "manager", "analyst"]):
                extracted_title = line.strip()
                break
        if not extracted_title:
            extracted_title = "Software Professional"

    # 2. Extract All Mentioned Skills
    all_skills = extract_skills_from_text(cleaned)
    
    # 3. Segregate Required vs. Preferred Skills based on sections
    required_skills = []
    preferred_skills = []
    
    lines = cleaned.split("\n")
    current_section = "general"
    
    for line in lines:
        lower_line = line.lower()
        if any(h in lower_line for h in ["preferred", "nice to have", "good to have", "plus", "bonus", "optional"]):
            current_section = "preferred"
        elif any(h in lower_line for h in ["required", "must have", "qualifications", "requirements", "core skills"]):
            current_section = "required"
            
        line_skills = extract_skills_from_text(line)
        if current_section == "preferred":
            preferred_skills.extend(line_skills)
        elif current_section == "required":
            required_skills.extend(line_skills)
            
    # Deduplicate while preserving order
    required_skills = list(dict.fromkeys(required_skills))
    preferred_skills = [s for s in list(dict.fromkeys(preferred_skills)) if s not in required_skills]
    
    # If no section headings found, treat all extracted skills as required
    if not required_skills and not preferred_skills:
        required_skills = all_skills
    elif not required_skills and all_skills:
        required_skills = [s for s in all_skills if s not in preferred_skills]

    # 4. Extract Experience Requirements (handles phrases like '3+ years of professional experience', '5 years experience')
    exp_pattern = r"(\d+(?:\.\d+)?)\s*(?:\+|-)?\s*(?:years?|yrs?)(?:\s+of)?(?:\s+[\w\s]{1,35}?)?\s+experience"
    exp_matches = re.findall(exp_pattern, cleaned, re.IGNORECASE)
    min_experience = 0
    if exp_matches:
        try:
            min_experience = int(float(exp_matches[0]))
        except ValueError:
            min_experience = 2

    # 5. Extract Education Requirements
    edu_req = "Bachelor's degree"
    if re.search(r"\b(ph\.?d|doctorate)\b", cleaned, re.IGNORECASE):
        edu_req = "Doctorate (Ph.D.)"
    elif re.search(r"\b(master'?s|m\.?s|m\.?tech)\b", cleaned, re.IGNORECASE):
        edu_req = "Master's degree"
    elif re.search(r"\b(bachelor'?s|b\.?s|b\.?tech|b\.?e)\b", cleaned, re.IGNORECASE):
        edu_req = "Bachelor's degree in CS, IT, or related field"

    return {
        "title": extracted_title,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "min_experience_years": min_experience,
        "education_requirement": edu_req,
        "extracted_requirements": {
            "title": extracted_title,
            "min_experience": min_experience,
            "education": edu_req,
            "required_skills_count": len(required_skills),
            "preferred_skills_count": len(preferred_skills)
        }
    }
