from soft_skills import split_skills


def test_split_separates_soft_and_technical():
    technical, soft = split_skills(['Python', 'teamwork', 'SQL'])
    assert technical == ['Python', 'SQL']
    assert soft == ['teamwork']
