# Contributing to ResumeIQ

Thanks for your interest in improving ResumeIQ!

## Getting started

```bash
git clone https://github.com/joshishivanu-ui/resumeiq-ai-resume-analyzer.git
cd resumeiq-ai-resume-analyzer
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
```

## Ways to contribute

- **Add skills** to the taxonomy in `resumeiq/skills.py` (canonical name +
  aliases), with a test in `tests/test_skills.py`.
- **Improve suggestions** in `resumeiq/analyzer.py` — keep them honest and
  actionable; never suggest adding skills the user does not have.
- **Report bugs** with a minimal resume/JD pair that reproduces the issue
  (please remove personal data first).

## Guidelines

- Keep the core engine dependency-free (pure Python standard library).
- Every behavior change needs a test.
- Run `pytest` before opening a pull request; CI runs Python 3.11 and 3.12.
