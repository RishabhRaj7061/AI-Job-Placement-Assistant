# HTTP API

The FastAPI app in `main.py` exposes a health check plus match endpoints. Job payloads are coerced into the shared `JobSchema`, so the API and the Streamlit UI validate input the same way.
