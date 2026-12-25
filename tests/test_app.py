from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.agents import graph, tools
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_requests():
    tools.REQUESTS.clear()


def fake_llm(start: date):
    def llm(prompt: str) -> str:
        if prompt.startswith("Reply with one word"):
            return "leave"
        return f'{{"start": "{start}", "days": 2}}'

    return llm


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("decision, saved", [("yes", 1), ("no", 0)])
def test_leave_needs_confirmation(monkeypatch, decision, saved):
    monkeypatch.setattr(graph, "llm", fake_llm(date.today() + timedelta(days=10)))
    first = client.post("/chat", json={"message": "I want leave"}).json()
    assert first["needs_confirmation"] and tools.REQUESTS == []

    body = {"thread_id": first["thread_id"], "decision": decision}
    assert client.post("/confirm", json=body).status_code == 200
    assert len(tools.REQUESTS) == saved
    # the same request cannot be confirmed twice
    assert client.post("/confirm", json=body).status_code == 404


def test_short_notice_is_refused(monkeypatch):
    monkeypatch.setattr(graph, "llm", fake_llm(date.today()))
    reply = client.post("/chat", json={"message": "I want leave"}).json()
    assert not reply["needs_confirmation"] and "7 days" in reply["reply"]


@pytest.mark.parametrize(
    "intent, details, store",
    [
        ("ticket", '{"subject": "salary is late"}', tools.TICKETS),
        ("meeting", '{"day": "2099-01-04", "at": "10:00"}', tools.MEETINGS),
    ],
)
def test_ticket_and_meeting(monkeypatch, intent, details, store):
    store.clear()
    monkeypatch.setattr(
        graph,
        "llm",
        lambda p: intent if p.startswith("Reply with one word") else details,
    )
    first = client.post("/chat", json={"message": "help me"}).json()
    assert first["needs_confirmation"] and store == []
    body = {"thread_id": first["thread_id"], "decision": "yes"}
    client.post("/confirm", json=body)
    assert len(store) == 1


def test_balance(monkeypatch):
    monkeypatch.setattr(graph, "llm", lambda p: "balance")
    reply = client.post("/chat", json={"message": "my balance?"}).json()["reply"]
    assert "21" in reply
