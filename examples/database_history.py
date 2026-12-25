from database import get_engine, init_db, list_matches, save_match
from job_schema import MatchResult

engine = get_engine('sqlite:///:memory:')
init_db(engine)
save_match(MatchResult(score=90, fit='Strong fit', matched_skills=['Python'], missing_skills=[]), engine)
for row in list_matches(db_engine=engine):
    print(row['score'], row['fit'])
