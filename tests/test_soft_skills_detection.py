from soft_skills import is_soft_skill


def test_detects_known_soft_skills():
    assert is_soft_skill('Teamwork')
    assert is_soft_skill('communication')


def test_technical_skill_is_not_soft():
    assert not is_soft_skill('Python')
