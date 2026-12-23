# Troubleshooting

## Empty extraction result

Check that the input text is not blank and that a PDF contains selectable text rather than only scanned images.

## API key errors

Confirm the Groq API key is set in the environment and has not expired. Restart the app after changing environment variables.

## Validation errors

Pydantic errors usually mean the model omitted a required field or returned the wrong type. Retry with clearer input, and keep the raw response when debugging so the failing field is visible.

## Slow responses

Long resumes and job descriptions take longer to process. Trim irrelevant sections before submitting.
