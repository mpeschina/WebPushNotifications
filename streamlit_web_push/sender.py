from __future__ import annotations

import json
from typing import Any, Protocol


class PushStore(Protocol):
    def delete_subscription(self, endpoint: str) -> None: ...

    def subscriptions_for_user(self, user_id: str) -> list[dict[str, Any]]: ...


def send_push(
    *,
    subscription: dict[str, Any],
    title: str,
    body: str,
    url: str = "/",
    vapid_private_key: str,
    vapid_subject: str,
) -> None:
    from pywebpush import webpush

    webpush(
        subscription_info=subscription,
        data=json.dumps({"title": title, "body": body, "url": url}),
        vapid_private_key=vapid_private_key,
        vapid_claims={"sub": vapid_subject},
    )


def send_push_to_user(
    store: PushStore,
    user_id: str,
    title: str,
    body: str,
    url: str = "/",
    *,
    vapid_private_key: str,
    vapid_subject: str,
) -> dict[str, Any]:
    from pywebpush import WebPushException

    sent = 0
    removed = 0
    errors: list[str] = []

    for record in store.subscriptions_for_user(user_id):
        try:
            send_push(
                subscription=record["subscription"],
                title=title,
                body=body,
                url=url,
                vapid_private_key=vapid_private_key,
                vapid_subject=vapid_subject,
            )
            sent += 1
        except WebPushException as error:
            status_code = getattr(getattr(error, "response", None), "status_code", None)
            if status_code in (404, 410):
                store.delete_subscription(record["endpoint"])
                removed += 1
            else:
                errors.append(str(error))

    return {"sent": sent, "removed": removed, "errors": errors}
