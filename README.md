<div align="center">

# ResumeIQ — AI Resume Analyzer

**Score your resume against any job description — and see exactly why.**

A transparent NLP skill/keyword-matching engine with a CLI and a FastAPI
REST API. No API keys, no black box: every point in the score is traceable
to a documented rule.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](tests/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)](Dockerfile)
[![CI](https://img.shields.io/github/actions/workflow/status/joshishivanu-ui/resumeiq-ai-resume-analyzer/ci.yml?style=flat-square&label=CI)](.github/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

</div>

---

## Why ResumeIQ?

Most resumes are filtered by ATS (Applicant Tracking System) software before
a human ever reads them. ResumeIQ simulates that first filter: it compares
your resume with a job description and tells you your match score, which
skills are missing, which keywords to mirror, and what to fix — with the
full reasoning exposed, not hidden behind a paywall.

> **Honest note:** ResumeIQ is an NLP keyword/skill-matching engine, not a
> large language model. It measures how well your resume *mentions* what a
> job asks for, in a structure parsers handle well. It cannot judge the
> depth of your experience — and it will never suggest adding skills you
> don't actually have.

## Features

- **ATS-style match score (0–100)** with a weighted breakdown:
  skill match (45%), keyword coverage (25%), resume sections (15%),
  length & readability (15%) — formula documented in
  [docs/scoring.md](docs/scoring.md).
- **Skill extraction** from a curated taxonomy of 100+ skills across
  languages, frameworks, databases, cloud/DevOps, AI/ML and tools, with
  alias resolution (`JS → JavaScript`, `ML → Machine Learning`,
  `sklearn → scikit-learn`, `postgres → PostgreSQL`).
- **Matched / missing / extra skills** listed explicitly for every analysis.
- **Keyword coverage & density** against the job description's most
  frequent meaningful terms.
- **Section detection** (Experience, Projects, Education, Skills, Summary,
  Achievements), contact-info checks, quantified-achievement and
  action-verb analysis.
- **Actionable suggestions** generated from the actual gaps found.
- **Three interfaces:** Python library, CLI with a readable terminal
  report (or `--json`), and a FastAPI REST API with interactive docs.
- **Dependency-free core:** the engine and CLI run on the Python standard
  library alone; only the API needs FastAPI.
- **Tested & CI-ready:** pytest suite covering extraction, aliases,
  scoring bounds, edge cases and the API; GitHub Actions runs it on
  Python 3.11 and 3.12.

## Architecture

```mermaid
flowchart LR
    R[Resume text] --> A[analyzer.analyze]
    J[Job description] --> A
    S[skills.py<br/>100+ skill taxonomy] --> A
    A --> O[Score + breakdown<br/>matched/missing skills<br/>suggestions]
    CLI[CLI<br/>resumeiq.cli] --> A
    API[REST API<br/>FastAPI] --> A
```

More detail in [docs/architecture.md](docs/architecture.md).

## Quickstart

### 1. CLI (no dependencies)

```bash
git clone https://github.com/joshishivanu-ui/resumeiq-ai-resume-analyzer.git
cd resumeiq-ai-resume-analyzer

python -m resumeiq.cli \
  --resume examples/sample_resume.txt \
  --jd examples/sample_job_description.txt
```

Add `--json` for machine-readable output, or `--output result.json` to
save the full JSON report.

### 2. REST API

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn resumeiq.api:app --reload --port 8000
```

Open <http://127.0.0.1:8000/docs> for interactive API documentation.

### 3. Docker

```bash
docker build -t resumeiq .
docker run -p 8000:8000 resumeiq
```

### 4. As a library

```python
from resumeiq import analyze

result = analyze(resume_text, job_description)
print(result["overall_score"], result["missing_skills"])
```

## Example

Running the CLI on the bundled examples produces (real output):

```text
==============================================================
  ResumeIQ — Resume vs Job Description Analysis
==============================================================
  Overall score : 76.8 / 100   (Strong match)

  Score breakdown
    Skill match            ███████████████░░░░░░░░░  64.3  (weight 45%)
    Keyword coverage       █████████████████░░░░░░░  72.0  (weight 25%)
    Resume sections        ████████████████████████ 100.0  (weight 15%)
    Length & readability   ████████████████████████  98.8  (weight 15%)

  Matched skills (18): Algorithms, Backend Development, CI/CD,
    Data Structures, Docker, Flask, Git, GitHub, JavaScript, Linux,
    Machine Learning, PostgreSQL, Python, REST APIs, React, SQL,
    TypeScript, Unit Testing
  Missing skills (10): AWS, Embeddings, FastAPI, Kubernetes, LangChain,
    Large Language Models, OOP, Prompt Engineering, RAG, Redis
  ...
  Suggestions
    1. Add evidence for missing job skills if you have them: AWS,
       Embeddings, FastAPI, Kubernetes, LangChain, Large Language
       Models (and more below). Only list skills you can genuinely
       demonstrate.
```

The full JSON for this run is in
[examples/example_output.json](examples/example_output.json).

### API example

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
        "resume_text": "Skills: Python, FastAPI, Docker. Experience: built REST APIs...",
        "job_description": "Python developer with FastAPI, Docker and AWS."
      }'
```

```json
{
  "overall_score": 66.2,
  "grade": "Moderate match",
  "breakdown": {
    "skill_match": 75.0,
    "keyword_coverage": 75.0,
    "sections": 50.0,
    "length_readability": 41.6
  },
  "matched_skills": ["Docker", "FastAPI", "Python"],
  "missing_skills": ["AWS"],
  "suggestions": ["Add evidence for missing job skills if you have them: AWS. ..."]
}
```

(Trimmed for readability — the real response also includes keyword
coverage, section detection, readability stats and contact checks.)

| Endpoint | Description |
| --- | --- |
| `GET /health` | Service status and version |
| `GET /skills` | Full skill taxonomy the engine recognises |
| `POST /analyze` | Analyze `resume_text` against `job_description` |

## Project structure

```text
resumeiq-ai-resume-analyzer/
├── resumeiq/
│   ├── __init__.py      # Public API: analyze, extract_skills
│   ├── skills.py        # 100+ skill taxonomy + alias-aware extraction
│   ├── analyzer.py      # Scoring engine, sections, readability, tips
│   ├── cli.py           # Command-line interface
│   └── api.py           # FastAPI REST API
├── tests/               # pytest suite (analyzer, skills, API)
├── examples/            # Sample resume, job description, real output
├── docs/
│   ├── architecture.md  # Design decisions
│   └── scoring.md       # Exact scoring formula
├── .github/workflows/   # CI: pytest on Python 3.11 / 3.12
├── Dockerfile
├── pyproject.toml
└── requirements.txt
```

## Running tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Roadmap

- [ ] PDF/DOCX resume parsing (currently plain text)
- [ ] Semantic skill matching with embeddings (e.g. "built APIs" ≈ REST)
- [ ] Role-based skill weighting (must-have vs nice-to-have)
- [ ] Web UI for drag-and-drop analysis
- [ ] Multi-resume ranking for a single job description

## Contributing

Issues and pull requests are welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md). Adding a skill to the taxonomy is a
great first contribution.

## Author

**Utkarsh Joshi** — B.Tech CSE @ MITS Gwalior

- LinkedIn: [linkedin.com/in/utkarsh-joshi-1885143a2](https://www.linkedin.com/in/utkarsh-joshi-1885143a2)
- GitHub: [github.com/joshishivanu-ui](https://github.com/joshishivanu-ui)

## License

Released under the [MIT License](LICENSE).
