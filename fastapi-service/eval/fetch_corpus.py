"""Fetch a fixed list of arXiv papers into eval/data/corpus.json.

Run from fastapi-service/:  python -m eval.fetch_corpus [--refetch]
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

CORPUS_PATH = Path(__file__).parent / "data" / "corpus.json"
ATOM = {"atom": "http://www.w3.org/2005/Atom"}

# 10 NLP, 10 vision, 10 RL. Changing this list changes the eval, so the golden set must change with it.
ARXIV_IDS = [
    # NLP
    "1706.03762",  # Attention Is All You Need
    "1810.04805",  # BERT
    "2005.11401",  # Retrieval-Augmented Generation
    "2106.09685",  # LoRA
    "2201.11903",  # Chain-of-Thought prompting
    "2005.14165",  # GPT-3
    "1910.10683",  # T5
    "1301.3781",   # word2vec
    "1409.0473",   # Bahdanau attention (NMT by jointly learning to align and translate)
    "2203.02155",  # InstructGPT
    # Vision
    "1512.03385",  # ResNet
    "2010.11929",  # ViT
    "1506.02640",  # YOLO
    "1505.04597",  # U-Net
    "1409.1556",   # VGG
    "1406.2661",   # GAN
    "2103.00020",  # CLIP
    "1506.01497",  # Faster R-CNN
    "1703.06870",  # Mask R-CNN
    "2006.11239",  # DDPM
    # RL
    "1312.5602",   # DQN (Playing Atari)
    "1707.06347",  # PPO
    "1509.02971",  # DDPG
    "1602.01783",  # A3C
    "1801.01290",  # SAC
    "1502.05477",  # TRPO
    "1509.06461",  # Double DQN
    "1712.01815",  # AlphaZero
    "1511.05952",  # Prioritized Experience Replay
    "1706.03741",  # Deep RL from human preferences
]


def clean(text):
    """arXiv wraps abstracts with hard line breaks; collapse all whitespace runs to one space."""
    return re.sub(r"\s+", " ", text).strip()


def fetch(ids):
    url = "http://export.arxiv.org/api/query"
    params = {"id_list": ",".join(ids), "max_results": len(ids)}  # default max_results is 10
    response = requests.get(url, params=params, headers={"User-Agent": "research-assist-eval/1.0"}, timeout=60)
    response.raise_for_status()
    root = ET.fromstring(response.content)

    papers = []
    for entry in root.findall("atom:entry", ATOM):
        # <id> looks like http://arxiv.org/abs/1706.03762v7 -> keep "1706.03762"
        raw_id = entry.find("atom:id", ATOM).text.rsplit("/abs/", 1)[-1]
        papers.append({
            "arxiv_id": re.sub(r"v\d+$", "", raw_id),
            "title": clean(entry.find("atom:title", ATOM).text),
            "summary": clean(entry.find("atom:summary", ATOM).text),
            "published": entry.find("atom:published", ATOM).text,
        })
    return papers


def fetch_if_missing():
    """Used by eval.run: download the corpus only if corpus.json doesn't exist yet."""
    if not CORPUS_PATH.exists():
        write_corpus()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refetch", action="store_true", help="overwrite an existing corpus.json")
    args = parser.parse_args()
    write_corpus(refetch=args.refetch)


def write_corpus(refetch=False):
    if CORPUS_PATH.exists() and not refetch:
        print(f"{CORPUS_PATH} already exists; use --refetch to overwrite.")
        return

    papers = fetch(ARXIV_IDS)
    missing = set(ARXIV_IDS) - {p["arxiv_id"] for p in papers}
    if missing:
        sys.exit(f"arXiv did not return: {sorted(missing)}. Not writing corpus.json.")

    CORPUS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CORPUS_PATH.write_text(json.dumps(papers, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(papers)} papers to {CORPUS_PATH}")
    for p in papers:
        print(f"  {p['arxiv_id']:<11} {p['title']}")


if __name__ == "__main__":
    main()
