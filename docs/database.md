# Match history database

Saved matches live in SQLite through SQLModel. `init_db` creates the tables, `save_match` stores a scored result and `list_matches` returns history newest first. Tests use a temporary database file.
