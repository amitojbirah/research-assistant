"""Retrieval metrics. No LLM needed."""


def recall_at_k(retrieved_ids, expected_ids, k):
    """Fraction of the expected papers that appear in the top k results."""
    return len(set(retrieved_ids[:k]) & set(expected_ids)) / len(expected_ids)


def reciprocal_rank(retrieved_ids, expected_ids, k=10):
    """1 / rank of the first expected paper in the top k (0 if none is there)."""
    for rank, paper_id in enumerate(retrieved_ids[:k], start=1):
        if paper_id in expected_ids:
            return 1 / rank
    return 0.0
