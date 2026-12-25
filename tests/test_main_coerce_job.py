from main import JobInput


def test_job_input_defaults():
    payload = JobInput()
    assert payload.text is None
    assert payload.url is None


def test_job_input_accepts_text():
    assert JobInput(text='Backend role').text == 'Backend role'
