from parsed_card import _field


def test_field_renders_label_and_value():
    html = _field('Role', 'Dev')
    assert 'Role' in html and 'Dev' in html and 'pd-field' in html
