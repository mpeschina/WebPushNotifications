from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import streamlit as st


@dataclass(frozen=True)
class PushConfig:
    vapid_public_key: str = ""
    vapid_private_key: str = ""
    vapid_subject: str = ""


def push_config_from_secrets(secrets: Mapping[str, Any] | None = None) -> PushConfig:
    secrets = st.secrets if secrets is None else secrets
    push = secrets.get("push", {})
    return PushConfig(
        vapid_public_key=str(push.get("vapid_public_key", "")),
        vapid_private_key=str(push.get("vapid_private_key", "")),
        vapid_subject=str(push.get("vapid_subject", "")),
    )


def push_configured(config: PushConfig | Mapping[str, str]) -> bool:
    if isinstance(config, PushConfig):
        return bool(config.vapid_public_key and config.vapid_private_key and config.vapid_subject)
    return bool(
        config.get("vapid_public_key")
        and config.get("vapid_private_key")
        and config.get("vapid_subject")
    )
