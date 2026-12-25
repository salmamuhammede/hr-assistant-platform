from uuid import uuid4

from fastapi import APIRouter, HTTPException, UploadFile
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.agents.graph import graph
from app.guardrails.injection import is_injection
from app.voice.stt import transcribe

router = APIRouter()


class Message(BaseModel):
    message: str = Field(min_length=3, max_length=1000)


class Decision(BaseModel):
    thread_id: str
    decision: str


def respond(result: dict, thread_id: str) -> dict:
    if "__interrupt__" in result:
        return {
            "thread_id": thread_id,
            "needs_confirmation": True,
            "reply": result["__interrupt__"][0].value,
        }
    return {
        "thread_id": thread_id,
        "needs_confirmation": False,
        "reply": result["reply"],
    }


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/chat")
def chat(body: Message) -> dict:
    thread_id = str(uuid4())
    if is_injection(body.message):
        return respond({"reply": "Sorry, I can't follow that request."}, thread_id)
    config = {"configurable": {"thread_id": thread_id}}
    return respond(graph.invoke({"message": body.message}, config), thread_id)


@router.post("/confirm")
def confirm(body: Decision) -> dict:
    config = {"configurable": {"thread_id": body.thread_id}}
    if "confirm" not in graph.get_state(config).next:
        raise HTTPException(status_code=404, detail="Nothing waiting for confirmation.")
    result = graph.invoke(Command(resume=body.decision), config)
    return respond(result, body.thread_id)


@router.post("/voice")
def voice(file: UploadFile) -> dict:
    text = transcribe(file.file)
    if not 3 <= len(text) <= 1000:
        raise HTTPException(status_code=422, detail="Could not understand the audio.")
    return {"transcript": text, **chat(Message(message=text))}
