"""Tests for the skill taxonomy and extraction."""

from resumeiq.skills import extract_skills, flatten_skills, total_known_skills


def test_extracts_basic_skills_grouped_by_category():
    grouped = extract_skills("I write Python and SQL, and deploy with Docker.")
    assert "Python" in grouped["Languages"]
    assert "SQL" in grouped["Languages"]
    assert "Docker" in grouped["Cloud & DevOps"]


def test_aliases_resolve_to_canonical_names():
    grouped = extract_skills(
        "Strong JS and ML background; used sklearn and postgres in prod.")
    flat = flatten_skills(grouped)
    assert "JavaScript" in flat
    assert "Machine Learning" in flat
    assert "scikit-learn" in flat
    assert "PostgreSQL" in flat


def test_symbol_skills_are_detected():
    flat = flatten_skills(extract_skills("C++, C# and Node.js developer"))
    assert "C++" in flat
    assert "C#" in flat
    assert "Node.js" in flat


def test_no_false_positive_inside_other_words():
    # "going" must not trigger Go, "rustic" must not trigger Rust.
    flat = flatten_skills(extract_skills("I am going to a rustic village."))
    assert "Go" not in flat
    assert "Rust" not in flat


def test_empty_and_invalid_input():
    assert extract_skills("") == {}
    assert extract_skills(None) == {}


def test_taxonomy_is_substantial():
    assert total_known_skills() >= 100
