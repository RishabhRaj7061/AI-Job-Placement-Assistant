# Validation notes

- Validate model output with Pydantic before using it.
- Retry once with the validation error in the prompt if parsing fails.
- Log invalid responses for prompt debugging, without personal data.
- Never display unvalidated raw model JSON to users.
