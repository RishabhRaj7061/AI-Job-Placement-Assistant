# Schema design

- Make genuinely optional fields optional in Pydantic, not empty strings.
- Use lists for skills and responsibilities, strings for single values.
- Validate email and URL shapes when those fields are present.
- Keep field names stable so stored records stay readable.
