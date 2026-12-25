
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from app.api.routes import router
from app.voice.stt import get_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")

    # Load Whisper before accepting requests
    get_model()

    logger.info("All models loaded. Application is ready.")

    yield

    logger.info("Shutting down application...")


app = FastAPI(lifespan=lifespan)

app.include_router(router)
