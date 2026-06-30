from datetime import datetime, timezone
from pathlib import Path

import pytest

from streamlit_web_push import JsonSubscriptionPersistence, PushSubscriptionStore, validate_subscription


def subscription(endpoint: str = "https://push.example/one") -> dict:
    return {
        "endpoint": endpoint,
        "keys": {
            "p256dh": "p256dh-key",
            "auth": "auth-key",
        },
    }


def at(value: str) -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)


def test_json_persistence_reads_missing_file_as_empty(tmp_path: Path) -> None:
    persistence = JsonSubscriptionPersistence(tmp_path / "push_subscriptions.json")

    assert persistence.read() == {}


def test_json_persistence_reads_invalid_or_non_dict_as_empty(tmp_path: Path) -> None:
    path = tmp_path / "push_subscriptions.json"
    persistence = JsonSubscriptionPersistence(path)

    path.write_text("not json", encoding="utf-8")
    assert persistence.read() == {}

    path.write_text("[]", encoding="utf-8")
    assert persistence.read() == {}


def test_json_persistence_writes_atomically_readable_json(tmp_path: Path) -> None:
    persistence = JsonSubscriptionPersistence(tmp_path / "push_subscriptions.json")

    persistence.write({"endpoint": {"user_id": "alice"}})

    assert persistence.read() == {"endpoint": {"user_id": "alice"}}


def test_push_store_saves_updates_and_deletes_by_endpoint(tmp_path: Path) -> None:
    store = PushSubscriptionStore(JsonSubscriptionPersistence(tmp_path / "push_subscriptions.json"))

    first = store.save_subscription(
        "alice",
        "Alice@Example.com",
        subscription(),
        user_agent="first-agent",
        now=at("2026-06-01T09:00:00"),
    )
    second = store.save_subscription(
        "alice",
        "alice@example.com",
        subscription(),
        user_agent="second-agent",
        now=at("2026-06-01T10:00:00"),
    )

    assert first["created_at"] == second["created_at"]
    assert second["updated_at"] != first["updated_at"]
    assert second["user_email"] == "alice@example.com"
    assert second["user_agent"] == "second-agent"
    assert len(store.subscriptions_for_user("alice")) == 1

    store.delete_subscription("https://push.example/one")

    assert store.subscriptions_for_user("alice") == []


def test_push_store_allows_multiple_endpoints_per_user(tmp_path: Path) -> None:
    store = PushSubscriptionStore(JsonSubscriptionPersistence(tmp_path / "push_subscriptions.json"))

    store.save_subscription("alice", "alice@example.com", subscription("https://push.example/one"))
    store.save_subscription("alice", "alice@example.com", subscription("https://push.example/two"))
    store.save_subscription("bob", "bob@example.com", subscription("https://push.example/three"))

    endpoints = {record["endpoint"] for record in store.subscriptions_for_user("alice")}

    assert endpoints == {"https://push.example/one", "https://push.example/two"}


def test_validate_subscription_rejects_invalid_subscription() -> None:
    with pytest.raises(ValueError, match="missing endpoint"):
        validate_subscription({"keys": {"p256dh": "x", "auth": "y"}})

    with pytest.raises(ValueError, match="missing keys"):
        validate_subscription({"endpoint": "https://push.example/one"})
