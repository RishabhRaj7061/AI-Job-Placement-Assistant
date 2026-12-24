# Glossary

- **Job posting schema**: the Pydantic model (`job_schema.py`) defining structured job fields and their defaults.
- **Required skills**: skills a job description marks as essential; missing these lowers the match score most.
- **Preferred skills**: nice-to-have skills that improve a match but are not essential.
- **Match score**: how well a candidate's extracted skills cover a job's required and preferred skills.
- **Skill gap**: required or preferred skills present in the job but not in the resume.
- **Soft skills**: non-technical skills such as communication and teamwork detected in text.
- **Parsed card**: the formatted summary of extracted job/resume data shown in the UI.
