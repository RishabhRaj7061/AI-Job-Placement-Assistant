from auth import smtp_config


def test_smtp_config_without_secrets():
    config = smtp_config(lambda key: None)
    assert isinstance(config, dict)
