"""
Static mapping of skills to learning difficulty tiers
(Beginner / Intermediate / Advanced), used by the Roadmap Generator (Phase 6)
to bucket a user's missing skills into a progressive learning path.

Skills not explicitly listed default to "Intermediate" — a reasonable
middle-ground assumption for unclassified or niche technologies.
"""

from typing import Dict

SKILL_LEVELS: Dict[str, str] = {
    # --- Beginner: foundational languages, syntax, core concepts ---
    "Python": "Beginner",
    "Java": "Beginner",
    "JavaScript": "Beginner",
    "TypeScript": "Beginner",
    "C": "Beginner",
    "C++": "Beginner",
    "C#": "Beginner",
    "Go": "Beginner",
    "Rust": "Beginner",
    "R": "Beginner",
    "HTML": "Beginner",
    "CSS": "Beginner",
    "SQL": "Beginner",
    "Git": "Beginner",
    "Excel": "Beginner",
    "Statistics": "Beginner",
    "Data Structures": "Beginner",
    "Algorithms": "Beginner",
    "Linux": "Beginner",
    "Bash": "Beginner",
    "Tailwind CSS": "Beginner",
    "Networking": "Beginner",
    "Jupyter": "Beginner",
    "VS Code": "Beginner",
    "Postman": "Beginner",
    "Figma": "Beginner",
    "Webpack": "Intermediate",

    # --- Intermediate: frameworks, applied tools, data work ---
    "React": "Intermediate",
    "Angular": "Intermediate",
    "Vue.js": "Intermediate",
    "Node.js": "Intermediate",
    "Django": "Intermediate",
    "Flask": "Intermediate",
    "FastAPI": "Intermediate",
    "Spring Boot": "Intermediate",
    "Machine Learning": "Intermediate",
    "Data Analysis": "Intermediate",
    "Data Visualization": "Intermediate",
    "Pandas": "Intermediate",
    "NumPy": "Intermediate",
    "scikit-learn": "Intermediate",
    "Docker": "Intermediate",
    "REST API": "Intermediate",
    "GraphQL": "Intermediate",
    "MongoDB": "Intermediate",
    "PostgreSQL": "Intermediate",
    "Redis": "Intermediate",
    "Tableau": "Intermediate",
    "Power BI": "Intermediate",
    "ETL": "Intermediate",
    "Big Data": "Intermediate",
    "AWS": "Intermediate",
    "Azure": "Intermediate",
    "GCP": "Intermediate",
    "Jenkins": "Intermediate",
    "Terraform": "Intermediate",
    "CI/CD": "Intermediate",
    "Cryptography": "Intermediate",
    "Risk Assessment": "Intermediate",
    "Wireshark": "Intermediate",
    "Nmap": "Intermediate",

    # --- Advanced: deep specialization, distributed systems, research-adjacent ---
    "Deep Learning": "Advanced",
    "Natural Language Processing": "Advanced",
    "Computer Vision": "Advanced",
    "TensorFlow": "Advanced",
    "PyTorch": "Advanced",
    "Keras": "Advanced",
    "spaCy": "Advanced",
    "OpenCV": "Advanced",
    "Hugging Face": "Advanced",
    "Sentence Transformers": "Advanced",
    "MLOps": "Advanced",
    "Kubernetes": "Advanced",
    "Microservices": "Advanced",
    "Apache Spark": "Advanced",
    "Hadoop": "Advanced",
    "Airflow": "Advanced",
    "Penetration Testing": "Advanced",
    "SIEM": "Advanced",
    "Incident Response": "Advanced",
    "Metasploit": "Advanced",
    "Splunk": "Advanced",
}

DEFAULT_LEVEL = "Intermediate"

LEVEL_ORDER = ["Beginner", "Intermediate", "Advanced"]


def get_skill_level(skill: str) -> str:
    """Return the difficulty tier for a skill, defaulting to Intermediate if unclassified."""
    return SKILL_LEVELS.get(skill, DEFAULT_LEVEL)
