import unittest
from backend.app.services.nlp_normalizer import extract_skills_from_text, normalize_skill
from backend.app.services.jd_parser import parse_job_description
from backend.app.services.resume_parser import extract_email, extract_name, estimate_experience_years


class TestParsers(unittest.TestCase):
    def test_skill_normalization(self):
        self.assertEqual(normalize_skill("ml"), "Machine Learning")
        self.assertEqual(normalize_skill("postgres"), "PostgreSQL")
        self.assertEqual(normalize_skill("k8s"), "Kubernetes")
        self.assertEqual(normalize_skill("fastapi"), "FastAPI")

    def test_skill_extraction(self):
        text = "Candidate has hands-on proficiency in Python, FastAPI, Docker, and PostgreSQL."
        skills = extract_skills_from_text(text)
        self.assertIn("Python", skills)
        self.assertIn("FastAPI", skills)
        self.assertIn("Docker", skills)
        self.assertIn("PostgreSQL", skills)

    def test_jd_parser(self):
        jd_text = """Senior Python Developer
Requirements:
3+ years of experience in Python, FastAPI, and Docker.
Bachelor's degree in Computer Science.
"""
        parsed = parse_job_description(jd_text, title="Senior Python Developer")
        self.assertEqual(parsed["title"], "Senior Python Developer")
        self.assertIn("Python", parsed["required_skills"])
        self.assertIn("FastAPI", parsed["required_skills"])
        self.assertEqual(parsed["min_experience_years"], 3)

    def test_resume_helpers(self):
        sample = """Rahul Sharma
Email: rahul@example.com | Phone: 9876543210
4+ years of experience in software development.
"""
        self.assertEqual(extract_email(sample), "rahul@example.com")
        self.assertIn("Rahul", extract_name(sample))
        self.assertGreaterEqual(estimate_experience_years(sample), 4.0)


if __name__ == "__main__":
    unittest.main()
