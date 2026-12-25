from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

from app.config.settings import settings
from app.ingestion.run import build_chunks


def index_documents() -> int:
    chunks = build_chunks()
    embeddings = HuggingFaceEmbeddings(
        model_name=settings.embedding_model_name,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
    QdrantVectorStore.from_documents(
        chunks,
        embeddings,
        url=settings.qdrant_url,
        collection_name=settings.collection_name,
        force_recreate=True,  # rebuild, so old policy chunks don't stay
    )
    return len(chunks)


if __name__ == "__main__":
    print(f"Indexed {index_documents()} chunks")
