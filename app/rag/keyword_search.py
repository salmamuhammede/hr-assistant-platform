# Standard library
import re

# Third-party
from langchain_core.documents import Document
from loguru import logger
from rank_bm25 import BM25Okapi

# Local


class KeywordSearch:
    """
    Perform keyword-based retrieval using BM25.

    BM25 focuses on lexical matching between the query
    and document chunks.
    """

    def __init__(
        self,
        documents: list[Document],
    ) -> None:
        self.documents = documents

        if not documents:
            raise ValueError("KeywordSearch requires at least one document.")

        # Tokenize documents
        tokenized_documents = [
            self._tokenize(document.page_content) for document in documents
        ]

        # Build BM25 index
        self.bm25 = BM25Okapi(tokenized_documents)

        logger.info(f"BM25 index created with {len(documents)} documents.")

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        text = re.sub(r"[\u064B-\u0652]", "", text.lower())
        text = re.sub("[أإآ]", "ا", text).replace("ة", "ه").replace("ى", "ي")
        words = re.findall(r"\w+", text)
        return [w[2:] if w.startswith("ال") and len(w) > 3 else w for w in words]

    def search(
        self,
        query: str,
        k: int = 10,
    ) -> list[tuple[Document, float]]:
        """
        Search documents using BM25.
        """

        if not query.strip():
            logger.warning("Empty keyword search query.")
            return []

        if k <= 0:
            raise ValueError("k must be greater than 0.")

        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)

        # 1. Sort all chunks by score
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True,
        )

        # 2. Keep chunks that share a word with the query
        query_words = set(tokenized_query)
        ranked_indices = [
            i
            for i in ranked_indices
            if query_words & set(self._tokenize(self.documents[i].page_content))
        ][:k]

        results = [(self.documents[i], float(scores[i])) for i in ranked_indices]

        logger.info(f"Keyword search returned {len(results)} results.")

        return results
