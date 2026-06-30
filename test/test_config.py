from streamlit_web_push import PushConfig, push_config_from_secrets, push_configured


def test_push_config_from_secrets_reads_push_section() -> None:
    config = push_config_from_secrets(
        {
            "push": {
                "vapid_public_key": "public",
                "vapid_private_key": "private",
                "vapid_subject": "mailto:test@example.com",
            }
        }
    )

    assert config == PushConfig(
        vapid_public_key="public",
        vapid_private_key="private",
        vapid_subject="mailto:test@example.com",
    )


def test_push_configured_requires_all_vapid_values() -> None:
    assert push_configured(PushConfig("public", "private", "mailto:test@example.com")) is True
    assert push_configured(PushConfig("public", "", "mailto:test@example.com")) is False
    assert push_configured(
        {
            "vapid_public_key": "public",
            "vapid_private_key": "private",
            "vapid_subject": "mailto:test@example.com",
        }
    ) is True
