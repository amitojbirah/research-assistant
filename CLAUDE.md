# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# AI Research Paper Assistant

## Project
Full-stack app for discovering and summarizing research papers.
- backend/: Spring Boot + MySQL + MongoDB
- fastapi-service/: arXiv search, RAG Q&A, summarization
- frontend/: React
- Runs via docker-compose.yaml

## RAG pipeline (fastapi-service)
arXiv papers → all-MiniLM-L6-v2 embeddings → ChromaDB → Groq (qwen/qwen3.8-27b)
- Eval judge (LLM-as-judge): openai/gpt-oss-120b on Groq

## Environment
- Windows, VS Code
- Python venv: re-as
- GROQ_API_KEY in .env

## Eval (fastapi-service/eval)
Run from `fastapi-service/` with the venv's Python (`..\re-as\Scripts\python.exe`), because `./chroma_db` is a relative path.
- `python -m eval.run` runs everything: retrieval metrics, then /ask and /summarize LLM-as-judge. Prints a table and writes `eval/results/<timestamp>.json`
- `python -m eval.run --skip-judge` retrieval metrics only, no Groq calls
- `python -m eval.run --limit 5` only the first 5 questions and papers
- `python -m eval.run --fresh` ignore the cache and call Groq again
- `python -m eval.fetch_corpus [--refetch]` and `python -m eval.index_corpus` are run automatically by `eval.run`; run them alone only to rebuild the corpus or the `papers_eval` collection
- Fixed inputs: `eval/data/corpus.json` (30 papers) and `eval/data/golden.json` (40 questions). Changing either changes the baseline
- Groq responses are cached in `eval/cache/` (gitignored), keyed on model + full prompt + temperature + max_tokens
- The live `papers` collection is never touched; the eval uses `papers_eval`

## Rules
- Everything must run on free tiers. No paid APIs or services.
- Explain each step before implementing it. I'm doing this to learn.
- Stop after each step so I can review before you continue.
