"""
LLM Service — Gemini-powered AI Recruiter Copilot
--------------------------------------------------
Priority order:
  1. Google Gemini 1.5 Flash  (if GEMINI_API_KEY is set)
  2. Offline evidence synthesis  (always works, zero API cost)

Gemini integration features:
  - Uses gemini-2.0-flash (fast, cheap, high-quality)
  - Structured JSON output via response_mime_type
  - Automatic retry with exponential backoff (up to 3 attempts)
  - Rich recruiter-focused prompt with full candidate context
  - Validates and sanitises the JSON response before returning
  - Seamlessly falls back to offline on any error
"""

from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Gemini configuration
# ---------------------------------------------------------------------------
GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_TIMEOUT = 30        # seconds per request
GEMINI_MAX_RETRIES = 3
GEMINI_RETRY_DELAY = 1.5   # seconds (doubles each retry)

_EXPECTED_KEYS = {"ai_summary", "strengths", "gaps", "interview_questions", "recommendation"}
_VALID_RECS = {"SHORTLIST", "REVIEW", "REJECT"}


# ---------------------------------------------------------------------------
# Prompt builder
# ---------------------------------------------------------------------------
def _build_gemini_prompt(
    candidate_data: Dict[str, Any],
    job_data: Dict[str, Any],
    score_data: Dict[str, Any],
) -> str:
    name = candidate_data.get("name", "The Candidate")
    job_title = job_data.get("title", "the role")
    dept = job_data.get("department", "")
    matched = score_data.get("matched_skills", [])
    missing = score_data.get("missing_skills", [])
    exp_years = candidate_data.get("experience_years", 0)
    req_exp = job_data.get("min_experience_years", 0)
    edu = candidate_data.get("education_level", "Bachelor's")
    overall = score_data.get("overall_score", 0)
    skills_score = score_data.get("skills_score", 0)
    sem_score = score_data.get("semantic_score", 0)
    rec = score_data.get("recommendation", "REVIEW")
    all_skills = candidate_data.get("skills", [])

    matched_str = ", ".join(matched[:8]) if matched else "None identified"
    missing_str = ", ".join(missing[:5]) if missing else "None"
    all_skills_str = ", ".join(all_skills[:15]) if all_skills else "Not extracted"

    return f"""You are an expert technical recruiter at a top-tier technology company.
Analyse the following candidate profile against the job opening and produce a precise, 
insightful recruiter briefing in JSON format.

## Job Opening
- **Title**: {job_title}{f' | Department: {dept}' if dept else ''}
- **Required Experience**: {req_exp}+ years
- **Required Skills**: {', '.join(job_data.get('required_skills', [])) or 'Not specified'}
- **Preferred Skills**: {', '.join(job_data.get('preferred_skills', [])) or 'Not specified'}

## Candidate Profile
- **Name**: {name}
- **Experience**: {exp_years} years
- **Education**: {edu}
- **All Detected Skills**: {all_skills_str}

## AI Scoring Results
- **Overall Match Score**: {overall}%  
- **Skills Alignment**: {skills_score}% | **Semantic Fit**: {sem_score}%
- **Matched Required Skills**: {matched_str}
- **Missing Required Skills**: {missing_str}
- **System Recommendation**: {rec}

## Your Task
Respond ONLY with a valid JSON object (no markdown, no extra text):

{{
  "ai_summary": "3-4 sentences of sharp, evidence-based executive summary for the hiring manager. Be specific — mention actual skill names, years of experience, and concrete verdict.",
  "strengths": ["strength 1 — be specific and evidence-based", "strength 2", "strength 3"],
  "gaps": ["gap 1 — frame constructively, not harshly", "gap 2 if applicable"],
  "interview_questions": [
    "Technical question directly testing a matched skill or key responsibility",
    "Question probing a missing skill or potential concern",
    "Behavioral / situational question relevant to this seniority level"
  ],
  "recommendation": "{rec}"
}}

Rules:
- Keep recommendation as "{rec}" unless the evidence strongly contradicts it (then justify in summary).
- Strengths and gaps must reference specific skills or facts from the profile above.
- Interview questions must be concrete and specific — not generic HR questions.
- ai_summary must mention the overall score percentage.
"""


# ---------------------------------------------------------------------------
# Gemini API caller
# ---------------------------------------------------------------------------
def _call_gemini(prompt: str, api_key: str) -> Dict[str, Any]:
    """
    POST to Gemini REST API and return parsed JSON dict.
    Raises on non-recoverable errors; caller handles retries.
    """
    url = f"{GEMINI_API_BASE}/{GEMINI_MODEL}:generateContent?key={api_key}"

    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 1024,
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
        ]
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=GEMINI_TIMEOUT) as resp:
        raw = resp.read().decode("utf-8")

    result = json.loads(raw)

    # Extract text — handle thinking models that may have empty parts before content
    candidates = result.get("candidates", [])
    if not candidates:
        raise ValueError("No candidates in Gemini response")

    content = candidates[0].get("content", {})
    parts = content.get("parts", [])

    # Find the first non-empty text part
    text_part = ""
    for part in parts:
        t = part.get("text", "").strip()
        if t:
            text_part = t
            break

    if not text_part:
        raise ValueError(f"Empty Gemini response. finishReason={candidates[0].get('finishReason', '?')}")

    # Strip potential markdown code fences
    cleaned = text_part.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```", 2)[-1].strip()
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()

    # Try direct parse first
    try:
        parsed: Dict[str, Any] = json.loads(cleaned)
        return parsed
    except json.JSONDecodeError:
        pass

    # Regex fallback: extract first {...} JSON block from mixed text
    import re as _re
    json_match = _re.search(r'\{.*\}', cleaned, _re.DOTALL)
    if json_match:
        parsed = json.loads(json_match.group())
        return parsed

    raise json.JSONDecodeError("No valid JSON found in Gemini response", cleaned, 0)


def _validate_gemini_response(parsed: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure required keys exist and values are the right types."""
    # Guarantee all keys exist
    parsed.setdefault("ai_summary", "")
    parsed.setdefault("strengths", [])
    parsed.setdefault("gaps", [])
    parsed.setdefault("interview_questions", [])
    parsed.setdefault("recommendation", "REVIEW")

    # Sanitise recommendation
    rec = str(parsed["recommendation"]).upper().strip()
    parsed["recommendation"] = rec if rec in _VALID_RECS else "REVIEW"

    # Ensure lists
    for key in ("strengths", "gaps", "interview_questions"):
        if not isinstance(parsed[key], list):
            parsed[key] = [str(parsed[key])] if parsed[key] else []

    return parsed


def _call_gemini_with_retry(prompt: str, api_key: str) -> Dict[str, Any] | None:
    """Retry Gemini up to GEMINI_MAX_RETRIES times with exponential backoff."""
    delay = GEMINI_RETRY_DELAY
    for attempt in range(1, GEMINI_MAX_RETRIES + 1):
        try:
            parsed = _call_gemini(prompt, api_key)
            validated = _validate_gemini_response(parsed)
            logger.info(f"✅ Gemini responded successfully (attempt {attempt}).")
            return validated
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503):  # rate-limit or overload → retry
                logger.warning(f"Gemini rate-limited (attempt {attempt}). Retrying in {delay}s…")
                time.sleep(delay)
                delay *= 2
            else:
                logger.error(f"Gemini HTTP {exc.code}: {exc.reason}. Falling back to offline.")
                return None
        except json.JSONDecodeError as exc:
            logger.warning(f"Gemini JSON parse error (attempt {attempt}): {exc}. Retrying…")
            time.sleep(delay)
            delay *= 2
        except Exception as exc:
            logger.error(f"Gemini unexpected error: {exc}. Falling back to offline.")
            return None

    logger.error("Gemini max retries exceeded. Using offline synthesis.")
    return None


# ---------------------------------------------------------------------------
# Offline fallback (always available)
# ---------------------------------------------------------------------------
def generate_offline_explanation(
    candidate_data: Dict[str, Any],
    job_data: Dict[str, Any],
    score_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Rule-based evidence synthesis — works with zero external dependencies.
    Produces high-quality structured output using deterministic templates.
    """
    name = candidate_data.get("name", "The candidate")
    job_title = job_data.get("title", "the role")
    matched = score_data.get("matched_skills", [])
    missing = score_data.get("missing_skills", [])
    exp_years = candidate_data.get("experience_years", 0)
    req_exp = job_data.get("min_experience_years", 0)
    rec = score_data.get("recommendation", "REVIEW")
    overall = score_data.get("overall_score", 0)

    if rec == "SHORTLIST":
        summary = (
            f"{name} is an excellent match ({overall}%) for {job_title}. "
            f"The candidate demonstrates strong command in {', '.join(matched[:3]) if matched else 'core stacks'} "
            f"and brings {exp_years} years of industry experience that meets or exceeds the requirement. "
            f"Recommended for immediate interview."
        )
    elif rec == "REVIEW":
        summary = (
            f"{name} scores {overall}% for {job_title} — a competitive but incomplete match. "
            f"Strong expertise in {', '.join(matched[:2]) if matched else 'key areas'} is noted, "
            f"however further evaluation is warranted regarding "
            f"{', '.join(missing[:2]) if missing else 'depth of experience'}."
        )
    else:
        summary = (
            f"{name} scores {overall}% for {job_title} — below the shortlisting threshold. "
            f"Critical competency gaps in {', '.join(missing[:3]) if missing else 'core requirements'} "
            f"suggest the candidate is not yet ready for this specific role."
        )

    interview_questions: List[str] = []
    if matched:
        interview_questions.append(
            f"Walk us through a production system you built using {matched[0]} — "
            f"what were the key design decisions and trade-offs?"
        )
    if missing:
        interview_questions.append(
            f"This role requires {missing[0]}. Describe your familiarity with it "
            f"and how quickly you could reach production proficiency."
        )
    if exp_years < req_exp:
        interview_questions.append(
            f"This position requires {req_exp}+ years. How have your hands-on "
            f"projects compensated for the experience gap?"
        )
    else:
        interview_questions.append(
            "Describe the most complex technical problem you've solved in the past 12 months."
        )

    return {
        "ai_summary": summary,
        "strengths": score_data.get("strengths", []),
        "gaps": score_data.get("gaps", []),
        "interview_questions": interview_questions,
        "recommendation": rec,
    }


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------
def generate_candidate_explanation(
    candidate_data: Dict[str, Any],
    job_data: Dict[str, Any],
    score_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Generate AI-powered candidate explanation.

    Tries Gemini 2.0 Flash first (if GEMINI_API_KEY is configured),
    then seamlessly falls back to offline evidence synthesis.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key:
        logger.info(f"🤖 Gemini API key found — calling {GEMINI_MODEL}…")
        prompt = _build_gemini_prompt(candidate_data, job_data, score_data)
        result = _call_gemini_with_retry(prompt, api_key)
        if result:
            return result
        logger.warning("Gemini failed — using offline synthesis as fallback.")
    else:
        logger.info("No GEMINI_API_KEY set — using offline synthesis.")

    return generate_offline_explanation(candidate_data, job_data, score_data)


def get_llm_provider() -> str:
    """Return a human-readable label for the currently active LLM provider."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return f"Gemini 3.5 Flash Lite" if key else "Offline Evidence Synthesis"
