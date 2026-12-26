"""Curated skill taxonomy used by the ResumeIQ analyzer.

The taxonomy maps a category to canonical skill names, each with the
aliases / spellings that should be recognised as that skill in free text.
Keeping this data in one place makes the engine transparent: every skill
ResumeIQ can detect is listed here, and adding a skill is a one-line change.
"""

from __future__ import annotations

import re
from typing import Dict, List

# category -> canonical skill -> list of aliases (lowercase, as written in text)
SKILL_TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Languages": {
        "Python": ["python"],
        "JavaScript": ["javascript", "js", "ecmascript"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java"],
        "C++": ["c++", "cpp"],
        "C": ["c language", "c programming"],
        "C#": ["c#", "csharp", "c sharp"],
        "Go": ["golang", "go language"],
        "Rust": ["rust"],
        "Kotlin": ["kotlin"],
        "Swift": ["swift"],
        "Dart": ["dart"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "SQL": ["sql"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "R": ["r language", "r programming"],
        "Scala": ["scala"],
        "Bash": ["bash", "shell scripting", "shell script"],
    },
    "Frameworks & Libraries": {
        "React": ["react", "react.js", "reactjs"],
        "Angular": ["angular"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Next.js": ["next.js", "nextjs"],
        "Node.js": ["node.js", "nodejs", "node js"],
        "Express": ["express", "express.js", "expressjs"],
        "FastAPI": ["fastapi"],
        "Flask": ["flask"],
        "Django": ["django"],
        "Spring Boot": ["spring boot", "springboot"],
        "Flutter": ["flutter"],
        "React Native": ["react native"],
        "Tailwind CSS": ["tailwind", "tailwind css"],
        "NumPy": ["numpy"],
        "Pandas": ["pandas"],
        "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "TensorFlow": ["tensorflow"],
        "PyTorch": ["pytorch"],
        "Keras": ["keras"],
        "LangChain": ["langchain"],
        "Hugging Face": ["hugging face", "huggingface"],
        "OpenCV": ["opencv"],
        "REST APIs": ["rest api", "rest apis", "restful", "restful api"],
        "GraphQL": ["graphql"],
        "Vite": ["vite"],
        "Redux": ["redux"],
    },
    "Databases": {
        "MySQL": ["mysql"],
        "PostgreSQL": ["postgresql", "postgres"],
        "MongoDB": ["mongodb", "mongo db", "mongo"],
        "SQLite": ["sqlite"],
        "Redis": ["redis"],
        "Firebase": ["firebase"],
        "Firestore": ["firestore", "cloud firestore"],
        "Supabase": ["supabase"],
        "DynamoDB": ["dynamodb"],
        "Elasticsearch": ["elasticsearch"],
        "Cassandra": ["cassandra"],
        "Oracle": ["oracle db", "oracle database"],
        "SQL Server": ["sql server", "mssql"],
    },
    "Cloud & DevOps": {
        "AWS": ["aws", "amazon web services"],
        "Azure": ["azure", "microsoft azure"],
        "Google Cloud": ["google cloud", "gcp", "google cloud platform"],
        "Docker": ["docker"],
        "Kubernetes": ["kubernetes", "k8s"],
        "CI/CD": ["ci/cd", "continuous integration", "continuous delivery",
                  "continuous deployment"],
        "GitHub Actions": ["github actions"],
        "Jenkins": ["jenkins"],
        "Terraform": ["terraform"],
        "Linux": ["linux"],
        "Nginx": ["nginx"],
        "Vercel": ["vercel"],
        "Netlify": ["netlify"],
        "Heroku": ["heroku"],
        "Serverless": ["serverless"],
        "Microservices": ["microservices", "micro-services"],
    },
    "AI / ML & Data": {
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning", "dl"],
        "Natural Language Processing": ["natural language processing", "nlp"],
        "Computer Vision": ["computer vision"],
        "Large Language Models": ["large language model", "large language models",
                                  "llm", "llms"],
        "Generative AI": ["generative ai", "genai", "gen ai"],
        "Prompt Engineering": ["prompt engineering"],
        "RAG": ["rag", "retrieval augmented generation",
                "retrieval-augmented generation"],
        "Embeddings": ["embeddings", "vector embeddings"],
        "Vector Databases": ["vector database", "vector databases", "vector db",
                             "pinecone", "chroma", "faiss", "weaviate"],
        "Data Analysis": ["data analysis", "data analytics"],
        "Data Structures": ["data structures", "dsa"],
        "Algorithms": ["algorithms"],
        "Statistics": ["statistics", "statistical analysis"],
        "A/B Testing": ["a/b testing", "ab testing"],
        "MLOps": ["mlops"],
        "Transformers": ["transformers", "transformer models"],
        "Chatbots": ["chatbot", "chatbots"],
    },
    "Tools & Practices": {
        "Git": ["git"],
        "GitHub": ["github"],
        "GitLab": ["gitlab"],
        "Docker Compose": ["docker compose"],
        "Postman": ["postman"],
        "Jira": ["jira"],
        "Agile": ["agile", "scrum", "kanban"],
        "Unit Testing": ["unit testing", "unit tests", "pytest", "jest"],
        "OOP": ["oop", "object oriented programming",
                "object-oriented programming"],
        "System Design": ["system design"],
        "Figma": ["figma"],
        "VS Code": ["vs code", "visual studio code"],
        "Excel": ["excel", "microsoft excel"],
        "Power BI": ["power bi"],
        "Tableau": ["tableau"],
        "Selenium": ["selenium"],
        "Android": ["android"],
        "iOS": ["ios"],
        "Web Development": ["web development"],
        "Full-Stack Development": ["full-stack", "full stack", "fullstack"],
        "Frontend Development": ["frontend", "front-end", "front end"],
        "Backend Development": ["backend", "back-end", "back end"],
    },
}

# Flat alias -> (canonical, category) lookup, built once at import time.
_ALIAS_INDEX: Dict[str, tuple] = {}
for _category, _skills in SKILL_TAXONOMY.items():
    for _canonical, _aliases in _skills.items():
        _ALIAS_INDEX[_canonical.lower()] = (_canonical, _category)
        for _alias in _aliases:
            _ALIAS_INDEX[_alias.lower()] = (_canonical, _category)


def _alias_pattern(alias: str) -> re.Pattern:
    """Word-boundary regex for an alias, safe for symbols like C++ / Node.js."""
    escaped = re.escape(alias)
    # \b does not work next to '+'/'#', so use lookarounds for alphanumerics.
    return re.compile(r"(?<![a-z0-9])" + escaped + r"(?![a-z0-9])",
                      re.IGNORECASE)


# Pre-compiled patterns, longest alias first so "react native" wins over "react".
_PATTERNS = sorted(
    ((_alias_pattern(alias), canonical, category)
     for alias, (canonical, category) in _ALIAS_INDEX.items()),
    key=lambda item: -len(item[0].pattern),
)


def extract_skills(text: str) -> Dict[str, List[str]]:
    """Extract recognised skills from free text, grouped by category.

    Returns a dict like ``{"Languages": ["Python", "SQL"], ...}`` with
    categories in taxonomy order and skills sorted alphabetically.
    Empty or non-string input returns an empty dict.
    """
    if not text or not isinstance(text, str):
        return {}
    found: Dict[str, set] = {}
    for pattern, canonical, category in _PATTERNS:
        if pattern.search(text):
            found.setdefault(category, set()).add(canonical)
    return {
        category: sorted(found[category])
        for category in SKILL_TAXONOMY
        if category in found
    }


def flatten_skills(grouped: Dict[str, List[str]]) -> List[str]:
    """Flatten a grouped skill dict into a sorted list of skill names."""
    skills = set()
    for names in grouped.values():
        skills.update(names)
    return sorted(skills)


def skill_category(skill: str) -> str | None:
    """Return the category a canonical skill belongs to, if known."""
    entry = _ALIAS_INDEX.get(skill.lower())
    return entry[1] if entry else None


def total_known_skills() -> int:
    """Number of canonical skills in the taxonomy."""
    return sum(len(skills) for skills in SKILL_TAXONOMY.values())
