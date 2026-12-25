from functools import lru_cache
from typing import BinaryIO

from loguru import logger


@lru_cache
def get_model():
    from faster_whisper import WhisperModel

    logger.info("Loading Whisper Small model...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    logger.info("Whisper model loaded successfully.")

    return model


def transcribe(audio: BinaryIO) -> str:
    try:
        logger.info("Starting audio transcription.")

        segments, info = get_model().transcribe(
            audio,
            vad_filter=True
        )

        transcription = " ".join(
            segment.text.strip() for segment in segments
        ).strip()

        return transcription

    except Exception:
        logger.exception("Audio transcription failed.")
        raise