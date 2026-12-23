# Smoke tests for the fictional sample inputs in examples/.

from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'


def test_sample_resume_has_contact_and_skills():
    text = (EXAMPLES / 'sample_resume.txt').read_text(encoding='utf-8')
    assert '@example.com' in text
    assert 'Skills' in text


def test_sample_job_description_lists_requirements():
    text = (EXAMPLES / 'sample_job_description.txt').read_text(encoding='utf-8')
    assert 'Requirements' in text
    assert 'Python' in text
