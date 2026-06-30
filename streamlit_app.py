from __future__ import annotations

import streamlit as st

from streamlit_web_push import (
    JsonSubscriptionPersistence,
    PushSubscriptionStore,
    configure_push_page,
    push_config_from_secrets,
    push_configured,
    render_push_settings,
    send_push_to_user,
)


DEMO_USER_ID = "demo-user"
DEMO_USER_EMAIL = "demo@example.com"


configure_push_page(app_title="Streamlit Web Push Demo")

st.title("Streamlit Web Push")
st.caption("Reusable web push notifications for Streamlit apps.")

config = push_config_from_secrets(st.secrets)
store = PushSubscriptionStore(JsonSubscriptionPersistence("data/push_subscriptions.json"))

if not push_configured(config):
    st.warning(
        "Add VAPID settings under [push] in Streamlit secrets before enabling notifications."
    )
    st.code(
        """
[push]
vapid_public_key = "..."
vapid_private_key = "..."
vapid_subject = "mailto:you@example.com"
        """.strip(),
        language="toml",
    )

st.subheader("Device subscription")
st.warning(
        "iPhone/iPad setup:\n\n"
        "1. Open this site in Safari.\n"
        "2. Tap Share, then scroll down and Add to Home Screen. Name it \"Push\".\n"
        "3. Open Push from the Home Screen icon.\n"
        "4. Enable notifications here."
    )
render_push_settings(
    user_id=DEMO_USER_ID,
    user_email=DEMO_USER_EMAIL,
    store=store,
    config=config,
    show_subscription_endpoints=False,
)

st.subheader("Send a test")
message = st.text_input("Message", value="Push notifications are working.")
if st.button("Send test notification", type="primary"):
    if not push_configured(config):
        st.error("Push notifications are not configured yet.")
    else:
        result = send_push_to_user(
            store,
            DEMO_USER_ID,
            title="Streamlit Web Push test",
            body=message,
            url="/",
            vapid_private_key=config.vapid_private_key,
            vapid_subject=config.vapid_subject,
        )
        if result["sent"]:
            st.success(f"Sent {result['sent']} test notification(s).")
        elif result["removed"]:
            st.info("Removed expired subscriptions. Enable notifications again on this device.")
        else:
            st.info("No active subscriptions found for the demo user yet.")
        if result["errors"]:
            st.error("; ".join(result["errors"]))
