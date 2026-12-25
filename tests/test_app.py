from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.agents import graph, tools
from app.main import app

client = TestClient(app)
START = date.today() + timedelta(days=10)


def fake_llm(intent: str, details: str = "{}"):
    def llm(prompt: str) -> str:
        if "intent classifier" in prompt:
            return intent
        if "Rewrite the last message" in prompt:
            return prompt.split("<last_message>\n")[1].split("\n")[0]
        return details

    return llm


def chat(message: str, **extra) -> dict:
    return client.post("/chat", json={"message": message, **extra}).json()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("decision, balance", [("yes", 19), ("no", 21)])
def test_leave_is_saved_only_after_yes(monkeypatch, decision, balance):
    monkeypatch.setattr(
        graph, "llm", fake_llm("leave", f'{{"start": "{START}", "days": 2}}')
    )
    first = chat("I want leave")
    assert first["needs_confirmation"] and tools.get_leave_balance() == 21

    body = {"thread_id": first["thread_id"], "decision": decision}
    assert client.post("/confirm", json=body).status_code == 200
    assert tools.get_leave_balance() == balance
    assert client.post("/confirm", json=body).status_code == 404


def test_booked_slot_is_refused(monkeypatch):
    day = date(2099, 1, 4)
    tools.book_hr_meeting(day, tools.time(10))
    monkeypatch.setattr(
        graph, "llm", fake_llm("meeting", f'{{"day": "{day}", "at": "10:00"}}')
    )
    assert "already booked" in chat("Book HR")["reply"]


@pytest.mark.parametrize("label", ["leave.", "Intent: leave"])
def test_noisy_intent_label(monkeypatch, label):
    monkeypatch.setattr(graph, "llm", fake_llm(label))
    assert "start date" in chat("I want leave")["reply"]


def test_follow_up_uses_history(monkeypatch):
    prompts = []
    fake = fake_llm("leave", f'{{"start": "{START}", "days": 3}}')
    monkeypatch.setattr(graph, "llm", lambda p: prompts.append(p) or fake(p))
    first = chat("2 days of leave please")
    second = chat("make it 3 days", thread_id=first["thread_id"])

    assert second["thread_id"] == first["thread_id"] and second["needs_confirmation"]
    rewrite = next(p for p in prompts if "Rewrite the last message" in p)
    assert "2 days of leave please" in rewrite
