from parsed_card import _label


def test_label_title_cases_field_names():
    assert _label('job_title') == 'Job Title'
