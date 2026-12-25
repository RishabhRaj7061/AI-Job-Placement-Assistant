import parsed_card


class FakeStreamlit:
    def __init__(self):
        self.calls = []

    def markdown(self, *args, **kwargs):
        self.calls.append(args)

    def write(self, *args, **kwargs):
        self.calls.append(args)


def test_render_parsed_shows_role_and_skill(monkeypatch):
    fake = FakeStreamlit()
    monkeypatch.setattr(parsed_card, 'st', fake)
    parsed_card.render_parsed({'role': 'Dev', 'skills': ['Python']})
    assert 'Dev' in str(fake.calls)
    assert 'Python' in str(fake.calls)
