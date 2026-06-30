from streamlit_web_push import ui


def subscription_event(endpoint: str = "https://push.example/one") -> dict:
    return {
        "ok": True,
        "subscription": {
            "endpoint": endpoint,
            "keys": {"p256dh": "x", "auth": "y"},
        },
    }


def test_component_event_signature_identifies_event_types() -> None:
    assert ui._component_event_signature(subscription_event("one")) == "subscribe:one"
    assert ui._component_event_signature({"ok": True, "unsubscribe": True, "endpoint": "one"}) == "unsubscribe:one"
    assert ui._component_event_signature({"ok": False, "error": "denied"}) == "error:denied"
    assert ui._component_event_signature({"ok": True}) is None


def test_component_event_is_processed_once(monkeypatch) -> None:
    state = {}
    monkeypatch.setattr(ui.st, "session_state", state)
    event = subscription_event("one")

    assert ui._should_process_component_event(event, "component") is True
    assert ui._should_process_component_event(event, "component") is False


def test_ignored_subscription_event_is_skipped_once(monkeypatch) -> None:
    state = {"component:ignored_event": "subscribe:one"}
    monkeypatch.setattr(ui.st, "session_state", state)
    event = subscription_event("one")

    assert ui._should_process_component_event(event, "component") is False
    assert "component:ignored_event" not in state
    assert state["component:last_event"] == "subscribe:one"
    assert ui._should_process_component_event(event, "component") is False

    next_event = subscription_event("two")
    assert ui._should_process_component_event(next_event, "component") is True
