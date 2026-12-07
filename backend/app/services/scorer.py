from typing import Dict, Any, List, Optional
from ..schemas.screening import ScoreWeights


def calculate_skills_score(candidate_skills: List[str], required_skills: List[str], preferred_skills: List[str]) -> Dict[str, Any]:
    """
    Calculate skill alignment, identifying matched and missing requirements.
    """
    if not required_skills:
        return {
            "score": 85.0 if candidate_skills else 50.0,
            "matched_skills": candidate_skills,
            "missing_skills": []
        }

    c_skills_set = set(s.lower() for s in candidate_skills)
    
    matched = []
    missing = []
    
    for req in required_skills:
        if req.lower() in c_skills_set:
            matched.append(req)
        else:
            missing.append(req)
            
    # Base match on required skills
    base_ratio = len(matched) / len(required_skills)
    raw_score = base_ratio * 100.0
    
    # Bonus for matching preferred skills (up to +10%)
    pref_matched = [p for p in preferred_skills if p.lower() in c_skills_set]
    bonus = min(len(pref_matched) * 3.0, 10.0)
    
    final_score = min(round(raw_score + bonus, 1), 100.0)
    
    return {
        "score": final_score,
        "matched_skills": matched + pref_matched,
        "missing_skills": missing
    }


def calculate_experience_score(candidate_years: float, required_years: int) -> float:
    """Calculate experience suitability score."""
    if required_years <= 0:
        return 95.0
        
    if candidate_years >= required_years:
        # Give full marks, plus slight bonus for seasoned experience up to 100
        return 100.0
    else:
        # Partial credit
        ratio = candidate_years / required_years
        return round(max(ratio * 85.0, 20.0), 1)


def calculate_education_score(candidate_level: str, required_level: str) -> float:
    """Compare candidate education with job requirement."""
    hierarchy = {
        "Doctorate": 4,
        "Master's": 3,
        "Bachelor's": 2,
        "Associate": 1,
        "High School": 0
    }
    
    c_rank = hierarchy.get(candidate_level, 2)
    
    req_rank = 2
    for level, rank in hierarchy.items():
        if level.lower() in required_level.lower():
            req_rank = rank
            break
            
    if c_rank >= req_rank:
        return 100.0 if c_rank > req_rank else 90.0
    elif c_rank == req_rank - 1:
        return 75.0
    else:
        return 60.0


def calculate_projects_score(projects_details: List[Dict[str, Any]], matched_skills: List[str]) -> float:
    """Evaluate candidate projects count and depth."""
    if not projects_details:
        return 50.0
        
    count_score = min(len(projects_details) * 20.0, 70.0)
    # Check if project descriptions reference any matched skills
    skill_mentions = 0
    for proj in projects_details:
        summary = proj.get("summary", "").lower()
        if any(skill.lower() in summary for skill in matched_skills):
            skill_mentions += 1
            
    relevance_bonus = min(skill_mentions * 15.0, 30.0)
    return round(min(count_score + relevance_bonus, 100.0), 1)


def calculate_candidate_score(
    candidate: Any,
    job: Any,
    semantic_score: float,
    weights: Optional[ScoreWeights] = None
) -> Dict[str, Any]:
    """
    Combine all scoring dimensions into a transparent weighted final score.
    """
    w = weights or ScoreWeights()
    
    # 1. Skills score
    skill_eval = calculate_skills_score(candidate.skills, job.required_skills, job.preferred_skills)
    skills_score = skill_eval["score"]
    matched_skills = skill_eval["matched_skills"]
    missing_skills = skill_eval["missing_skills"]
    
    # 2. Experience score
    experience_score = calculate_experience_score(candidate.experience_years, job.min_experience_years)
    
    # 3. Education score
    education_score = calculate_education_score(candidate.education_level, job.education_requirement)
    
    # 4. Projects score
    projects_score = calculate_projects_score(candidate.projects_details, matched_skills)
    
    # 5. Composite score calculation
    overall = (
        (w.skills_weight * skills_score) +
        (w.experience_weight * experience_score) +
        (w.education_weight * education_score) +
        (w.projects_weight * projects_score) +
        (w.semantic_weight * semantic_score)
    )
    overall_score = round(overall, 1)
    
    # 6. Recommendation determination
    if overall_score >= 82.0 and len(missing_skills) <= 1:
        recommendation = "SHORTLIST"
    elif overall_score >= 65.0:
        recommendation = "REVIEW"
    else:
        recommendation = "REJECT"
        
    # 7. Strengths & Gaps Identification
    strengths = []
    gaps = []
    
    if len(matched_skills) >= 3:
        strengths.append(f"Strong alignment in core technologies: {', '.join(matched_skills[:4])}")
    if candidate.experience_years >= job.min_experience_years:
        strengths.append(f"Exceeds/Meets experience requirement ({candidate.experience_years} yrs vs {job.min_experience_years} yrs required)")
    if semantic_score >= 75.0:
        strengths.append("High semantic alignment between resume background and JD responsibilities")
        
    if missing_skills:
        gaps.append(f"Missing or unverified required skills: {', '.join(missing_skills)}")
    if candidate.experience_years < job.min_experience_years:
        gaps.append(f"Has {candidate.experience_years} years experience; job asks for {job.min_experience_years}+ years")
        
    if not strengths:
        strengths.append("Relevant academic background or transferable skills")
    if not gaps:
        gaps.append("No critical skill or experience deficiencies identified")
        
    return {
        "overall_score": overall_score,
        "skills_score": skills_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "projects_score": projects_score,
        "semantic_score": semantic_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "strengths": strengths,
        "gaps": gaps,
        "recommendation": recommendation
    }
