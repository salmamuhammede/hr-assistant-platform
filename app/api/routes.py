from uuid import uuid4

from fastapi import APIRouter, Form, HTTPException, UploadFile
from langgraph.types import Command
from loguru import logger
from pydantic import BaseModel, Field

from app.agents.graph import graph
from app.guardrails.injection import is_injection
from app.voice.stt import transcribe

router = APIRouter()


class Message(BaseModel):
    message: str = Field(min_length=3, max_length=1000)
    thread_id: str | None = None  # send it again to continue a conversation


class Decision(BaseModel):
    thread_id: str
    decision: str


def respond(result: dict, thread_id: str) -> dict:
    if "__interrupt__" in result:
        reply = result["__interrupt__"][0].value
        logger.info("Confirmation required | thread_id={}", thread_id)
        return {
            "thread_id": thread_id,
            "needs_confirmation": True,
            "reply": reply,
        }

    logger.info("Response generated | thread_id={}", thread_id)
    return {
        "thread_id": thread_id,
        "needs_confirmation": False,
        "reply": result["reply"],
    }


@router.get("/health")
def health() -> dict:
    logger.debug("Health check requested")
    return {"status": "ok"}


@router.post("/chat")
def chat(body: Message) -> dict:
    thread_id = body.thread_id or str(uuid4())

    logger.info("Chat request received | thread_id={}", thread_id)

    if is_injection(body.message):
        logger.warning("Prompt injection detected | thread_id={}", thread_id)
        return respond(
            {"reply": "Sorry, I can't follow that request."},
            thread_id,
        )

    try:
        config = {"configurable": {"thread_id": thread_id}}
        result = graph.invoke({"message": body.message}, config)
        return respond(result, thread_id)

    except Exception:
        logger.exception("Chat request failed | thread_id={}", thread_id)
        raise


@router.post("/confirm")
def confirm(body: Decision) -> dict:
    logger.info(
        "Confirmation received | thread_id={} | decision={}",
        body.thread_id,
        body.decision,
    )

    config = {"configurable": {"thread_id": body.thread_id}}

    if "confirm" not in graph.get_state(config).next:
        logger.warning(
            "No pending confirmation | thread_id={}",
            body.thread_id,
        )
        raise HTTPException(
            status_code=404,
            detail="Nothing waiting for confirmation.",
        )

    try:
        result = graph.invoke(Command(resume=body.decision), config)
        return respond(result, body.thread_id)

    except Exception:
        logger.exception(
            "Confirmation failed | thread_id={}",
            body.thread_id,
        )
        raise


@router.post("/voice")
def voice(file: UploadFile, thread_id: str | None = Form(None)) -> dict:
    logger.info(
        "Voice request received | filename={}",
        file.filename,
    )

    try:
        text = transcribe(file.file)

        logger.info("Voice transcription completed")

        if not 3 <= len(text) <= 1000:
            logger.warning(
                "Invalid transcription length | length={}",
                len(text),
            )
            raise HTTPException(
                status_code=422,
                detail="Could not understand the audio.",
            )

        return {"transcript": text, **chat(Message(message=text, thread_id=thread_id))}

    except HTTPException:
        raise

    except Exception:
        logger.exception("Voice request failed")
        raise

    finally:
        file.file.close()
        logger.debug("Uploaded audio file closed")
