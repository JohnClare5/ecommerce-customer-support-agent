"""Lightweight local FAQ / policy retrieval."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ecommerce_support_shared.schemas import PolicyDocHit

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_KB_PATH = ROOT / "data/processed/knowledge_base/knowledge_base.v1.jsonl"


def tokenize(text: str) -> list[str]:
    """Tokenize English words, ids, and CJK characters for mixed-language retrieval."""

    return re.findall(r"[A-Za-z0-9_/-]+|[\u4e00-\u9fff]", text.lower())


class PolicyRetriever:
    """In-memory TF-IDF retriever for normalized knowledge base documents."""

    def __init__(self, docs: list[dict[str, Any]]) -> None:
        if not docs:
            raise ValueError("PolicyRetriever requires at least one document.")
        self.docs = docs
        self.vectorizer = TfidfVectorizer(tokenizer=tokenize, token_pattern=None)
        corpus = [self._doc_text(doc) for doc in docs]
        self.matrix = self.vectorizer.fit_transform(corpus)

    @classmethod
    def from_jsonl(cls, path: Path = DEFAULT_KB_PATH) -> "PolicyRetriever":
        """Load normalized knowledge base documents from JSONL."""

        docs: list[dict[str, Any]] = []
        with path.open(encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    docs.append(json.loads(line))
        return cls(docs)

    def search(self, query: str, top_k: int = 3) -> list[PolicyDocHit]:
        """Return top-k document hits for a query."""

        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).ravel()
        ranked_indexes = scores.argsort()[::-1][:top_k]
        hits: list[PolicyDocHit] = []
        for index in ranked_indexes:
            score = float(scores[index])
            if score <= 0:
                continue
            doc = self.docs[int(index)]
            hits.append(
                PolicyDocHit(
                    doc_id=doc["doc_id"],
                    title=doc["title"],
                    content=doc["content"],
                    category=doc["category"],
                    source=doc["source"],
                    score=score,
                )
            )
        return hits

    @staticmethod
    def _doc_text(doc: dict[str, Any]) -> str:
        """Build searchable text from a normalized document."""

        return " ".join(
            [
                str(doc.get("title", "")),
                str(doc.get("question", "")),
                str(doc.get("answer", "")),
                str(doc.get("content", "")),
                str(doc.get("category", "")),
            ]
        )


@lru_cache(maxsize=1)
def get_policy_retriever() -> PolicyRetriever:
    """Return the cached local policy retriever."""

    return PolicyRetriever.from_jsonl()


def search_policy_documents(query: str, top_k: int = 3) -> list[PolicyDocHit]:
    """Search local FAQ / policy documents."""

    return get_policy_retriever().search(query=query, top_k=top_k)
