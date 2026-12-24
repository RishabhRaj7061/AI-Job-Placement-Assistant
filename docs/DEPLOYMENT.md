# Deployment

## Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a new app pointing at `app.py`.
3. In the app's Secrets settings, add:

```toml
GROQ_API_KEY = "your_key_here"
```

4. Deploy. Never put the key in code or in a committed `.env` file.

## Any other host

- Install dependencies: `pip install -r requirements.txt`
- Set `GROQ_API_KEY` as an environment variable.
- Start with `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.

## Notes

The SQLite database is local to the instance and may reset on redeploy on ephemeral hosts. Use an external database if you need durable records.
