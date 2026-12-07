import re
from typing import List, Set, Dict

# Comprehensive canonical skills dictionary and synonym mapping
SYNONYM_MAP: Dict[str, str] = {
    # Programming Languages
    "py": "Python",
    "python": "Python",
    "python3": "Python",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "golang": "Go",
    "go": "Go",
    "rust": "Rust",
    "java": "Java",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "csharp": "C#",
    "ruby": "Ruby",
    "php": "PHP",
    "scala": "Scala",
    "kotlin": "Kotlin",
    "swift": "Swift",
    
    # Frameworks & Libraries
    "fastapi": "FastAPI",
    "fast-api": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "react": "React",
    "react.js": "React",
    "reactjs": "React",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "vue": "Vue.js",
    "vue.js": "Vue.js",
    "vuejs": "Vue.js",
    "angular": "Angular",
    "node": "Node.js",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "express": "Express.js",
    "express.js": "Express.js",
    "spring": "Spring Boot",
    "spring boot": "Spring Boot",
    "springboot": "Spring Boot",
    "dotnet": ".NET",
    ".net": ".NET",
    "graphql": "GraphQL",
    "rest": "REST APIs",
    "restful": "REST APIs",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    
    # AI & ML
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "machine-learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "cv": "Computer Vision",
    "computer vision": "Computer Vision",
    "llm": "Large Language Models",
    "llms": "Large Language Models",
    "large language model": "Large Language Models",
    "large language models": "Large Language Models",
    "genai": "Generative AI",
    "generative ai": "Generative AI",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "keras": "Keras",
    "scikit-learn": "Scikit-Learn",
    "scikit learn": "Scikit-Learn",
    "sklearn": "Scikit-Learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "huggingface": "Hugging Face",
    "hugging face": "Hugging Face",
    "langchain": "LangChain",
    "llamaindex": "LlamaIndex",
    "rag": "RAG",
    "faiss": "FAISS",
    "chromadb": "ChromaDB",
    "pinecone": "Pinecone",
    "qdrant": "Qdrant",
    
    # Databases & Storage
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "sql": "SQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "redis": "Redis",
    "cassandra": "Cassandra",
    "dynamodb": "DynamoDB",
    "elasticsearch": "Elasticsearch",
    
    # Cloud & DevOps
    "aws": "AWS",
    "amazon web services": "AWS",
    "gcp": "GCP",
    "google cloud": "GCP",
    "google cloud platform": "GCP",
    "azure": "Azure",
    "microsoft azure": "Azure",
    "docker": "Docker",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "linux": "Linux",
    "celery": "Celery",
    "rabbitmq": "RabbitMQ",
    "kafka": "Apache Kafka",
    "apache kafka": "Apache Kafka",
}

# Distinct skills list for pattern compilation
ALL_CANONICAL_SKILLS = sorted(list(set(SYNONYM_MAP.values())), key=len, reverse=True)


def normalize_skill(skill: str) -> str:
    """Normalize a raw skill string to canonical form."""
    cleaned = skill.strip().lower()
    return SYNONYM_MAP.get(cleaned, skill.strip().title())


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract technical and domain skills from freeform text using
    the canonical dictionary and regex word-boundary matching.
    """
    if not text:
        return []
        
    found_skills: Set[str] = set()
    lowered_text = text.lower()
    
    # Check each synonym key in text with regex word boundary
    for key, canonical in SYNONYM_MAP.items():
        # Handle special characters in keys (like c++, .net, ci/cd)
        pattern = r"(?<![\w])" + re.escape(key) + r"(?![\w])"
        if re.search(pattern, lowered_text):
            found_skills.add(canonical)
            
    return sorted(list(found_skills))


def clean_text(text: str) -> str:
    """Clean and normalize general text."""
    if not text:
        return ""
    # Normalize unicode spaces, remove redundant blank lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()
