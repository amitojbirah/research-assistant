"""Index eval/data/corpus.json into the separate Chroma collection "papers_eval".

Run from fastapi-service/:  python -m eval.index_corpus
"""
import json

from main import chroma_client, embedding_model, paper_text
from eval.fetch_corpus import CORPUS_PATH

EVAL_COLLECTION = "papers_eval"


def get_eval_collection():
    return chroma_client.get_or_create_collection(name=EVAL_COLLECTION)


def index_corpus():
    papers = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    coll = get_eval_collection()
    embeddings = embedding_model.encode([paper_text(p) for p in papers]).tolist()
    coll.upsert(  # upsert -> safe to rerun
        ids=[p["arxiv_id"] for p in papers],
        embeddings=embeddings,
        metadatas=papers,
    )
    return coll


if __name__ == "__main__":
    coll = index_corpus()
    print(f"{EVAL_COLLECTION}: {coll.count()} papers")
