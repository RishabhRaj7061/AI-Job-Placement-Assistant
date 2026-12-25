# Testing guide

Run `python -m pytest tests -q`. Tests cover authentication helpers, match scoring, Google Docs URL handling, parsed-card rendering, schemas, the SQLite layer and API helpers. Use `tmp_path` for database tests so no real data is touched.
