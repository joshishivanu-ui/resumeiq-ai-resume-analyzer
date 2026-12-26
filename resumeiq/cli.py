"""Command-line interface for ResumeIQ.

Usage:
    python -m resumeiq.cli --resume examples/sample_resume.txt \
        --jd examples/sample_job_description.txt
    python -m resumeiq.cli --resume resume.txt --jd jd.txt --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyzer import analyze


def _read(path: str) -> str:
    file = Path(path)
    if not file.is_file():
        raise SystemExit(f"error: file not found: {path}")
    return file.read_text(encoding="utf-8", errors="replace")


def _bar(score: float, width: int = 24) -> str:
    filled = int(round(score / 100 * width))
    return "█" * filled + "░" * (width - filled)


def format_report(result: dict) -> str:
    lines = []
    lines.append("=" * 62)
    lines.append("  ResumeIQ — Resume vs Job Description Analysis")
    lines.append("=" * 62)
    lines.append(f"  Overall score : {result['overall_score']:.1f} / 100"
                 f"   ({result['grade']})")
    lines.append("")
    lines.append("  Score breakdown")
    labels = {
        "skill_match": "Skill match",
        "keyword_coverage": "Keyword coverage",
        "sections": "Resume sections",
        "length_readability": "Length & readability",
    }
    for key, label in labels.items():
        score = result["breakdown"][key]
        weight = int(result["weights"][key] * 100)
        lines.append(f"    {label:<22} {_bar(score)} {score:5.1f}"
                     f"  (weight {weight}%)")
    lines.append("")
    lines.append(f"  Matched skills ({len(result['matched_skills'])}): "
                 + (", ".join(result["matched_skills"]) or "none"))
    lines.append(f"  Missing skills ({len(result['missing_skills'])}): "
                 + (", ".join(result["missing_skills"]) or "none"))
    if result["extra_skills"]:
        lines.append(f"  Extra skills not in JD: "
                     + ", ".join(result["extra_skills"]))
    lines.append("")
    sections = result["sections"]
    lines.append("  Sections: " + "  ".join(
        f"{name} {'✓' if present else '✗'}"
        for name, present in sections.items()))
    stats = result["stats"]
    lines.append(f"  Words: {stats['word_count']}   "
                 f"Avg sentence: {stats['avg_sentence_length']} words   "
                 f"Flesch readability: {stats['flesch_reading_ease']}")
    lines.append("")
    lines.append("  Suggestions")
    for i, tip in enumerate(result["suggestions"], 1):
        lines.append(f"    {i}. {tip}")
    lines.append("=" * 62)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="resumeiq",
        description="Analyze a resume against a job description.")
    parser.add_argument("--resume", required=True,
                        help="Path to resume plain-text file")
    parser.add_argument("--jd", required=True,
                        help="Path to job description plain-text file")
    parser.add_argument("--json", action="store_true",
                        help="Output the full result as JSON")
    parser.add_argument("--output", help="Also write JSON result to this path")
    args = parser.parse_args(argv)

    result = analyze(_read(args.resume), _read(args.jd))

    if args.output:
        Path(args.output).write_text(
            json.dumps(result, indent=2, ensure_ascii=False),
            encoding="utf-8")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
