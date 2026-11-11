# AI Research Paper Assistant

Full-stack application for discovering and summarizing research papers.

## Evaluation

An offline harness in `fastapi-service/eval/` measures the RAG pipeline (arXiv papers → all-MiniLM-L6-v2 embeddings → ChromaDB → Groq). It scores three things:

- **Retrieval:** recall@3 and MRR on a golden set of 40 questions. No LLM is involved.
- **/ask:** faithfulness (is every claim supported by the retrieved context?) and answer relevance, scored 1-5 by an LLM judge.
- **/summarize:** faithfulness of each summary to its abstract, scored 1-5 by the judge.

The harness uses a fixed corpus of 30 arXiv papers (10 NLP, 10 vision, 10 RL) indexed in its own Chroma collection, `papers_eval`, so the live `papers` collection is never touched.

### Setup

1. Python 3.10 virtual environment (this repo uses `re-as/`), then `pip install -r fastapi-service/requirements.txt`.
2. Put a free Groq API key in `fastapi-service/.env` as `GROQ_API_KEY=...`. Everything runs on Groq's free tier.
3. Run all commands from `fastapi-service/`. `main.py` stores Chroma data in the relative path `./chroma_db`.

### Baseline

Generator `qwen/qwen3.8-27b`, judge `openai/gpt-oss-120b` (a different model family, and larger), both at `temperature=0`. Generation is capped at 512 tokens. Run `20261111-023611`:

| Metric | Value | n |
|---|---|---|
| Retrieval recall@3 | 0.938 | 40 |
| Retrieval MRR | 0.895 | 40 |
| recall@3 - proposes / method / result / multi-paper | 1.00 / 0.875 / 1.00 / 0.90 | 10 / 16 / 9 / 5 |
| /ask faithfulness (1-5) | 4.75 | 40 |
| /ask relevance (1-5) | 4.72 | 40 |
| /summarize faithfulness (1-5) | 5.00 | 30 |

Retrieval misses three questions (q23, q31, q39). The low /ask relevance scores come from q23 and q31, where the right paper was not in the top 3 and the model said the context did not contain the answer.

### How to run

```
python -m eval.run               # full eval: prints a table, saves eval/results/<timestamp>.json
python -m eval.run --skip-judge  # retrieval only, no API calls
python -m eval.run --limit 5     # first 5 questions and papers only
python -m eval.run --fresh       # ignore the cache and call Groq again
```

The corpus is fetched and indexed automatically on the first run. Every result file keeps, for each question, the retrieved ids, the answer, and the judge's reason and score, not just the averages. Groq calls are retried with backoff on rate limits and cached in `eval/cache/` (gitignored), keyed on the model, the full prompt, `temperature` and `max_tokens`. After a change to retrieval, a prompt or a model, a rerun regenerates only what changed. A cold run makes about 180 calls and is slow on the free tier, which limits the judge model to 8,000 tokens per minute.

### Caveats

- **The judge is not validated yet.** Scores are one model's opinion. See the hand-check below.
- **Small and easy.** 40 questions over a 30-paper corpus of famous, topically distinct papers. Retrieval has few close competitors, so scores are likely higher than on a real, larger collection. Differences of a few hundredths between runs are not meaningful.
- **Golden questions were drafted with AI assistance** from the abstracts. They were paraphrased to avoid copying abstract wording, but a question can still be ambiguous or have an expected id that is debatable.
- **Abstracts only.** The pipeline sees abstracts, not full papers, so a question needing a detail outside the abstract cannot be answered.
- **Same-text judging.** Faithfulness is judged against the retrieved context, not against the truth. A wrong context can yield a "faithful" answer.
- **Not perfectly repeatable.** `temperature=0` reduces variation but does not guarantee identical output from the API. The cache is what makes reruns identical.
- **Output cap.** Answers are cut off at 512 tokens in the eval. The live endpoints are not capped.
- **Model availability.** Groq retires model names (`llama-3.1-8b-instant` and `llama-3.3-70b-versatile` no longer work for this key), so check `GEN_MODEL` in `main.py` and `JUDGE_MODEL` in `eval/judge.py` if calls start failing with 404.

### Hand-check of the judge

`fastapi-service/eval/handcheck.md` lists 10 items (4 chosen for their scores, 3 random /ask, 3 random /summarize) with the question, context, answer, and the judge's score and reason. Fill in your own scores there, then record the outcome here.

> **Hand-check result:** _TODO - agreement between my scores and the judge's, and any systematic disagreement._
