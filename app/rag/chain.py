import sys
from functools import lru_cache
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_qdrant import QdrantVectorStore

from app.config.settings import settings
from app.guardrails.injection import is_injection
from app.ingestion.run import build_chunks
from app.rag.context_selector import ContextSelector
from app.rag.hybrid_search import HybridSearch
from app.rag.keyword_search import KeywordSearch
from app.rag.semantic_search import SemanticSearch

PROMPT = ChatPromptTemplate.from_template(
    """You are an HR assistant. Answer only from the context.
If the answer is not there, say you don't know.
Reply in the language of the question and cite sources like [1].

Context:
{context}

Question: {question}"""
)


@lru_cache
def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model_name,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )


@lru_cache
def get_keyword_search() -> KeywordSearch:
    return KeywordSearch(build_chunks())


def ask(question: str) -> str:
    store = QdrantVectorStore.from_existing_collection(
        embedding=get_embeddings(),
        url=settings.qdrant_url,
        collection_name=settings.collection_name,
    )
    hybrid = HybridSearch(SemanticSearch(store), get_keyword_search())
    results = hybrid.search(
        question,
        k=settings.semantic_top_k,
        semantic_k=settings.semantic_top_k,
        keyword_k=settings.keyword_top_k,
    )
    selected = ContextSelector(max_chunks=settings.context_top_k).select(results)
    docs = [doc for doc, _ in selected]
    docs = [d for d in docs if not is_injection(d.page_content)]

    blocks, sources = [], []
    for i, doc in enumerate(docs, start=1):
        name = Path(doc.metadata["source"]).name
        page = doc.metadata.get("page")
        label = f"[{i}] {name}" + (f", page {page + 1}" if page is not None else "")
        blocks.append(f"{label}\n{doc.page_content}")
        sources.append(label)

    llm = ChatOpenAI(
        model=settings.llm_model_name,
        api_key=settings.openrouter_api_key,
        base_url=settings.base_url,
        temperature=settings.temperature,
        timeout=settings.llm_timeout,
    )
    answer = (PROMPT | llm).invoke(
        {"context": "\n\n".join(blocks), "question": question}
    )
    return answer.content + "\n\nRetrieved:\n" + "\n".join(sources)


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or "How many annual leave days do I get?"))
