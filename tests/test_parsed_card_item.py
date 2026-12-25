from parsed_card import _item


def test_item_renders_skill():
    assert _item('Python') == '<div class="pd-item">Python</div>'
