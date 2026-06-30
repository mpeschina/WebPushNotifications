from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st
import streamlit.components.v1 as components


_BUILD_DIR = Path(__file__).parent / "frontend" / "build"
_component_func = None

if _BUILD_DIR.exists():
    _component_func = components.declare_component(
        "streamlit_web_push_subscribe",
        path=str(_BUILD_DIR),
    )


def push_subscribe(
    *,
    vapid_public_key: str,
    service_worker_url: str = "/~/+/app/static/sw.js",
    local_service_worker_url: str = "/app/static/sw.js",
    enable_label: str = "Enable notifications",
    disable_label: str = "Disable notifications",
    enabled_message: str = "Push notifications enabled.",
    disabled_message: str = "Push notifications disabled.",
    key: str | None = None,
) -> dict[str, Any] | None:
    if _component_func is None:
        st.error(
            "Push notification component build is missing. "
            "Commit streamlit_web_push/frontend/build or rebuild the component before deployment."
        )
        return None

    return _component_func(
        vapid_public_key=vapid_public_key,
        service_worker_url=service_worker_url,
        local_service_worker_url=local_service_worker_url,
        enable_label=enable_label,
        disable_label=disable_label,
        enabled_message=enabled_message,
        disabled_message=disabled_message,
        key=key,
        default=None,
    )
