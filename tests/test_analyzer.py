"""Tests for the core analyzer."""

from resumeiq.analyzer import analyze, detect_sections, readability

RESUME = """
Jane Doe, jane@example.com, linkedin.com/in/janedoe, github.com/janedoe
Summary: Python developer building REST APIs with FastAPI and Docker.
Skills: Python, FastAPI, PostgreSQL, Docker, Git, React, JavaScript
Experience: Built APIs serving 10000 users, reduced latency by 35%.
Developed dashboards, deployed services, automated testing with pytest.
Projects: Built a chatbot with LangChain and embeddings.
Education: B.Tech in Computer Science, Example University.
""" + "Delivered reliable software with the team. " * 30

JD = """
We need a Python developer with FastAPI, Docker, PostgreSQL and AWS.
Experience with React, Kubernetes and machine learning is a plus.
You will build REST APIs and work with Git daily.
"""


def test_overall_score_within_bounds():
    result = analyze(RESUME, JD)
    assert 0 <= result["overall_score"] <= 100
    for value in result["breakdown"].values():
        assert 0 <= value <= 100


def test_matched_and_missing_skills():
    result = analyze(RESUME, JD)
    assert "Python" in result["matched_skills"]
    assert "FastAPI" in result["matched_skills"]
    assert "AWS" in result["missing_skills"]
    assert "Kubernetes" in result["missing_skills"]
    # Matched and missing must partition the job skills.
    assert sorted(result["matched_skills"] + result["missing_skills"]) \
        == result["job_skills"]


def test_perfect_skill_match_scores_high_on_skill_component():
    jd = "Python FastAPI Docker"
    result = analyze(RESUME, jd)
    assert result["breakdown"]["skill_match"] == 100.0
    assert result["missing_skills"] == []


def test_empty_resume_scores_zero():
    result = analyze("", JD)
    assert result["overall_score"] == 0.0
    assert result["matched_skills"] == []
    assert result["suggestions"]  # still gives guidance


def test_empty_job_description_does_not_crash():
    result = analyze(RESUME, "")
    assert 0 <= result["overall_score"] <= 100
    assert result["job_skills"] == []


def test_both_empty():
    result = analyze("", "")
    assert result["overall_score"] == 0.0


def test_sections_detected():
    sections = detect_sections(RESUME)
    assert sections["experience"]
    assert sections["projects"]
    assert sections["education"]
    assert sections["skills"]


def test_missing_section_produces_suggestion():
    result = analyze("Python developer. Skills: Python.", JD)
    assert any("section" in tip.lower() for tip in result["suggestions"])


def test_missing_skills_produce_suggestion():
    result = analyze(RESUME, JD)
    assert any("AWS" in tip for tip in result["suggestions"])


def test_contact_detection():
    result = analyze(RESUME, JD)
    assert result["contact"]["email"]
    assert result["contact"]["linkedin"]
    assert result["contact"]["github"]


def test_quantified_achievements_counted():
    result = analyze(RESUME, JD)
    assert result["quantified_achievements"] >= 2


def test_readability_stats():
    stats = readability("The cat sat. The dog ran fast.")
    assert stats["word_count"] == 7
    assert stats["sentence_count"] == 2
    assert stats["flesch_reading_ease"] > 0


def test_keyword_coverage_lists():
    result = analyze(RESUME, JD)
    keywords = result["keywords"]
    assert set(keywords["matched"]).isdisjoint(keywords["missing"])
    assert sorted(keywords["matched"] + keywords["missing"]) == \
        sorted(keywords["job_keywords"])
