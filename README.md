# AI Job Placement Assistant

An early-stage Python project that uses a Groq-hosted LLM to extract structured data from job descriptions and resumes, validated with Pydantic schemas, and scores how well a candidate's skills match a job.

## What it does

- **Job description parsing** (`job_parser.py`) — extracts job title, company, required skills, experience, location, and salary (when mentioned) from raw job-description text.
- **Resume parsing** (`job_parser.py`) — extracts text from a resume PDF and parses candidate name, skills, experience, and education.
- **Structured schemas** (`job_schema.py`) — defines the `JobSchema` Pydantic model used to validate the LLM's JSON output.
- **Job-match scoring** (`match_scorer.py`) — compares candidate skills with a job's required skills (case-insensitive) and returns a match percentage, matched skills, missing skills (skill gap), and a fit label (Strong / Good / Partial / Low fit).

> Note: `main.py` is currently a placeholder entry point; the parsing logic lives in `job_parser.py`.

## Tech stack

- Python 3.14+
- Groq API (`llama-3.3-70b-versatile`)
- Pydantic
- pdfplumber (PDF text extraction)
- python-dotenv

## How to run

1. Clone the repository:

   ```bash
   git clone https://github.com/RishabhRaj7061/AI-Job-Placement-Assistant.git
   cd AI-Job-Placement-Assistant
   ```

2. Install the dependencies listed in `pyproject.toml` (for example with `uv sync`, or `pip install groq pydantic pdfplumber python-dotenv`).

3. Create a `.env` file with your Groq API key:

   ```text
   GROQ_API_KEY=your_key_here
   ```

4. Use the parser functions from Python:

   ```python
   from job_parser import parse_job_description, parse_resume

   job = parse_job_description("...job description text...")
   resume = parse_resume("path/to/resume.pdf")
   print(job)
   print(resume)
   ```

5. Score a candidate against a job:

   ```python
   from match_scorer import score_candidate_for_job, score_skill_match

   result = score_skill_match(
       candidate_skills=["Python", "FastAPI", "Streamlit"],
       required_skills=["Python", "FastAPI", "SQL", "Docker"],
   )
   print(result.match_percentage, result.fit_label)
   print("Matched:", result.matched_skills)
   print("Missing:", result.missing_skills)
   ```

   Or run the built-in demo: `python match_scorer.py`

## Project structure

```text
AI-Job-Placement-Assistant/
├── job_parser.py   # LLM-based job description and resume parsing
├── job_schema.py   # Pydantic schema for structured job output
├── match_scorer.py # Job-match scoring and skill gap analysis
├── main.py         # Placeholder entry point
└── pyproject.toml  # Project metadata and dependencies
```
