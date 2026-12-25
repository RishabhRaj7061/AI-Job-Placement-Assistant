# API usage

- Load the Groq API key from an environment variable.
- Bound input length to control cost and latency.
- Handle rate-limit responses with backoff and a clear message.
- Record model name with results so changes are traceable.
