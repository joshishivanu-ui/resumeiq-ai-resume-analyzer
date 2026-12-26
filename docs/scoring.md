# How ResumeIQ Scoring Works

ResumeIQ produces an ATS-style score from 0 to 100. It is a transparent
NLP keyword / skill-matching engine — the formula below is the entire
model, with no hidden components.

## Formula

```
overall = 0.45 * skill_match
        + 0.25 * keyword_coverage
        + 0.15 * sections
        + 0.15 * length_readability
```

Each component is scored 0-100.

## Components

### Skill match (45%)
Skills are extracted from both texts using the taxonomy in
`resumeiq/skills.py` (100+ canonical skills with aliases such as
`JS -> JavaScript`, `ML -> Machine Learning`).

```
skill_match = matched_skills / job_skills * 100
```

If the job description contains no recognisable skills, the component
credits resume skill breadth instead (capped at 70).

### Keyword coverage (25%)
The 25 most frequent meaningful words in the job description (stopwords
removed) are checked against the resume vocabulary:

```
keyword_coverage = matched_keywords / job_keywords * 100
```

### Sections (15%)
Fraction of the four core ATS sections present in the resume:
Experience, Projects, Education, Skills. Summary and Achievements are
detected and reported but do not affect the score.

### Length & readability (15%)
- Length (60% of this component): full marks for 300-900 words
  (roughly 1-2 pages), scaled down outside that range.
- Readability (40%): Flesch Reading Ease between 20 and 75 scores full
  marks, since technical resumes naturally read harder than prose.

## Grades

| Score | Grade |
| --- | --- |
| 85-100 | Excellent match |
| 70-84 | Strong match |
| 55-69 | Moderate match |
| 40-54 | Weak match |
| 0-39 | Poor match |

## What the score does not mean

A high score means the resume *mentions* what the job asks for, in a
structure parsers handle well. It does not verify that the experience is
real or deep — that judgement still belongs to humans. Never add skills
you do not actually have just to raise the score.
