"""Reliability layer for every Groq call the eval makes: retry with backoff + on-disk cache."""
import hashlib
import json
import random
import time
from pathlib import Path

import groq

CACHE_DIR = Path(__file__).parent / "cache"
MAX_TRIES = 6
MAX_WAIT_S = 90

FRESH = False                      # set by run.py --fresh: ignore cached values and overwrite them
STATS = {"hits": 0, "misses": 0}


def _is_transient(e):
    if isinstance(e, groq.APIConnectionError):  # includes timeouts
        return True
    if isinstance(e, groq.RateLimitError):
        # "Request too large" means one request exceeds the limit by itself; waiting can't fix it.
        return "request too large" not in str(e).lower()
    return isinstance(e, groq.APIStatusError) and e.status_code >= 500


def _retry_after(e):
    try:
        return float(e.response.headers.get("retry-after"))
    except (AttributeError, TypeError, ValueError):
        return None


def with_retry(fn):
    """Call fn(); on a transient Groq error wait (retry-after header, else exponential + jitter) and retry."""
    for attempt in range(MAX_TRIES):
        try:
            return fn()
        except (groq.APIConnectionError, groq.APIStatusError) as e:
            if not _is_transient(e) or attempt == MAX_TRIES - 1:
                raise
            wait = _retry_after(e)
            if wait is None:
                wait = 2 ** attempt + random.random()
            wait = min(wait, MAX_WAIT_S)
            print(f"  {type(e).__name__}; retry {attempt + 1}/{MAX_TRIES - 1} in {wait:.0f}s", flush=True)
            time.sleep(wait)


def cache_key(kind, key_parts):
    """Hash of everything that affects the output: callers pass model, rendered prompt, temperature, max_tokens."""
    blob = json.dumps([kind, key_parts], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def cached_call(kind, key_parts, fn):
    """Return the cached value for this key, else run fn() with retries and cache it. Failures are never cached."""
    path = CACHE_DIR / kind / f"{cache_key(kind, key_parts)}.json"
    if path.exists() and not FRESH:
        STATS["hits"] += 1
        return json.loads(path.read_text(encoding="utf-8"))["value"]
    STATS["misses"] += 1
    value = with_retry(fn)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")  # write-then-rename so an interrupted run can't leave a half-written file
    tmp.write_text(json.dumps({"key_parts": key_parts, "value": value}, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return value
