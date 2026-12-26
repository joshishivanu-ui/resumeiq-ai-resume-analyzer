"""ResumeIQ — AI Resume Analyzer.

A transparent NLP skill/keyword-matching engine that scores a resume
against a job description. Usable as a library, a CLI, or a REST API.
"""

from .analyzer import analyze
from .skills import extract_skills

__version__ = "1.0.0"
__all__ = ["analyze", "extract_skills", "__version__"]
