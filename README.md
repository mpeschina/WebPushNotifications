# Streamlit Web Push

Reusable Web Push notifications for Streamlit apps. It is a small Python package 
implementing a custom Streamlit component for browser subscribe/unsubscribe,
JSON-backed demo persistence, and a minimal prototype app.

This repo is a stripped down version of my web push implementation that uses a 
MongoDB as persistence layer. 

## What It Provides

- `push_subscribe(...)`: low-level Streamlit component for browser push
  subscription events.
- `render_push_settings(...)`: batteries-included UI that saves or removes
  subscriptions for a user.
- `PushSubscriptionStore`: validates and manages subscriptions.
- `SubscriptionPersistence`: tiny persistence protocol with `read()` and
  `write()` methods.
- `JsonSubscriptionPersistence`: atomic JSON implementation for demos and local
  apps.
- `send_push(...)` and `send_push_to_user(...)`: server-side notification
  helpers using `pywebpush`.
- `configure_push_page(...)`: copies static service worker assets and injects
  manifest/mobile metadata.

## Basic Usage

```python
import streamlit as st
from streamlit_web_push import (
    JsonSubscriptionPersistence,
    PushSubscriptionStore,
    configure_push_page,
    push_config_from_secrets,
    render_push_settings,
    send_push_to_user,
)

configure_push_page()

config = push_config_from_secrets(st.secrets)
store = PushSubscriptionStore(JsonSubscriptionPersistence("data/push_subscriptions.json"))

render_push_settings(
    user_id="current-user-id",
    user_email="user@example.com",
    store=store,
    config=config,
)

send_push_to_user(
    store,
    "current-user-id",
    title="Hello",
    body="Push works",
    url="/",
    vapid_private_key=config.vapid_private_key,
    vapid_subject=config.vapid_subject,
)
```

Custom persistence only needs to implement:

```python
class MyPersistence:
    def read(self) -> dict[str, dict]:
        ...

    def write(self, data: dict[str, dict]) -> None:
        ...
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate VAPID keys:

```bash
python generate_vapid_keys.py
```

Add the printed block to `.streamlit/secrets.toml` locally or Streamlit
Community Cloud **Settings > Secrets**:

```toml
[push]
vapid_public_key = "..."
vapid_private_key = "..."
vapid_subject = "mailto:you@example.com"
```

Static file serving must be enabled so the browser can load the service worker,
manifest, and icons from `static/`:

```toml
[server]
enableStaticServing = true
```

The repo includes this setting in `.streamlit/config.toml`.

## Demo App

Run the prototype app:

```bash
python -m streamlit run streamlit_app.py
```

The demo uses a fixed user ID and JSON persistence at
`data/push_subscriptions.json`. It lets you enable/disable notifications for the
current browser and send a test notification.

On Streamlit Community Cloud, the default service worker URL is:

```text
/~/+/app/static/sw.js
```

For local Streamlit runs, the component falls back to:

```text
/app/static/sw.js
```

For iPhone/iPad Web Push:

1. Open the deployed HTTPS app in Safari.
2. Tap Share, then scroll down and Add to Home Screen. Name it `Push`.
3. Open `Push` from the Home Screen icon.
4. Enable notifications in the app.

## Tests

```bash
python -m pytest
```
