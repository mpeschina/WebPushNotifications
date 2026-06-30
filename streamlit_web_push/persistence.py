from __future__ import annotations

import copy
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol


class SubscriptionPersistence(Protocol):
    def read(self) -> dict[str, dict[str, Any]]: ...

    def write(self, data: dict[str, dict[str, Any]]) -> None: ...


def _now_iso(now: datetime | None = None) -> str:
    value = now or datetime.now(UTC)
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.isoformat()


def _normalize_email(email: str) -> str:
    return email.strip().lower()


class JsonSubscriptionPersistence:
    def __init__(self, path: str | Path = "data/push_subscriptions.json") -> None:
        self.path = Path(path)

    def read(self) -> dict[str, dict[str, Any]]:
        if not self.path.exists():
            return {}
        try:
            with self.path.open(encoding="utf-8") as file:
                loaded = json.load(file)
        except (OSError, json.JSONDecodeError):
            return {}
        if not isinstance(loaded, dict):
            return {}
        return {key: value for key, value in loaded.items() if isinstance(value, dict)}

    def write(self, data: dict[str, dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_path = tempfile.mkstemp(
            dir=self.path.parent,
            prefix=f".{self.path.name}.",
            suffix=".tmp",
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, sort_keys=True)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary_path, self.path)
        finally:
            if os.path.exists(temporary_path):
                os.unlink(temporary_path)


def validate_subscription(subscription: dict[str, Any]) -> str:
    endpoint = subscription.get("endpoint")
    if not isinstance(endpoint, str) or not endpoint.strip():
        raise ValueError("Invalid subscription: missing endpoint.")
    keys = subscription.get("keys")
    if not isinstance(keys, dict) or not keys.get("p256dh") or not keys.get("auth"):
        raise ValueError("Invalid subscription: missing keys.")
    return endpoint


class PushSubscriptionStore:
    def __init__(self, persistence: SubscriptionPersistence) -> None:
        self.persistence = persistence

    def save_subscription(
        self,
        user_id: str,
        user_email: str,
        subscription: dict[str, Any],
        user_agent: str | None = None,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        endpoint = validate_subscription(subscription)
        data = self.persistence.read()
        now_iso = _now_iso(now)
        existing = data.get(endpoint, {})
        record = {
            "endpoint": endpoint,
            "user_id": user_id,
            "user_email": _normalize_email(user_email),
            "subscription": copy.deepcopy(subscription),
            "user_agent": user_agent or "",
            "created_at": str(existing.get("created_at") or now_iso),
            "updated_at": now_iso,
        }
        data[endpoint] = record
        self.persistence.write(data)
        return copy.deepcopy(record)

    def delete_subscription(self, endpoint: str) -> None:
        data = self.persistence.read()
        if endpoint in data:
            del data[endpoint]
            self.persistence.write(data)

    def subscriptions_for_user(self, user_id: str) -> list[dict[str, Any]]:
        return [
            copy.deepcopy(record)
            for record in self.persistence.read().values()
            if record.get("user_id") == user_id and isinstance(record.get("subscription"), dict)
        ]
