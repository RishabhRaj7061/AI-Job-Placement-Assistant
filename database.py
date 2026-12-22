"""SQLite storage with SQLModel (SQLAlchemy under the hood).

One table is enough for this project: every match we calculate is
saved, so the UI can show a history of past results.
"""

import json
import os
from datetime import datetime, timezone

from sqlmodel import Field, Session, SQLModel, create_engine, select

from job_schema import MatchResult

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app.db")


class SavedMatch(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    candidate_name: str
    role: str
    score: float
    fit: str
    matched_skills: str = "[]"  # stored as JSON text, simple for SQLite
    missing_skills: str = "[]"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


def get_engine(url: str | None = None):
    url = url or DATABASE_URL
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=connect_args)


engine = get_engine()


def init_db(db_engine=None) -> None:
    SQLModel.metadata.create_all(db_engine or engine)


def save_match(result: MatchResult, db_engine=None) -> SavedMatch:
    row = SavedMatch(
        candidate_name=result.candidate_name,
        role=result.role,
        score=result.score,
        fit=result.fit,
        matched_skills=json.dumps(result.matched_skills),
        missing_skills=json.dumps(result.missing_skills),
    )
    with Session(db_engine or engine) as session:
        session.add(row)
        session.commit()
        session.refresh(row)
    return row


def list_matches(limit: int = 50, db_engine=None) -> list[dict]:
    with Session(db_engine or engine) as session:
        rows = session.exec(select(SavedMatch).order_by(SavedMatch.id.desc()).limit(limit)).all()
    return [
        {
            "id": row.id,
            "candidate_name": row.candidate_name,
            "role": row.role,
            "score": row.score,
            "fit": row.fit,
            "matched_skills": json.loads(row.matched_skills),
            "missing_skills": json.loads(row.missing_skills),
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]
