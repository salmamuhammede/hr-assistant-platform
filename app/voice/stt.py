from functools import lru_cache
from typing import BinaryIO


@lru_cache
def get_model():
    from faster_whisper import WhisperModel

    return WhisperModel("small", device="cpu", compute_type="int8")


def transcribe(audio: BinaryIO) -> str:
    """Speech to text. Detects Arabic or English automatically."""
    segments, _ = get_model().transcribe(audio, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments).strip()
