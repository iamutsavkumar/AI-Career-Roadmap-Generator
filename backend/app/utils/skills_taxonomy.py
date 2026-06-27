"""
Static taxonomy of known technical skills/technologies used for
keyword-based matching during resume parsing.

This list is intentionally broad (languages, frameworks, tools, concepts)
and feeds both the Phase 3 parser and the Phase 4+ gap-analysis engine.
Stored as a flat set for O(1) lookups, plus a normalized alias map so
variants (e.g. "ML", "Machine Learning") resolve to a canonical skill name.
"""

# Canonical skill -> list of accepted aliases / variants (lowercase)
SKILL_ALIASES = {
    "Python": ["python", "python3", "py"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js", "es6", "ecmascript"],
    "TypeScript": ["typescript", "ts"],
    "C++": ["c++", "cpp"],
    "C": ["c programming"],
    "C#": ["c#", "csharp"],
    "Go": ["golang"],
    "Rust": ["rust"],
    "R": ["r programming language", "r programming"],
    "SQL": ["sql", "mysql", "t-sql", "pl/sql"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "react.js", "reactjs"],
    "Angular": ["angular", "angular.js", "angularjs"],
    "Vue.js": ["vue", "vue.js", "vuejs"],
    "Node.js": ["node", "node.js", "nodejs"],
    "Django": ["django"],
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "Spring Boot": ["spring boot", "spring"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl"],
    "Natural Language Processing": ["natural language processing", "nlp"],
    "Computer Vision": ["computer vision", "cv"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch", "torch"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "Keras": ["keras"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "spaCy": ["spacy"],
    "OpenCV": ["opencv"],
    "Hugging Face": ["hugging face", "huggingface", "transformers"],
    "MLOps": ["mlops"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Data Visualization": ["data visualization", "dataviz"],
    "Statistics": ["statistics", "statistical analysis"],
    "Docker": ["docker", "containerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "GCP": ["gcp", "google cloud", "google cloud platform"],
    "Git": ["git", "version control"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous deployment"],
    "Linux": ["linux", "unix"],
    "REST API": ["rest api", "restful api", "rest"],
    "GraphQL": ["graphql"],
    "Microservices": ["microservices"],
    "MongoDB": ["mongodb", "mongo"],
    "PostgreSQL": ["postgresql", "postgres"],
    "Redis": ["redis"],
    "Apache Spark": ["spark", "apache spark", "pyspark"],
    "Hadoop": ["hadoop"],
    "Airflow": ["airflow", "apache airflow"],
    "Tableau": ["tableau"],
    "Power BI": ["power bi", "powerbi"],
    "Excel": ["excel", "microsoft excel"],
    "Big Data": ["big data"],
    "ETL": ["etl", "extract transform load"],
    "Data Structures": ["data structures"],
    "Algorithms": ["algorithms"],
    "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
    "Sentence Transformers": ["sentence transformers", "sentence-transformers"],
    "Jenkins": ["jenkins"],
    "Terraform": ["terraform"],
    "Bash": ["bash", "shell scripting"],
    # --- Added for Phase 4+ career role database coverage ---
    "Networking": ["networking", "computer networking", "tcp/ip"],
    "SIEM": ["siem", "security information and event management"],
    "Penetration Testing": ["penetration testing", "pen testing", "pentest", "pentesting"],
    "Cryptography": ["cryptography", "encryption"],
    "Incident Response": ["incident response"],
    "Risk Assessment": ["risk assessment", "risk management"],
    "Wireshark": ["wireshark"],
    "Nmap": ["nmap"],
    "Metasploit": ["metasploit"],
    "Splunk": ["splunk"],
}


def _validate_aliases_no_collisions() -> None:
    """
    Sanity check run at import time: ensure no alias string is assigned to
    two different canonical skills, which would make matching ambiguous.
    """
    seen: dict = {}
    for canonical, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            key = alias.lower()
            if key in seen and seen[key] != canonical:
                raise ValueError(
                    f"Alias collision: '{key}' maps to both "
                    f"'{seen[key]}' and '{canonical}'"
                )
            seen[key] = canonical


_validate_aliases_no_collisions()


def build_alias_lookup() -> dict:
    """Build a flattened lowercase alias -> canonical-name lookup dict."""
    lookup = {}
    for canonical, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            lookup[alias.lower()] = canonical
    return lookup


ALIAS_LOOKUP = build_alias_lookup()

ALL_CANONICAL_SKILLS = sorted(SKILL_ALIASES.keys())
