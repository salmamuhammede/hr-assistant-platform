import operator
import re
from datetime import date, time
from typing import Annotated, TypedDict

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from loguru import logger
from pydantic import BaseModel, Field, ValidationError

from app.agents import tools
from app.config.prompts import (
    get_extraction_prompt,
    get_intent_prompt,
    get_rewrite_prompt,
)
from app.config.settings import settings
from app.rag.chain import ask

YES = {"yes", "y", "نعم", "ايوه", "أيوه", "اه"}
UNKNOWN = re.compile(
    r"^\s*(i don['’]t know|i do not know|لا أعرف|لا اعرف|معرفش)", re.IGNORECASE
)
MAX_HISTORY = 10


class Leave(BaseModel):
    start: date
    days: int


class Ticket(BaseModel):
    subject: str = Field(min_length=3)


class Meeting(BaseModel):
    day: date
    at: time


def keep_last(old: list[dict], new: list[dict]) -> list[dict]:
    """Custom reducer: append the new messages and keep only the latest ones."""
    return (old + new)[-MAX_HISTORY:]


class State(TypedDict, total=False):
    message: str
    intent: str
    details: dict
    reply: str
    history: Annotated[list[dict], keep_last]  # custom reducer
    trace: Annotated[list[str], operator.add]  # built-in reducer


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
    text = llm(get_extraction_prompt(today, example, message))
    found = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        return schema.model_validate_json(found.group() if found else "")
    except ValidationError as error:
        logger.warning(
            "Incomplete {} details ({} errors)", schema.__name__, error.error_count()
        )
        return None


def contextualize(history: list[dict], message: str) -> str:
    """Use earlier messages to understand follow-ups like 'make it 3 days'."""
    if not history:
        return message
    return llm(get_rewrite_prompt(history, message)).strip() or message


def route(state: State) -> State:
    message = contextualize(state.get("history", []), state["message"])
    label = llm(get_intent_prompt(message)).strip().lower()

    intents = {"question", "balance", "leave", "ticket", "meeting"}

    words = re.findall(r"[a-z]+", label)
    intent = next((w for w in reversed(words) if w in intents), "question")

    logger.info("Intent classified as: {}", intent)

    return {
        "message": message,
        "intent": intent,
        "history": [{"role": "user", "content": state["message"]}],
    }


def answer(state: State) -> State:
    reply = ask(state["message"])
    if UNKNOWN.match(reply):
        logger.warning("The documents did not cover the question")
        if re.search(r"[\u0600-\u06FF]", state["message"]):
            return {"reply": "لا أعرف، هذه المعلومة غير متوفرة في سياسات الشركة."}
        return {"reply": "I don't know. The company policies don't cover this."}
    return {"reply": reply}


def balance(state: State) -> State:
    days = tools.get_leave_balance()

    if re.search(r"[\u0600-\u06FF]", state["message"]):
        reply = f"متبقي لك {days} يوم إجازة."
    else:
        reply = f"You have {days} leave days left."

    return {"reply": reply}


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
        logger.info("User cancelled the {} request", intent)
        return {"reply": "Cancelled. Nothing was saved."}

    if intent == "leave":
        data = Leave(**details)
        problem = tools.check_leave(data.start, data.days)  # check again
        if problem:
            return {"reply": problem}
        number = tools.request_leave(data.start, data.days)
        return {"reply": f"Leave request #{number} saved."}
    if intent == "ticket":
        number = tools.create_hr_ticket(details["subject"])
        return {"reply": f"Ticket #{number} created."}

    data = Meeting(**details)
    problem = tools.check_meeting(data.day, data.at)
    if problem:
        return {"reply": problem}
    number = tools.book_hr_meeting(data.day, data.at)
    return {"reply": f"Meeting #{number} booked."}


def logged(name, node):
    """Log a node and record its trace and reply through the reducers."""

    def run(state: State) -> State:
        logger.debug("Node started: {}", name)
        update = node(state)  # an interrupt passes straight through
        update["trace"] = [name]
        if update.get("reply"):
            update["history"] = [{"role": "assistant", "content": update["reply"]}]
        logger.debug("Node finished: {}", name)
        return update

    return run


builder = StateGraph(State)
nodes = {
    "question": answer,
    "balance": balance,
    "leave": leave,
    "ticket": ticket,
    "meeting": meeting,
}
builder.add_node("route", logged("route", route))
builder.add_node("confirm", logged("confirm", confirm))
for name, node in nodes.items():
    builder.add_node(name, logged(name, node))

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
    config = {"configurable": {"thread_id": "cli"}}  # one thread keeps history
    while message := input("\nYou (Enter to exit): ").strip():
        result = graph.invoke({"message": message}, config)
        if "__interrupt__" in result:
            decision = input(result["__interrupt__"][0].value + " ")
            result = graph.invoke(Command(resume=decision), config)
        print(result["reply"])
