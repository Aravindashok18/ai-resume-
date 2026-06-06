# AI Resume Screening System

An explainable NLP application that ranks resumes against a job description.
It combines TF-IDF cosine similarity, skill extraction, and experience
alignment without sending candidate data to an external service.

## Features

- Upload multiple TXT, Markdown, PDF, or DOCX resumes
- Rank candidates against a pasted job description
- Extract and compare a curated set of technical skills
- Show text relevance, skill coverage, and experience alignment separately
- Explain matched skills, missing skills, and keyword gaps
- Export the candidate ranking to CSV
- Use the same matcher through a Streamlit UI, Python API, or CLI

## Scoring

| Component | Weight | Method |
| --- | ---: | --- |
| Text relevance | 55% | TF-IDF cosine similarity over unigrams and bigrams |
| Skill coverage | 35% | Job skills found in the resume |
| Experience alignment | 10% | Detected years compared with the job requirement |

The score is intended to help a human reviewer organize applications. It
should not be used to automatically reject candidates or evaluate protected
characteristics. Resume formatting and wording can affect the score.

## Quick start

Python 3.9 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

For a minimal install that only runs the matching engine and TXT/Markdown CLI:

```bash
pip install -e .
resume-screen examples/job_description.txt examples/resume_alex.txt examples/resume_sam.txt
```

Example output:

```text
Rank  Candidate    Score  Recommendation  Skills matched
----  -----------  -----  --------------  --------------
1     Resume Alex  ...    Good match      7
2     Resume Sam   ...    Low match       0
```

JSON and CSV output are also available:

```bash
resume-screen examples/job_description.txt examples/resume_*.txt --format json
```

## Python API

```python
from resume_screening import ResumeMatcher

matcher = ResumeMatcher()
results = matcher.rank(
    job_description="Python NLP engineer with 3 years of experience",
    resumes=[
        ("Jordan", "Python developer with 4 years of NLP experience"),
        ("Casey", "Frontend developer specializing in React"),
    ],
)

for result in results:
    print(result.candidate, result.score, result.matched_skills)
```

## Tests

The core package has no third-party runtime dependencies.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Project structure

```text
app.py                         Streamlit interface
src/resume_screening/
  matcher.py                   Ranking and score aggregation
  skills.py                    Skill taxonomy and extraction
  text.py                      Tokenization and TF-IDF similarity
  parsers.py                   TXT, Markdown, PDF, and DOCX extraction
  cli.py                       Command-line interface
tests/                         Unit tests
examples/                      Example job and resumes
```
