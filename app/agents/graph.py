import re
from datetime import date, time
from typing import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field, ValidationError

from app.agents import tools
from app.config.settings import settings
from app.rag.chain import ask

YES = {"yes", "y", "نعم", "ايوه", "أيوه", "اه"}


class Leave(BaseModel):
    start: date
    days: int


class Ticket(BaseModel):
    subject: str = Field(min_length=3)


class Meeting(BaseModel):
    day: date
    at: time


class State(TypedDict, total=False):
    message: str
    intent: str
    details: dict
    reply: str


def llm(prompt: str) -> str:
    model = ChatOpenAI(
        model=settings.llm_model_name,
        api_key=settings.openrouter_api_key,
        base_url=settings.base_url,
        temperature=0,
        timeout=settings.llm_timeout,
    )
    return model.invoke(prompt).content


def extract(message: str, schema: type[BaseModel], example: str):
    """Ask the LLM for JSON and validate it. Return None if it is incomplete."""
    today = date.today()
    text = llm(
        f"Today is {today:%A} {today}. Extract the details as JSON only, "
        f"like {example}. Use null if missing.\nMessage: {message}"
    )
    found = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        return schema.model_validate_json(found.group() if found else "")
    except ValidationError:
        return None


def route(state: State) -> State:
    label = llm(
        "Reply with one word only, the intent of the message:\n"
        "question = asks about HR policy\n"
        "balance = asks how many leave days THEY have left\n"
        "leave = wants to submit a leave request\n"
        "ticket = complaint or problem for HR to handle\n"
        "meeting = wants to book a meeting with HR\n"
        "Message: " + state["message"]
    )
    words = re.findall(r"[a-z]+", label.lower())
    intents = ("balance", "leave", "ticket", "meeting")
    return {"intent": next((w for w in words if w in intents), "question")}


def answer(state: State) -> State:
    return {"reply": ask(state["message"])}


def balance(state: State) -> State:
    return {"reply": f"You have {tools.get_leave_balance()} leave days left."}


def leave(state: State) -> State:
    data = extract(state["message"], Leave, '{"start": "YYYY-MM-DD", "days": 1}')
    if data is None:
        return {"reply": "Please send the start date and number of days."}
    problem = tools.check_leave(data.start, data.days)
    if problem:
        return {"reply": problem}
    return {"details": data.model_dump(mode="json"), "reply": ""}


def ticket(state: State) -> State:
    data = extract(state["message"], Ticket, '{"subject": "short summary"}')
    if data is None:
        return {"reply": "Please describe the problem."}
    return {"details": data.model_dump(mode="json"), "reply": ""}


def meeting(state: State) -> State:
    data = extract(state["message"], Meeting, '{"day": "YYYY-MM-DD", "at": "HH:MM"}')
    if data is None:
        return {"reply": "Please send the meeting date and time."}
    problem = tools.check_meeting(data.day, data.at)
    if problem:
        return {"reply": problem}
    return {"details": data.model_dump(mode="json"), "reply": ""}


def confirm(state: State) -> State:
    intent, details = state["intent"], state["details"]
    summary = ", ".join(f"{key}: {value}" for key, value in details.items())
    decision = interrupt(f"Confirm {intent} ({summary})? (yes/no)")
    if decision.strip().lower() not in YES:
        return {"reply": "Cancelled. Nothing was saved."}

    if intent == "leave":
        data = Leave(**details)
        problem = tools.check_leave(data.start, data.days)  # check again
        if problem:
            return {"reply": problem}
        number = tools.request_leave(data.start, data.days)
        return {"reply": f"Leave request #{number} sent to your manager."}
    if intent == "ticket":
        number = tools.create_hr_ticket(details["subject"])
        return {"reply": f"Ticket #{number} created."}

    data = Meeting(**details)
    problem = tools.check_meeting(data.day, data.at)
    if problem:
        return {"reply": problem}
    number = tools.book_hr_meeting(data.day, data.at)
    return {"reply": f"Meeting #{number} booked."}


builder = StateGraph(State)
nodes = {
    "question": answer,
    "balance": balance,
    "leave": leave,
    "ticket": ticket,
    "meeting": meeting,
}
builder.add_node("route", route)
builder.add_node("confirm", confirm)
for name, node in nodes.items():
    builder.add_node(name, node)

builder.add_edge(START, "route")
builder.add_conditional_edges("route", lambda s: s["intent"], list(nodes))
for name in ("leave", "ticket", "meeting"):
    builder.add_conditional_edges(
        name, lambda s: END if s["reply"] else "confirm", ["confirm", END]
    )
builder.add_edge("question", END)
builder.add_edge("balance", END)
builder.add_edge("confirm", END)
graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    turn = 0
    while message := input("\nYou (Enter to exit): ").strip():
        turn += 1
        config = {"configurable": {"thread_id": str(turn)}}
        result = graph.invoke({"message": message}, config)
        if "__interrupt__" in result:
            decision = input(result["__interrupt__"][0].value + " ")
            result = graph.invoke(Command(resume=decision), config)
        print(result["reply"])
