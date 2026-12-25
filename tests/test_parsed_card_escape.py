from parsed_card import _esc


def test_escape_neutralises_html():
    assert _esc('<b>&') == '&lt;b&gt;&amp;'
