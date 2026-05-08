from ecommerce_support_agent.retrieval import PolicyRetriever


def test_policy_retriever_returns_hits() -> None:
    retriever = PolicyRetriever(
        [
            {
                "doc_id": "doc_1",
                "title": "Refund policy",
                "question": "How long does refund take?",
                "answer": "Refunds usually take 3 to 5 business days.",
                "content": "Q: How long does refund take?\nA: Refunds usually take 3 to 5 business days.",
                "category": "refund",
                "source": "unit_test",
            },
            {
                "doc_id": "doc_2",
                "title": "Shipping policy",
                "question": "How do I track shipping?",
                "answer": "Use your logistics number.",
                "content": "Q: How do I track shipping?\nA: Use your logistics number.",
                "category": "shipping",
                "source": "unit_test",
            },
        ]
    )

    hits = retriever.search("refund business days")

    assert hits
    assert hits[0].doc_id == "doc_1"


def test_policy_retriever_returns_empty_for_no_match() -> None:
    retriever = PolicyRetriever(
        [
            {
                "doc_id": "doc_1",
                "title": "Refund policy",
                "content": "refund",
                "category": "refund",
                "source": "unit_test",
            }
        ]
    )

    assert retriever.search("zzzz") == []
