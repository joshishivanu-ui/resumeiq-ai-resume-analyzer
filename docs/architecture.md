# ResumeIQ Architecture

ResumeIQ is intentionally simple and transparent: a pure-Python analysis
core with two thin interfaces (CLI and REST API) on top. There are no
external API keys and no network calls in the engine.

```mermaid
flowchart LR
    R[Resume text] --> A[analyzer.analyze]
    J[Job description] --> A
    S[skills.py taxonomy] --> A
    A --> O[Score + breakdown + suggestions]
    CLI[resumeiq.cli] --> A
    API[FastAPI app] --> A
```

## Modules

| Module | Responsibility |
| --- | --- |
| `resumeiq/skills.py` | Curated skill taxonomy (categories, canonical names, aliases) and regex-based skill extraction with word-boundary matching. |
| `resumeiq/analyzer.py` | Scoring engine: skill match, keyword coverage, section detection, length/readability, contact/achievement checks, suggestion generation. |
| `resumeiq/cli.py` | `argparse` CLI with a human-readable report and `--json` output. |
| `resumeiq/api.py` | FastAPI app exposing `GET /health`, `GET /skills`, `POST /analyze` with Pydantic validation. |

## Design decisions

- **Transparent over magical.** Every point in the score can be traced to a
  rule in `analyzer.py` and a weight documented in `docs/scoring.md`.
- **Dependency-free core.** Only the API layer needs FastAPI; the engine and
  CLI run on the standard library alone.
- **Alias-aware matching.** `JS`, `ML`, `sklearn`, `postgres` etc. resolve to
  canonical skill names so differently-worded resumes still match.
- **Honest limits.** This is keyword/skill matching, not semantic
  understanding. It cannot judge the quality of experience — see the
  roadmap in the README for planned semantic matching.
