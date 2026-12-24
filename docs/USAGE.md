# Usage

## Parse a job description

1. Start the app with `streamlit run app.py`.
2. Paste a job description or upload it as a PDF.
3. Review the structured fields: title, company, location, skills, experience, and salary range when present.

Try it with `examples/sample_job.txt`.

## Parse a resume

Upload a resume PDF or paste its text to extract contact details, skills, education, and experience. Try `examples/sample_resume.txt`.

## Check your match

Provide both a job and a resume to see a match score, matched skills, missing skills, and suggested improvements. Focus first on missing required skills, then on preferred skills.

## Tips

- Plain, well-structured text parses more reliably than heavily formatted documents.
- Remove personal identifiers before sharing sample inputs in issues.
