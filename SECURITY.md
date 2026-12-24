# Security Policy

## Secrets and personal data

- Never commit API keys. Keep `GROQ_API_KEY` in a local `.env` file; `.env` is git-ignored.
- Never commit real resumes, job applications, or database files containing personal data.
- Use the anonymised samples in `examples/` when reporting parsing problems.

## Reporting a vulnerability

Please do not open a public issue for security problems. Contact the repository owner privately through GitHub with:

1. A description of the issue and where it occurs.
2. Steps to reproduce, using sample data only.
3. The impact you believe it has.

## Supported versions

Only the latest commit on `main` is supported.
