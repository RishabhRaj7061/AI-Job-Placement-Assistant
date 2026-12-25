import parsed_card


class FakeStreamlit:
    def __init__(self):
        self.calls = []

    def markdown(self, *args, **kwargs):
        self.calls.append(args)

    def write(self, *args, **kwargs):
        self.calls.append(args)


def test_render_match_shows_skills(monkeypatch):
    fake = FakeStreamlit()
    monkeypatch.setattr(parsed_card, 'st', fake)
    parsed_card.render_match({'score': 80, 'fit': 'Strong fit', 'matched_skills': ['Python'], 'missing_skills': ['SQL']})
    assert 'SQL' in str(fake.calls)
    assert 'Python' in str(fake.calls)
