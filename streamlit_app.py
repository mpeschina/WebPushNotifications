from __future__ import annotations

from datetime import UTC, datetime, timedelta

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
DEMO_SUBSCRIPTION_TTL = timedelta(minutes=10)


def _delete_expired_demo_subscriptions(
    store: PushSubscriptionStore, now: datetime | None = None
) -> int:
    now = now or datetime.now(UTC)
    removed = 0

    for subscription in store.subscriptions_for_user(DEMO_USER_ID):
        created_at = str(subscription.get("created_at") or "")
        if not created_at:
            continue

        try:
            created = datetime.fromisoformat(created_at)
        except ValueError:
            continue
        if created.tzinfo is None:
            created = created.replace(tzinfo=UTC)

        endpoint = str(subscription.get("endpoint") or "")
        if not endpoint:
            continue

        if now - created >= DEMO_SUBSCRIPTION_TTL:
            store.delete_subscription(endpoint)
            removed += 1

    return removed


configure_push_page(app_title="Streamlit Web Push Demo")

st.title("Streamlit Web Push")
st.caption("Reusable web push notifications for Streamlit apps.")

config = push_config_from_secrets(st.secrets)
store = PushSubscriptionStore(JsonSubscriptionPersistence("data/push_subscriptions.json"))
expired_count = _delete_expired_demo_subscriptions(store)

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

if expired_count:
    st.info(f"Removed {expired_count} demo subscription(s) older than 10 minutes.")

st.subheader("Device subscription")
st.warning(
        "iPhone/iPad setup:\n\n"
        "1. Open this site in Safari.\n"
        "2. Tap Share, then scroll down and Add to Home Screen. Name it \"Push\".\n"
        "3. Open Push from the Home Screen icon.\n"
        "4. Enable notifications here."
    )
st.caption("Demo subscriptions are automatically removed 10 minutes after creation.")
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
