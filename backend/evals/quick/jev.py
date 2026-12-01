"""Minimal client for TypeSafe's Jev (System One) API, for eval scripts only.

POST https://api.typesafe.ai/v1/systemone with a pinned model (JEV_MODEL, default jev-1.14.0).
The key comes from TYPESAFE_API_KEY, or a file named by TYPESAFE_API_KEY_FILE; it is never printed
or written to run output. Connections are kept alive per thread, so only the first call pays TLS.
"""
import http.client, json, os, threading, time

HOST = "api.typesafe.ai"
PATH = "/v1/systemone"
MODEL = os.environ.get("JEV_MODEL", "jev-1.14.0")
_local = threading.local()


def _key():
    key = os.environ.get("TYPESAFE_API_KEY")
    if not key and os.environ.get("TYPESAFE_API_KEY_FILE"):
        key = open(os.environ["TYPESAFE_API_KEY_FILE"]).read().strip()
    if not key:
        raise SystemExit("Set TYPESAFE_API_KEY or TYPESAFE_API_KEY_FILE.")
    return key


def _conn(fresh):
    c = getattr(_local, "conn", None)
    if fresh or c is None:
        if c is not None:
            c.close()
        c = http.client.HTTPSConnection(HOST, timeout=120)
        _local.conn = c
    return c


def ask(state, questions, fresh=False, tries=6):
    """One request. Returns the response dict plus `_ms` (wall time of the HTTP exchange)."""
    body = json.dumps({"model": MODEL, "state": state, "questions": questions}, ensure_ascii=False).encode()
    headers = {"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"}
    for attempt in range(tries):
        c = _conn(fresh and attempt == 0)
        start = time.perf_counter()
        try:
            c.request("POST", PATH, body, headers)
            r = c.getresponse()
            data = r.read()
        except (http.client.HTTPException, OSError):
            _local.conn = None
            if attempt == tries - 1:
                raise
            time.sleep(2 ** attempt)
            continue
        ms = (time.perf_counter() - start) * 1000
        if r.status == 200:
            out = json.loads(data)
            out["_ms"] = round(ms, 1)
            return out
        if r.status in (429, 500, 502, 503, 504, 529) and attempt < tries - 1:
            wait = r.getheader("retry-after")
            time.sleep(float(wait) if wait else 2 ** attempt)
            continue
        raise RuntimeError(f"Jev HTTP {r.status}: {data[:400].decode(errors='replace')}")


def tokens(obj):
    """Rough token estimate for batching (about 3.5 characters per token)."""
    return len(json.dumps(obj, ensure_ascii=False)) / 3.5


def ask_many(state, questions, budget=30000):
    """Split a question map into requests under `budget` estimated tokens; returns (answers, [ms per request])."""
    answers, timings, batch, size = {}, [], {}, tokens(state)
    for qid, q in questions.items():
        t = tokens(q)
        if batch and size + t > budget:
            out = ask(state, batch)
            answers.update(out["answers"]); timings.append(out["_ms"])
            batch, size = {}, tokens(state)
        batch[qid] = q
        size += t
    if batch:
        out = ask(state, batch)
        answers.update(out["answers"]); timings.append(out["_ms"])
    return answers, timings
