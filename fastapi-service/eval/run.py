"""Run the offline eval.  From fastapi-service/:  python -m eval.run [--skip-judge] [--limit N]"""
import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from rich.console import Console
from rich.table import Table

from main import GEN_MODEL, ASK_PROMPT, SUMMARIZE_PROMPT, retrieve, generate, summarize_text
from eval import judge, llm
from eval.fetch_corpus import CORPUS_PATH, fetch_if_missing
from eval.index_corpus import index_corpus
from eval.metrics import recall_at_k, reciprocal_rank

DATA = Path(__file__).parent / "data"
RESULTS = Path(__file__).parent / "results"
K_RETRIEVE = 10  # retrieve deep enough for MRR
K_CONTEXT = 3    # same k as the live /ask endpoint
GEN_MAX_TOKENS = 512  # keeps one request under the generator's 1000 output-tokens/minute free-tier limit


def cached_generate(question, docs):
    context = "\n".join(d["summary"] for d in docs)
    key = [GEN_MODEL, ASK_PROMPT, question, context, 0, GEN_MAX_TOKENS]
    return llm.cached_call("ask", key, lambda: generate(question, docs, temperature=0, max_tokens=GEN_MAX_TOKENS))


def cached_summarize(abstract):
    key = [GEN_MODEL, SUMMARIZE_PROMPT, abstract, 0, GEN_MAX_TOKENS]
    return llm.cached_call("summarize", key, lambda: summarize_text(abstract, temperature=0, max_tokens=GEN_MAX_TOKENS))


def safe(fn, *args):
    """Run an API call; on failure return {"error": ...} so one bad call doesn't lose the whole run."""
    try:
        return fn(*args)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def eval_ask(golden, coll, skip_judge):
    rows = []
    for i, q in enumerate(golden, 1):
        print(f"[ask {i}/{len(golden)}] {q['id']}")
        docs = retrieve(q["question"], k=K_RETRIEVE, coll=coll)
        ids = [d["arxiv_id"] for d in docs]
        row = {
            "id": q["id"], "type": q.get("type"), "question": q["question"],
            "expected_ids": q["expected_ids"], "retrieved_ids": ids,
            "recall_at_3": recall_at_k(ids, q["expected_ids"], 3),
            "reciprocal_rank": reciprocal_rank(ids, q["expected_ids"], K_RETRIEVE),
        }
        if not skip_judge:
            context_docs = docs[:K_CONTEXT]
            answer = safe(cached_generate, q["question"], context_docs)
            if isinstance(answer, dict):  # generation failed
                row["error"] = answer["error"]
            else:
                row["answer"] = answer
                context = "\n".join(d["summary"] for d in context_docs)
                row["faithfulness"] = safe(judge.judge_faithfulness, context, answer)
                row["relevance"] = safe(judge.judge_relevance, q["question"], answer)
        rows.append(row)
    return rows


def eval_summarize(corpus, skip_judge):
    rows = []
    if skip_judge:
        return rows
    for i, p in enumerate(corpus, 1):
        print(f"[summarize {i}/{len(corpus)}] {p['arxiv_id']}")
        summary = safe(cached_summarize, p["summary"])
        row = {"arxiv_id": p["arxiv_id"], "title": p["title"]}
        if isinstance(summary, dict):
            row["error"] = summary["error"]
        else:
            row["summary"] = summary
            row["faithfulness"] = safe(judge.judge_summary_faithfulness, p["summary"], summary)
        rows.append(row)
    return rows


def scores(rows, key):
    """Valid 1-5 judge scores for one metric, skipping failed calls."""
    return [r[key]["score"] for r in rows if key in r and "score" in r[key]]


def aggregate(ask_rows, sum_rows, skip_judge):
    agg = {
        "recall_at_3": {"mean": mean(r["recall_at_3"] for r in ask_rows), "n": len(ask_rows)},
        "mrr": {"mean": mean(r["reciprocal_rank"] for r in ask_rows), "n": len(ask_rows)},
    }
    by_type = defaultdict(list)
    for r in ask_rows:
        by_type[r["type"]].append(r["recall_at_3"])
    agg["recall_at_3_by_type"] = {t: {"mean": mean(v), "n": len(v)} for t, v in by_type.items()}
    if not skip_judge:
        for name, rows, key in [("ask_faithfulness", ask_rows, "faithfulness"),
                                ("ask_relevance", ask_rows, "relevance"),
                                ("summarize_faithfulness", sum_rows, "faithfulness")]:
            s = scores(rows, key)
            agg[name] = {"mean_score_1_to_5": mean(s) if s else None, "n": len(s), "n_attempted": len(rows)}
    return agg


def print_table(agg, skip_judge):
    console = Console()
    table = Table(title="Eval results")
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_column("n", justify="right")
    table.add_row("retrieval recall@3", f"{agg['recall_at_3']['mean']:.3f}", str(agg["recall_at_3"]["n"]))
    table.add_row("retrieval MRR", f"{agg['mrr']['mean']:.3f}", str(agg["mrr"]["n"]))
    for t, v in sorted(agg["recall_at_3_by_type"].items()):
        table.add_row(f"  recall@3 [{t}]", f"{v['mean']:.3f}", str(v["n"]))
    if not skip_judge:
        labels = {"ask_faithfulness": "/ask faithfulness (1-5)", "ask_relevance": "/ask relevance (1-5)",
                  "summarize_faithfulness": "/summarize faithfulness (1-5)"}
        for key, label in labels.items():
            v = agg[key]
            value = f"{v['mean_score_1_to_5']:.2f}" if v["mean_score_1_to_5"] is not None else "n/a"
            n = f"{v['n']}" + (f" of {v['n_attempted']}" if v["n"] != v["n_attempted"] else "")
            table.add_row(label, value, n)
    console.print(table)


def main():
    # Windows consoles/pipes default to cp1252, which crashes on characters like U+2011 in model output.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-judge", action="store_true", help="retrieval metrics only, no Groq calls")
    parser.add_argument("--limit", type=int, help="only the first N questions / papers")
    parser.add_argument("--fresh", action="store_true", help="ignore the cache and overwrite it with new calls")
    args = parser.parse_args()
    llm.FRESH = args.fresh

    fetch_if_missing()
    coll = index_corpus()
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    golden = json.loads((DATA / "golden.json").read_text(encoding="utf-8"))
    if args.limit:
        golden, corpus = golden[:args.limit], corpus[:args.limit]

    ask_rows = eval_ask(golden, coll, args.skip_judge)
    sum_rows = eval_summarize(corpus, args.skip_judge)
    agg = aggregate(ask_rows, sum_rows, args.skip_judge)
    print_table(agg, args.skip_judge)
    print(f"Cache: {llm.STATS['hits']} hits, {llm.STATS['misses']} new calls")

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{datetime.now():%Y%m%d-%H%M%S}.json"
    out.write_text(json.dumps({
        "config": {
            "generator": GEN_MODEL, "judge": judge.JUDGE_MODEL, "judge_prompt_version": judge.JUDGE_PROMPT_VERSION,
            "k_retrieve": K_RETRIEVE, "k_context": K_CONTEXT, "temperature": 0, "gen_max_tokens": GEN_MAX_TOKENS,
            "cache_hits": llm.STATS["hits"], "cache_misses": llm.STATS["misses"], "fresh": args.fresh,
            "ask_prompt": ASK_PROMPT, "summarize_prompt": SUMMARIZE_PROMPT,
            "corpus_size": len(corpus), "n_questions": len(golden), "skip_judge": args.skip_judge,
        },
        "aggregate": agg, "ask": ask_rows, "summarize": sum_rows,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
