from pathlib import Path

from app.config.settings import settings
from app.ingestion.chunker import Chunker
from app.ingestion.cleaner import DocumentCleaner
from app.ingestion.loader import DocumentLoader


def build_chunks():
    loader = DocumentLoader()
    cleaner = DocumentCleaner()
    chunker = Chunker(settings.chunk_size, settings.chunk_overlap)

    chunks = []
    for path in sorted(Path(settings.data_dir).rglob("*")):
        if path.suffix.lower() not in loader.loader_mapping:
            continue
        documents = cleaner.clean(loader.load(str(path)))
        if documents:
            chunks.extend(chunker.split(documents))
    return chunks


if __name__ == "__main__":
    print(f"Created {len(build_chunks())} chunks from {settings.data_dir}")
