from database import get_engine, init_db, list_matches


def test_fresh_database_has_no_matches(tmp_path):
    engine = get_engine(f'sqlite:///{tmp_path}/empty.db')
    init_db(engine)
    assert list_matches(db_engine=engine) == []
