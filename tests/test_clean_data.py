import ast
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / 'app.py'
SOURCE = APP.read_text()


def load_clean_data():
    tree = ast.parse(SOURCE)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'clean_data')
    namespace = {}
    exec(compile(ast.Module([node], []), str(APP), 'exec'), namespace)
    return namespace['clean_data']


def test_clean_data_clears_inputs_results_and_match():
    state = {
        'job_text': 'JD', 'job_url': 'https://example.com/job',
        'resume_text': 'Resume', 'resume_file': object(),
        'job': {'title': 'Dev'}, 'candidate': {'name': 'Jane'},
        'result': {'score': 80}, 'dark_mode': True, 'history': [{'score': 80}],
    }
    load_clean_data()(state)
    assert state == {
        'job_text': '', 'job_url': '', 'resume_text': '', 'resume_file': None,
        'job': None, 'candidate': None, 'result': None,
        'dark_mode': True, 'history': [{'score': 80}],
    }


def test_clean_data_button_and_upload_key_are_wired():
    assert '"Clean data"' in SOURCE
    assert 'on_click=clean_data' in SOURCE
    assert 'key="resume_file"' in SOURCE
