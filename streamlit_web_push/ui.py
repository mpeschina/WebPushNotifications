from __future__ import annotations

import hashlib
from datetime import datetime

import streamlit as st

from .component import push_subscribe
from .config import PushConfig, push_configured
from .persistence import PushSubscriptionStore


def _component_event_signature(value: dict) -> str | None:
    if value.get("ok") and isinstance(value.get("subscription"), dict):
        endpoint = value["subscription"].get("endpoint")
        return f"subscribe:{endpoint}" if endpoint else None
    if value.get("ok") and value.get("unsubscribe"):
        endpoint = value.get("endpoint")
        return f"unsubscribe:{endpoint}" if endpoint else None
    if value.get("ok") is False:
        return f"error:{value.get('error', '')}"
    return None


def _should_process_component_event(value: dict, state_key: str) -> bool:
    signature = _component_event_signature(value)
    if signature is None:
        return False

    ignored_key = f"{state_key}:ignored_event"
    if st.session_state.get(ignored_key) == signature:
        st.session_state.pop(ignored_key, None)
        st.session_state[f"{state_key}:last_event"] = signature
        return False

    last_key = f"{state_key}:last_event"
    if st.session_state.get(last_key) == signature:
        return False

    st.session_state[last_key] = signature
    return True


def render_push_settings(
    *,
    user_id: str,
    user_email: str,
    store: PushSubscriptionStore,
    config: PushConfig,
    now: datetime | None = None,
    service_worker_url: str = "/~/+/app/static/sw.js",
    show_subscriptions: bool = True,
    show_subscription_endpoints: bool = True,
    key: str | None = None,
) -> dict | None:
    if not push_configured(config):
        st.info("Push notifications are not configured for this deployment yet.")
        return None

    component_key = key or f"push-subscribe-{user_id}"
    component_state_key = f"streamlit_web_push:{component_key}"
    value = push_subscribe(
        vapid_public_key=config.vapid_public_key,
        service_worker_url=service_worker_url,
        key=component_key,
    )

    if value and _should_process_component_event(value, component_state_key):
        if value.get("ok") and value.get("subscription"):
            try:
                store.save_subscription(
                    user_id,
                    user_email,
                    value["subscription"],
                    user_agent=value.get("userAgent"),
                    now=now,
                )
                st.success("Push notifications are enabled for this device.")
            except ValueError as error:
                st.error(str(error))
        elif value.get("ok") and value.get("unsubscribe"):
            store.delete_subscription(value.get("endpoint", ""))
            st.success("Push notifications are disabled for this device.")
        elif not value.get("ok"):
            st.error(value.get("error", "Could not update push notification settings."))

    if show_subscriptions:
        render_subscriptions(
            store,
            user_id,
            component_state_key=component_state_key,
            show_endpoints=show_subscription_endpoints,
        )

    return value


def render_subscriptions(
    store: PushSubscriptionStore,
    user_id: str,
    *,
    component_state_key: str | None = None,
    show_endpoints: bool = True,
) -> None:
    subscriptions = store.subscriptions_for_user(user_id)

    st.subheader("Subscribed devices")
    if not subscriptions:
        st.caption("No subscribed devices yet.")
        return

    for index, subscription in enumerate(subscriptions, start=1):
        endpoint = str(subscription.get("endpoint", ""))
        key_hash = hashlib.sha256(endpoint.encode("utf-8")).hexdigest()[:12]
        user_agent = str(subscription.get("user_agent") or "Unknown device")
        updated_at = str(subscription.get("updated_at") or subscription.get("created_at") or "")

        with st.container(border=True):
            cols = st.columns([4, 1])
            cols[0].write(f"Device {index}")
            cols[0].caption(user_agent)
            if updated_at:
                cols[0].caption(f"Last updated: {updated_at}")
            if show_endpoints:
                cols[0].caption(endpoint)

            if cols[1].button("Remove", key=f"remove_push_subscription_{key_hash}", use_container_width=True):
                store.delete_subscription(endpoint)
                if component_state_key:
                    st.session_state[f"{component_state_key}:ignored_event"] = f"subscribe:{endpoint}"
                    st.session_state.pop(f"{component_state_key}:last_event", None)
                st.success("Notification subscription removed.")
                st.rerun()
