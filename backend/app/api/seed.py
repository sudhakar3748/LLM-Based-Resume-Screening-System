from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..models.job import Job
from ..models.candidate import Candidate
from ..services.jd_parser import parse_job_description

router = APIRouter(prefix="/api/seed", tags=["Demo Data & Seeding"])

SAMPLE_JOBS = [
    {
        "title": "Senior Python Developer",
        "department": "Backend Platform",
        "raw_description": """Role: Senior Python Developer
Department: Engineering

About the Role:
We are seeking an experienced Senior Python Developer to architect, build, and optimize high-throughput distributed backend services.

Requirements:
- 3+ years of professional software engineering experience.
- Strong proficiency in Python and modern async frameworks such as FastAPI or Django.
- Robust experience with relational databases including PostgreSQL and complex SQL queries.
- Hands-on expertise with containerization using Docker.
- Cloud infrastructure experience with AWS (ECS, S3, RDS, Lambda).

Preferred Qualifications:
- Familiarity with Kubernetes (K8s) orchestration and CI/CD pipelines.
- Experience with Redis caching and asynchronous job queues like Celery.
- Bachelor's degree in Computer Science, Software Engineering, or related field.
"""
    },
    {
        "title": "Machine Learning Engineer",
        "department": "AI & Data Labs",
        "raw_description": """Role: Machine Learning Engineer
Department: Data Intelligence

About the Role:
Join our AI team to deploy scalable deep learning, NLP, and LLM-powered applications in production.

Requirements:
- 2+ years experience in Machine Learning engineering and predictive modeling.
- Core proficiency in Python, PyTorch, and Scikit-Learn.
- Strong grounding in Natural Language Processing (NLP) and Large Language Models (LLMs).
- Knowledge of Vector Databases (e.g., FAISS, ChromaDB) and RAG architectures.

Preferred Qualifications:
- Cloud deployment on AWS or GCP.
- Docker and container workflows.
- Master's degree in Data Science, AI, or Computer Science.
"""
    },
    {
        "title": "Senior Frontend Engineer",
        "department": "Product Experience",
        "raw_description": """Role: Senior Frontend Engineer
Department: Product Engineering

About the Role:
We are looking for a creative and performance-driven Frontend Engineer to build intuitive, lightning-fast web applications.

Requirements:
- 3+ years of production experience building modern web applications.
- Deep expertise in React, JavaScript, TypeScript, and modern CSS.
- Proven experience consuming REST APIs and GraphQL endpoints.
- Strong command of web performance, accessibility, and state management.

Preferred Qualifications:
- Experience with Next.js and Tailwind CSS.
- Experience with Docker and CI/CD automation.
- Bachelor's degree in Computer Science or equivalent.
"""
    }
]

SAMPLE_CANDIDATES = [
    {
        "name": "Rahul Sharma",
        "email": "rahul.sharma@example.com",
        "phone": "+91 9876543210",
        "file_name": "Rahul_Sharma_Resume.pdf",
        "experience_years": 4.2,
        "education_level": "Bachelor's",
        "skills": ["Python", "FastAPI", "PostgreSQL", "SQL", "Docker", "AWS", "Redis", "REST APIs", "Git"],
        "education_details": ["B.Tech in Computer Science and Engineering - IIT Delhi (2022)"],
        "projects_details": [
            {"summary": "Architected high-throughput microservices handling 12k req/sec using FastAPI and PostgreSQL."},
            {"summary": "Built containerized deployment pipelines with Docker and deployed to AWS ECS clusters."}
        ],
        "raw_text": """Rahul Sharma
Senior Software Engineer
Email: rahul.sharma@example.com | Phone: +91 9876543210 | Bangalore, India

PROFESSIONAL SUMMARY:
Results-driven Backend Engineer with 4.2 years of experience designing, scaling, and deploying microservices using Python, FastAPI, and PostgreSQL. Experienced in AWS cloud architecture, Docker containerization, and REST APIs.

WORK EXPERIENCE:
Senior Software Engineer - TechVanguard Solutions (2022 - Present)
- Engineered scalable microservice backends using FastAPI and async PostgreSQL, increasing response times by 35%.
- Implemented Docker containerization and automated deployments to AWS ECS.
- Designed database schemas and optimized SQL queries on multi-million row PostgreSQL tables.

Software Engineer - CloudScale Labs (2020 - 2022)
- Built internal REST APIs with Python and integrated Redis caching layers.
- Collaborated on CI/CD pipelines and unit testing.

TECHNICAL SKILLS:
Languages: Python, SQL, Bash
Frameworks & Tools: FastAPI, Docker, PostgreSQL, AWS (S3, ECS, RDS), Redis, Git, REST APIs

EDUCATION:
B.Tech in Computer Science - IIT Delhi (2016 - 2020)
"""
    },
    {
        "name": "Priya Singh",
        "email": "priya.singh@example.com",
        "phone": "+91 9811223344",
        "file_name": "Priya_Singh_Resume.pdf",
        "experience_years": 3.8,
        "education_level": "Bachelor's",
        "skills": ["Python", "Django", "PostgreSQL", "SQL", "Docker", "AWS", "Linux", "Git"],
        "education_details": ["B.E. in Information Technology - Pune University (2022)"],
        "projects_details": [
            {"summary": "Developed enterprise web platform using Python and Django with AWS S3 integration."},
            {"summary": "Migrated legacy MySQL databases to PostgreSQL with Docker containers."}
        ],
        "raw_text": """Priya Singh
Backend Engineer
Email: priya.singh@example.com | Phone: +91 9811223344 | Pune, India

PROFESSIONAL SUMMARY:
Dedicated Backend Developer with 3.8 years of hands-on experience in building secure, robust web applications in Python and Django. Skilled in PostgreSQL, AWS cloud services, and Docker.

WORK EXPERIENCE:
Backend Developer - Apex Innovations (2022 - Present)
- Developed and maintained core API backends in Python and Django for e-commerce platforms.
- Managed database migrations to PostgreSQL and provisioned AWS EC2 and S3 resources.
- Packaged services into Docker containers for streamlined deployment.

Junior Developer - DataCraft Systems (2020 - 2022)
- Wrote clean Python scripts for data ingestion and managed SQL databases.

TECHNICAL SKILLS:
Python, Django, PostgreSQL, SQL, Docker, AWS, Git, Linux

EDUCATION:
B.E. Information Technology - Pune University
"""
    },
    {
        "name": "Aman Kumar",
        "email": "aman.kumar@example.com",
        "phone": "+91 9988776655",
        "file_name": "Aman_Kumar_Resume.pdf",
        "experience_years": 2.1,
        "education_level": "Master's",
        "skills": ["Python", "Flask", "SQL", "MySQL", "Git", "REST APIs"],
        "education_details": ["MCA in Computer Applications - NIT Trichy (2024)"],
        "projects_details": [
            {"summary": "Built university portal using Python and Flask with MySQL database."}
        ],
        "raw_text": """Aman Kumar
Junior Python Developer
Email: aman.kumar@example.com | Phone: +91 9988776655

SUMMARY:
Passionate Junior Software Developer with 2.1 years of experience in Python and Flask development. Eager to expand skills into modern async frameworks and cloud infrastructure.

EXPERIENCE:
Junior Software Engineer - SoftSolutions Pvt Ltd (2024 - Present)
- Developed RESTful APIs with Python and Flask.
- Created SQL database queries for reporting modules.

TECHNICAL SKILLS:
Python, Flask, SQL, MySQL, Git, HTML/CSS

EDUCATION:
Master of Computer Applications (MCA) - NIT Trichy
"""
    },
    {
        "name": "Dr. Rohit Patel",
        "email": "rohit.patel@example.com",
        "phone": "+91 9776655443",
        "file_name": "Rohit_Patel_Resume.pdf",
        "experience_years": 3.0,
        "education_level": "Master's",
        "skills": ["Python", "Machine Learning", "PyTorch", "NLP", "Scikit-Learn", "NumPy", "Pandas", "Large Language Models", "FAISS"],
        "education_details": ["M.S. in Artificial Intelligence - IIIT Hyderabad (2023)"],
        "projects_details": [
            {"summary": "Built conversational RAG search engine using PyTorch, Hugging Face, and FAISS."},
            {"summary": "Trained domain-specific NLP classification models with 92% F1 score."}
        ],
        "raw_text": """Rohit Patel
Machine Learning & NLP Specialist
Email: rohit.patel@example.com | Phone: +91 9776655443

SUMMARY:
AI Researcher and ML Engineer with 3.0 years of experience building Natural Language Processing and Deep Learning pipelines. Specializing in PyTorch, Scikit-Learn, and LLM RAG implementations.

EXPERIENCE:
Machine Learning Engineer - NeuroAI Labs (2023 - Present)
- Implemented RAG search architectures using LangChain and FAISS vector indices.
- Fine-tuned transformer models for sentiment and entity extraction in PyTorch.

TECHNICAL SKILLS:
Python, Machine Learning, PyTorch, Scikit-Learn, NLP, Large Language Models, FAISS, Pandas, NumPy

EDUCATION:
M.S. in Artificial Intelligence - IIIT Hyderabad
"""
    },
    {
        "name": "Neha Gupta",
        "email": "neha.gupta@example.com",
        "phone": "+91 9665544332",
        "file_name": "Neha_Gupta_Resume.pdf",
        "experience_years": 3.5,
        "education_level": "Bachelor's",
        "skills": ["React", "JavaScript", "TypeScript", "Next.js", "CSS", "HTML", "REST APIs", "Git", "Docker"],
        "education_details": ["B.Tech in Computer Science - DTU Delhi (2022)"],
        "projects_details": [
            {"summary": "Engineered high-performance React dashboard with responsive design and theme customization."},
            {"summary": "Developed reusable UI design system in TypeScript and Tailwind."}
        ],
        "raw_text": """Neha Gupta
Senior Frontend Engineer
Email: neha.gupta@example.com | Phone: +91 9665544332

SUMMARY:
Frontend specialist with 3.5 years of experience developing sleek, accessible web applications in React and TypeScript. Passionate about state management, animations, and high lighthouse scores.

EXPERIENCE:
Frontend Engineer - PixelPerfect Technologies (2022 - Present)
- Built interactive client-facing dashboards using React and Next.js.
- Integrated backend REST APIs and optimized Core Web Vitals.

TECHNICAL SKILLS:
React, JavaScript, TypeScript, Next.js, CSS, REST APIs, Git, Docker

EDUCATION:
B.Tech in Computer Science - Delhi Technological University
"""
    }
]


@router.post("/run-seed")
def seed_demo_data(db: Session = Depends(get_db)):
    """
    Populate realistic demo jobs and candidates for instant testing and presentation.
    Idempotent: skips existing entries if already populated.
    """
    created_jobs_count = 0
    created_candidates_count = 0

    # 1. Seed Jobs
    for j_data in SAMPLE_JOBS:
        existing = db.query(Job).filter(Job.title == j_data["title"]).first()
        if not existing:
            parsed = parse_job_description(j_data["raw_description"], title=j_data["title"])
            job = Job(
                title=j_data["title"],
                department=j_data["department"],
                raw_description=j_data["raw_description"],
                min_experience_years=parsed["min_experience_years"],
                education_requirement=parsed["education_requirement"],
            )
            job.required_skills = parsed["required_skills"]
            job.preferred_skills = parsed["preferred_skills"]
            job.extracted_requirements = parsed["extracted_requirements"]
            db.add(job)
            created_jobs_count += 1

    # 2. Seed Candidates
    for c_data in SAMPLE_CANDIDATES:
        existing = db.query(Candidate).filter(Candidate.name == c_data["name"]).first()
        if not existing:
            cand = Candidate(
                name=c_data["name"],
                email=c_data["email"],
                phone=c_data["phone"],
                file_name=c_data["file_name"],
                raw_text=c_data["raw_text"],
                experience_years=c_data["experience_years"],
                education_level=c_data["education_level"]
            )
            cand.skills = c_data["skills"]
            cand.experience_details = []
            cand.education_details = c_data["education_details"]
            cand.projects_details = c_data["projects_details"]
            db.add(cand)
            created_candidates_count += 1

    db.commit()

    return {
        "status": "success",
        "message": f"Seeded {created_jobs_count} jobs and {created_candidates_count} candidates.",
        "total_jobs": db.query(Job).count(),
        "total_candidates": db.query(Candidate).count()
    }
