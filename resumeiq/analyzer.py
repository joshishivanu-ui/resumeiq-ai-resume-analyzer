"""Core ResumeIQ analysis engine.

ResumeIQ is a transparent NLP keyword / skill-matching engine — no external
API keys, no black box. It compares a resume (plain text) against a job
description and produces an ATS-style match score with a full breakdown so
the user can see *why* the score is what it is, plus concrete suggestions.

Scoring model (see docs/scoring.md for the full explanation):
    overall = 0.45 * skill_match
            + 0.25 * keyword_coverage
            + 0.15 * sections
            + 0.15 * length_readability
Each component is scored 0-100.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List

from .skills import extract_skills, flatten_skills

__version__ = "1.0.0"

WEIGHTS = {
    "skill_match": 0.45,
    "keyword_coverage": 0.25,
    "sections": 0.15,
    "length_readability": 0.15,
}

SECTION_PATTERNS: Dict[str, List[str]] = {
    "experience": ["experience", "work history", "employment", "internship",
                   "professional background"],
    "projects": ["projects", "project", "portfolio", "personal projects"],
    "education": ["education", "academic", "university", "college",
                  "b.tech", "bachelor", "degree"],
    "skills": ["skills", "technical skills", "tech stack", "technologies",
               "competencies", "tools"],
    "summary": ["summary", "objective", "about me", "profile", "overview"],
    "achievements": ["achievements", "awards", "certifications",
                     "certificates", "honors", "accomplishments"],
}

# Sections an ATS-style parser most expects; these drive the sections score.
CORE_SECTIONS = ["experience", "projects", "education", "skills"]

STOPWORDS = set(
    "a an the and or of to in for with on at by from as is are was were be "
    "been being will would can could should may might must shall do does did "
    "have has had having i you he she it we they this that these those my "
    "your our their his her its who whom which what when where why how all "
    "any both each few more most other some such no nor not only own same "
    "so than too very just about into over after before between through "
    "during out up down off again further then once here there if but "
    "job role work working team years year experience required requirements "
    "responsibilities candidate ideal looking join help build building "
    "strong good great excellent ability able knowledge understanding "
    "including etc per day days use using used develop development software "
    "engineer engineering developer".split()
)

ACTION_VERBS = [
    "built", "developed", "designed", "implemented", "led", "created",
    "improved", "optimized", "optimised", "automated", "deployed",
    "launched", "reduced", "increased", "delivered", "architected",
    "integrated", "migrated", "shipped", "mentored", "owned",
]

_WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z+#.\-]*")
_SENTENCE_RE = re.compile(r"[.!?]+")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{7,}\d)")
_QUANTIFIED_RE = re.compile(r"\b\d+(\.\d+)?\s*(%|percent|x\b|users|requests|"
                            r"ms|seconds|minutes|hours|k\b|million|thousand)",
                            re.IGNORECASE)


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _words(text: str) -> List[str]:
    return [w.rstrip(".-") for w in _WORD_RE.findall(text.lower())
            if w.rstrip(".-")]


def _count_syllables(word: str) -> int:
    word = word.lower()
    vowels = "aeiouy"
    count, prev_vowel = 0, False
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def readability(text: str) -> Dict[str, float]:
    """Flesch Reading Ease plus basic length statistics."""
    words = _words(text)
    sentences = [s for s in _SENTENCE_RE.split(text) if s.strip()]
    if not words:
        return {"word_count": 0, "sentence_count": 0,
                "avg_sentence_length": 0.0, "flesch_reading_ease": 0.0}
    sentence_count = max(1, len(sentences))
    syllables = sum(_count_syllables(w) for w in words)
    flesch = (206.835
              - 1.015 * (len(words) / sentence_count)
              - 84.6 * (syllables / len(words)))
    return {
        "word_count": len(words),
        "sentence_count": sentence_count,
        "avg_sentence_length": round(len(words) / sentence_count, 1),
        "flesch_reading_ease": round(_clamp(flesch), 1),
    }


def detect_sections(text: str) -> Dict[str, bool]:
    """Detect which standard resume sections are present."""
    lowered = text.lower()
    return {
        section: any(re.search(r"(?<![a-z])" + re.escape(keyword) +
                               r"(?![a-z])", lowered)
                     for keyword in keywords)
        for section, keywords in SECTION_PATTERNS.items()
    }


def extract_keywords(text: str, limit: int = 25) -> List[str]:
    """Most frequent meaningful words in a job description."""
    counts = Counter(
        w for w in _words(text)
        if len(w) >= 3 and w not in STOPWORDS
    )
    return [word for word, _ in counts.most_common(limit)]


def keyword_density(text: str, keywords: List[str]) -> Dict[str, float]:
    """Occurrences of each keyword per 100 resume words."""
    words = _words(text)
    if not words:
        return {k: 0.0 for k in keywords}
    counts = Counter(words)
    return {k: round(counts.get(k, 0) / len(words) * 100, 2)
            for k in keywords}


def _length_score(word_count: int) -> float:
    """Ideal resume length is roughly 300-900 words (1-2 pages)."""
    if word_count == 0:
        return 0.0
    if 300 <= word_count <= 900:
        return 100.0
    if word_count < 300:
        return _clamp(word_count / 300 * 100)
    # Penalise very long resumes gently.
    return _clamp(100 - (word_count - 900) / 30)


def _readability_score(flesch: float) -> float:
    """Technical resumes read harder than prose; 20-75 Flesch is healthy."""
    if flesch == 0:
        return 0.0
    if 20 <= flesch <= 75:
        return 100.0
    if flesch < 20:
        return _clamp(flesch / 20 * 100)
    return _clamp(100 - (flesch - 75) * 2)


def _grade(score: float) -> str:
    if score >= 85:
        return "Excellent match"
    if score >= 70:
        return "Strong match"
    if score >= 55:
        return "Moderate match"
    if score >= 40:
        return "Weak match"
    return "Poor match"


def _suggestions(result: Dict) -> List[str]:
    tips: List[str] = []
    missing = result["missing_skills"]
    if missing:
        shown = ", ".join(missing[:6])
        tips.append(
            f"Add evidence for missing job skills if you have them: {shown}"
            + (" (and more below)." if len(missing) > 6 else ".")
            + " Only list skills you can genuinely demonstrate.")
    for section in CORE_SECTIONS:
        if not result["sections"][section]:
            tips.append(f"Add a clear '{section.title()}' section heading — "
                        "ATS parsers look for standard section names.")
    stats = result["stats"]
    if stats["word_count"] < 300:
        tips.append("Your resume looks short "
                    f"({stats['word_count']} words). Aim for 300-900 words "
                    "with concrete project/experience detail.")
    elif stats["word_count"] > 900:
        tips.append("Your resume is long "
                    f"({stats['word_count']} words). Trim to the most "
                    "relevant 1-2 pages for this role.")
    if result["quantified_achievements"] == 0:
        tips.append("Quantify impact with numbers (%, users, latency, "
                    "time saved) — e.g. 'reduced load time by 40%'.")
    if result["action_verb_count"] < 5:
        tips.append("Start bullet points with strong action verbs "
                    "(built, led, deployed, optimized) instead of "
                    "'responsible for'.")
    contact = result["contact"]
    if not contact["email"]:
        tips.append("Add a professional email address to the header.")
    if not contact["linkedin"]:
        tips.append("Add your LinkedIn profile URL to the header.")
    if not contact["github"]:
        tips.append("Add your GitHub profile URL — recruiters for "
                    "engineering roles check it.")
    missing_kw = result["keywords"]["missing"]
    if missing_kw:
        tips.append("Mirror the job description's language where truthful; "
                    "keywords not found: " + ", ".join(missing_kw[:8]) + ".")
    if not tips:
        tips.append("Strong alignment. Tailor the summary line to this "
                    "specific role and keep project links up to date.")
    return tips


def analyze(resume_text: str, job_description: str) -> Dict:
    """Analyze a resume against a job description.

    Returns a JSON-serialisable dict with the overall score (0-100), a
    component breakdown, matched/missing skills, keyword coverage,
    section detection, readability stats and improvement suggestions.
    Empty inputs are handled gracefully and score 0.
    """
    resume_text = resume_text or ""
    job_description = job_description or ""

    resume_grouped = extract_skills(resume_text)
    jd_grouped = extract_skills(job_description)
    resume_skills = flatten_skills(resume_grouped)
    jd_skills = flatten_skills(jd_grouped)

    matched = sorted(set(resume_skills) & set(jd_skills))
    missing = sorted(set(jd_skills) - set(resume_skills))
    extra = sorted(set(resume_skills) - set(jd_skills))

    if jd_skills:
        skill_score = len(matched) / len(jd_skills) * 100
    elif resume_skills:
        # No recognisable skills in the JD: credit breadth, capped.
        skill_score = min(70.0, len(resume_skills) * 7.0)
    else:
        skill_score = 0.0

    jd_keywords = extract_keywords(job_description)
    resume_word_set = set(_words(resume_text))
    matched_kw = [k for k in jd_keywords if k in resume_word_set]
    missing_kw = [k for k in jd_keywords if k not in resume_word_set]
    keyword_score = (len(matched_kw) / len(jd_keywords) * 100
                     if jd_keywords else 0.0)

    sections = detect_sections(resume_text)
    section_score = (sum(sections[s] for s in CORE_SECTIONS)
                     / len(CORE_SECTIONS) * 100)

    stats = readability(resume_text)
    length_readability = (
        0.6 * _length_score(stats["word_count"])
        + 0.4 * _readability_score(stats["flesch_reading_ease"])
    )

    breakdown = {
        "skill_match": round(_clamp(skill_score), 1),
        "keyword_coverage": round(_clamp(keyword_score), 1),
        "sections": round(_clamp(section_score), 1),
        "length_readability": round(_clamp(length_readability), 1),
    }
    overall = round(sum(breakdown[k] * WEIGHTS[k] for k in WEIGHTS), 1)
    if not resume_text.strip():
        overall = 0.0
        breakdown = {k: 0.0 for k in breakdown}

    lowered = resume_text.lower()
    result: Dict = {
        "overall_score": overall,
        "grade": _grade(overall),
        "breakdown": breakdown,
        "weights": WEIGHTS,
        "resume_skills": resume_skills,
        "resume_skills_by_category": resume_grouped,
        "job_skills": jd_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "skill_match_ratio": (round(len(matched) / len(jd_skills), 3)
                              if jd_skills else None),
        "keywords": {
            "job_keywords": jd_keywords,
            "matched": matched_kw,
            "missing": missing_kw,
            "density_per_100_words": keyword_density(resume_text, matched_kw),
        },
        "sections": sections,
        "stats": stats,
        "quantified_achievements": len(_QUANTIFIED_RE.findall(resume_text)),
        "action_verb_count": sum(
            len(re.findall(r"\b" + verb + r"\b", lowered))
            for verb in ACTION_VERBS),
        "contact": {
            "email": bool(_EMAIL_RE.search(resume_text)),
            "phone": bool(_PHONE_RE.search(resume_text)),
            "linkedin": "linkedin.com" in lowered,
            "github": "github.com" in lowered,
        },
    }
    result["suggestions"] = _suggestions(result)
    return result
