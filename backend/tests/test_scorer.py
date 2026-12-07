import unittest
from backend.app.services.scorer import (
    calculate_skills_score,
    calculate_experience_score,
    calculate_education_score,
    calculate_candidate_score,
)
from backend.app.schemas.screening import ScoreWeights


class MockCandidate:
    name = "Test Candidate"
    skills = ["Python", "FastAPI", "PostgreSQL", "Docker"]
    experience_years = 4.0
    education_level = "Bachelor's"
    projects_details = [{"summary": "Built high performance microservices with FastAPI"}]


class MockJob:
    title = "Python Engineer"
    required_skills = ["Python", "FastAPI", "PostgreSQL", "Docker", "AWS"]
    preferred_skills = ["Kubernetes"]
    min_experience_years = 3
    education_requirement = "Bachelor's degree"


class TestScorer(unittest.TestCase):
    def test_skills_calculation(self):
        eval_res = calculate_skills_score(
            candidate_skills=["Python", "FastAPI", "PostgreSQL"],
            required_skills=["Python", "FastAPI", "PostgreSQL", "Docker"],
            preferred_skills=["AWS"]
        )
        # 3 out of 4 matched = 75.0%
        self.assertEqual(eval_res["score"], 75.0)
        self.assertIn("Python", eval_res["matched_skills"])
        self.assertIn("Docker", eval_res["missing_skills"])

    def test_experience_calculation(self):
        # Exceeds requirements
        self.assertEqual(calculate_experience_score(5.0, 3), 100.0)
        # Partial match
        self.assertLess(calculate_experience_score(1.5, 3), 85.0)

    def test_overall_candidate_scoring(self):
        candidate = MockCandidate()
        job = MockJob()
        score = calculate_candidate_score(candidate, job, semantic_score=85.0)
        
        self.assertGreaterEqual(score["overall_score"], 80.0)
        self.assertEqual(score["recommendation"], "SHORTLIST")
        self.assertIn("AWS", score["missing_skills"])
        self.assertGreater(len(score["strengths"]), 0)


if __name__ == "__main__":
    unittest.main()
