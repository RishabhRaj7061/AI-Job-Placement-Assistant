from database import get_engine, init_db, list_matches, save_match
from job_schema import MatchResult


def test_save_then_list_match(tmp_path):
    engine = get_engine(f'sqlite:///{tmp_path}/test.db')
    init_db(engine)
    save_match(MatchResult(score=90, fit='Strong fit', matched_skills=['Python'], missing_skills=[]), engine)
    rows = list_matches(db_engine=engine)
    assert len(rows) == 1
    assert rows[0]['score'] == 90
