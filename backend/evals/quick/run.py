#!/usr/bin/env python3
"""Quick, standalone evals of the meal-analysis pipeline as it is today.

It does not import or run the backend. It replays what the backend does:
  * prompts, schemas, model and reasoning effort come from snapshot.json
    (written by dump_snapshot.sh from the current source);
  * the request shapes, portion-to-grams rule, USDA query and macro scaling
    below are copies of internal/analysis (service.go, schema.go, utils.go, db.go).

Commands (each writes into runs/<label>/):
  e2e    <label> [repeats]   pass 1 -> pass 2 -> USDA for every case
  pass2  <label> [repeats]   pass 2 -> USDA on frozen components from the e2e run
  usda   <label>             resolve every distinct ingredient name seen, plus
                             the name groups in ../cases/usda-resolver.cases.json
  report <label>             print the numbers as Markdown

Needs: OPENAI_API_KEY (env or ../../.env), Ollama on :11435, the usda_db container.
"""
import collections, concurrent.futures as cf, datetime, json, os, re, statistics
import subprocess, sys, time, urllib.error, urllib.request, zoneinfo

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = json.load(open(os.path.join(HERE, "snapshot.json")))
CASES = json.load(open(os.path.join(HERE, "../cases/baseline-2026-11-17.cases.json")))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11435")
WORKERS = 6


def api_key():
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        for line in open(os.path.join(HERE, "../../.env")):
            if line.startswith("OPENAI_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"')
    return key


def post(url, body, headers=None, tries=4):
    data = json.dumps(body).encode()
    for attempt in range(tries):
        req = urllib.request.Request(url, data, {"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt == tries - 1:
                raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:300]}")
            time.sleep(2 ** attempt)


# ---- copies of pipeline behaviour -------------------------------------------

def context_prefix():  # utils.go buildContextPrefix
    c = CASES["context"]
    t = datetime.datetime.fromisoformat(c["capturedAt"].replace("Z", "+00:00"))
    t = t.astimezone(zoneinfo.ZoneInfo(c["timeZone"]))
    return ("CONTEXT METADATA:\n"
            f"- Geographic Country: {c['countryCode']}\n- User Locale: {c['locale']}\n"
            f"- Timezone: {c['timeZone']}\n- Capture Time: {t.isoformat()}\n")


def llm(stage, user_content, system=None):
    """One structured-output call, shaped like service.go / utils.go. `system` overrides the snapshot prompt."""
    start = time.time()
    res = post("https://api.openai.com/v1/chat/completions", {
        "model": SNAP["model"],
        "reasoning_effort": SNAP["reasoning_effort"],
        "messages": [{"role": "system", "content": system or SNAP[f"{stage}_prompt"]},
                     {"role": "user", "content": user_content}],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": f"{stage}_decomposition", "strict": True, "schema": SNAP[f"{stage}_schema"]}},
    }, {"Authorization": f"Bearer {api_key()}"})
    usage = res.get("usage", {})
    call = {"stage": stage, "ms": int((time.time() - start) * 1000),
            "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
            "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "finish_reason": res["choices"][0].get("finish_reason")}
    return json.loads(res["choices"][0]["message"]["content"]), call


def num(x):  # Go prints 2.0 as 2
    return int(x) if isinstance(x, float) and x.is_integer() else x


def go_component_json(comp):  # json.Marshal(ComponentDTO): struct field order, compact
    p = comp["portion"]
    ordered = {"name": comp["name"], "canonical_name": comp["canonical_name"],
               "preparation_method": comp["preparation_method"],
               "portion": {k: num(p.get(k)) for k in (
                   "kind", "value", "min_value", "max_value", "per_unit_grams",
                   "per_unit_min_grams", "per_unit_max_grams", "origin")}}
    return json.dumps(ordered, separators=(",", ":"), ensure_ascii=False)


def grams(p):  # schema.go PortionDTO.Grams
    if p["kind"] == "EXACT":
        unit = p.get("per_unit_grams") or 0
        lo = p.get("per_unit_min_grams") or 0
        hi = p.get("per_unit_max_grams") or 0
        lo, hi = (lo if lo > 0 else unit), (hi if hi > 0 else unit)
        return int(lo * p["value"]), int(unit * p["value"]), int(hi * p["value"])
    if p["kind"] == "PINCH":
        return 0, 0, 0
    val, lo, hi = int(p["value"]), int(p["min_value"]), int(p["max_value"])
    if lo == 0 or lo > val:
        lo = val
    if hi == 0 or hi < val:
        hi = val
    return lo, val, hi


def pass1(text):
    out, call = llm("pass1", [{"type": "text", "text": context_prefix()}, {"type": "text", "text": text}])
    if not out.get("components"):
        raise RuntimeError("pass 1 returned no components")
    return out, call


def pass2(comp):
    out, call = llm("pass2", context_prefix() + "\n\n" + go_component_json(comp))
    for ing in out["ingredients"]:
        if ing["portion"]["kind"] == "EXACT" and ing["portion"].get("per_unit_grams") is None:
            raise RuntimeError(f"portion_validation: {ing['name']}: EXACT portion requires per_unit_grams")
    return out["ingredients"], call


USDA_SQL = """
WITH base AS (
  SELECT 'base' AS src, fdc_id, data_type, description, kcal_per_100g, kcal_present,
         1 - (embedding <=> '{v}'::vector) AS similarity
  FROM usda_foods WHERE (data_type IS NULL OR data_type != 'branded_food') AND embedding IS NOT NULL
  ORDER BY embedding <=> '{v}'::vector ASC LIMIT 1),
branded AS (
  SELECT 'branded' AS src, fdc_id, data_type, description, kcal_per_100g, kcal_present,
         1 - (embedding <=> '{v}'::vector) AS similarity
  FROM usda_foods WHERE data_type = 'branded_food' AND embedding IS NOT NULL
  ORDER BY embedding <=> '{v}'::vector ASC LIMIT 1)
SELECT row_to_json(t) FROM (SELECT * FROM base UNION ALL SELECT * FROM branded) t;
"""
_usda_cache = {}


def resolve(names_types):
    """db.go searchUsda for many (canonical_name, type) pairs; cached."""
    todo = [nt for nt in dict.fromkeys(names_types) if nt not in _usda_cache]
    if todo:
        emb = post(OLLAMA + "/api/embed", {  # service.go enrichUsdaMacro query prefix
            "model": SNAP["embedding_model"],
            "input": ["task: search result | query: " + n for n, _ in todo]})["embeddings"]

        def one(i):
            vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
            out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                                 input=USDA_SQL.format(v=vec), capture_output=True, text=True, check=True).stdout
            rows = {r["src"]: r for r in map(json.loads, filter(None, out.splitlines()))}
            first, second = ("branded", "base") if todo[i][1] == "BRANDED" else ("base", "branded")
            return rows.get(first) or rows.get(second)

        with cf.ThreadPoolExecutor(WORKERS) as ex:
            for nt, row in zip(todo, ex.map(one, range(len(todo)))):
                _usda_cache[nt] = row
    return [_usda_cache[nt] for nt in names_types]


def enrich(ingredients):
    """utils.go ingredientCandidateToEnriched, calories only."""
    rows = resolve([(i["canonical_name"], i["ingredient_type"]) for i in ingredients])
    out = []
    for ing, row in zip(ingredients, rows):
        if row is None:
            raise RuntimeError(f"usda_no_match: {ing['canonical_name']}")
        g = grams(ing["portion"])
        out.append({"name": ing["name"], "canonical_name": ing["canonical_name"], "type": ing["ingredient_type"],
                    "kind": ing["portion"]["kind"], "grams": g, "fdc_id": row["fdc_id"],
                    "description": row["description"], "data_type": row["data_type"],
                    "similarity": round(row["similarity"], 3), "kcal_per_100g": row["kcal_per_100g"],
                    "kcal_present": row["kcal_present"],
                    "kcal": [round(row["kcal_per_100g"] * x / 100) for x in g]})
    return out


# ---- recording ----------------------------------------------------------------

def run_component(comp):
    ings, call = pass2(comp)
    en = enrich(ings)
    return {"component": comp, "ingredients": en, "call": call,
            "kcal": [sum(i["kcal"][k] for i in en) for k in range(3)]}


def run_e2e(case):
    start = time.time()
    rec = {"case": case["id"], "calls": []}
    try:
        p1, call = pass1(case["text"])
        rec["calls"].append(call)
        rec["pass1"] = p1
        t1 = time.time()
        with cf.ThreadPoolExecutor(10) as ex:  # one pass-2 call per component, in parallel
            comps = list(ex.map(run_component, p1["components"]))
        rec["pass2_wall_ms"] = int((time.time() - t1) * 1000)
        rec["components"] = comps
        rec["calls"] += [c["call"] for c in comps]
        rec["kcal"] = [sum(c["kcal"][k] for c in comps) for k in range(3)]
        rec["status"] = "ok"
    except Exception as e:  # recorded, never stops the session
        rec["status"], rec["error"] = "failed", str(e)
    rec["wall_ms"] = int((time.time() - start) * 1000)
    return rec


def record(path, jobs, fn):
    with cf.ThreadPoolExecutor(WORKERS) as ex, open(path, "w") as f:
        for n, rec in enumerate(ex.map(fn, jobs), 1):
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(f"  {n}/{len(jobs)} {rec.get('case')} {rec.get('status')} {rec.get('kcal', rec.get('error'))}", flush=True)


def load(path):
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def cmd_e2e(d, repeats):
    jobs = [c for _ in range(repeats) for c in CASES["cases"]]  # round-robin over cases
    record(os.path.join(d, "e2e.jsonl"), jobs, run_e2e)


def cmd_pass2(d, repeats):
    """Freeze the components of the first successful e2e run of each case, then repeat pass 2 on them."""
    frozen, seen = [], set()
    for r in load(os.path.join(d, "e2e.jsonl")):
        if r["status"] == "ok" and r["case"] not in seen:
            seen.add(r["case"])
            frozen += [{"case": r["case"], "idx": i, "component": c["component"]} for i, c in enumerate(r["components"])]
    json.dump(frozen, open(os.path.join(d, "pass2-frozen.json"), "w"), ensure_ascii=False, indent=1)

    def one(job):
        rec = {"case": f"{job['case']}#{job['idx']}"}
        try:
            rec.update(run_component(job["component"]), status="ok")
        except Exception as e:
            rec.update(status="failed", error=str(e), component=job["component"])
        return rec

    record(os.path.join(d, "pass2.jsonl"), [j for _ in range(repeats) for j in frozen], one)


def cmd_usda(d):
    seen = collections.Counter()
    for r in load(os.path.join(d, "e2e.jsonl")):
        for c in r.get("components", []):
            seen.update((i["canonical_name"], i["type"]) for i in c["ingredients"])
    for r in load(os.path.join(d, "pass2.jsonl")):
        seen.update((i["canonical_name"], i["type"]) for i in r.get("ingredients", []))
    names = sorted(seen)
    rows = resolve(names)
    out = {"names": [{"name": n, "type": t, "uses": seen[(n, t)], **row} for (n, t), row in zip(names, rows)]}
    groups = []
    for case in json.load(open(os.path.join(HERE, "../cases/usda-resolver.cases.json")))["cases"]:
        for g in case["groups"]:
            rs = resolve([(t, "BASE") for t in g["terms"]])
            groups.append({"case": case["id"], "terms": [
                {"term": t, "fdc_id": r["fdc_id"], "description": r["description"], "kcal_per_100g": r["kcal_per_100g"],
                 "kcal_present": r["kcal_present"], "similarity": round(r["similarity"], 3)} for t, r in zip(g["terms"], rs)]})
    out["groups"] = groups
    json.dump(out, open(os.path.join(d, "usda.json"), "w"), ensure_ascii=False, indent=1)
    print(f"  {len(names)} names, {len(groups)} groups")


# ---- report ---------------------------------------------------------------------

def words(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def has_alias(text, aliases):
    w = words(text)
    return any(a.split() == w[i:i + len(a.split())] for a in aliases for i in range(len(w)))


def spread(xs):
    xs = [x for x in xs if x is not None]
    if len(xs) < 2 or statistics.median(xs) == 0:
        return None
    return (max(xs) - min(xs)) / statistics.median(xs)


def pct(x):
    return "-" if x is None else f"{x * 100:.0f}%"


def vals(xs):
    return ", ".join(f"{k} x{v}" if v > 1 else str(k) for k, v in collections.Counter(xs).most_common())


def ing_key(name):
    return name.split(",")[0].strip().lower()


def cmd_report(d):
    e2e, p2, usda_path = load(os.path.join(d, "e2e.jsonl")), load(os.path.join(d, "pass2.jsonl")), os.path.join(d, "usda.json")
    P = print
    by_case = collections.defaultdict(list)
    for r in e2e:
        by_case[r["case"]].append(r)

    P("## E2E: calories per case\n")
    P("| Case | Input | OK | Nominal kcal per run | Median | Spread | Mean reported range | Reference | In band |")
    P("|---|---|---|---|---|---|---|---|---|")
    spreads = []
    for case in CASES["cases"]:
        runs = by_case[case["id"]]
        ok = [r for r in runs if r["status"] == "ok"]
        k = [r["kcal"][1] for r in ok]
        s = spread(k)
        spreads.append(s)
        width = statistics.mean([(r["kcal"][2] - r["kcal"][0]) / r["kcal"][1] for r in ok if r["kcal"][1]]) if ok else None
        ref = case.get("reference")
        band = f"{ref['min']}-{ref['max']}" if ref else "-"
        inb = f"{sum(ref['min'] <= x <= ref['max'] for x in k)}/{len(k)}" if ref else "-"
        P(f"| {case['id']} | {case['text']} | {len(ok)}/{len(runs)} | {', '.join(map(str, k))} | "
          f"{statistics.median(k) if k else '-'} | {pct(s)} | {pct(width)} | {band} | {inb} |")
    sp = [s for s in spreads if s is not None]
    if sp:
        P(f"\nSpread = (max - min) / median. Median spread {pct(statistics.median(sp))}, worst {pct(max(sp))}.\n")
    for r in e2e:
        if r["status"] != "ok":
            P(f"- FAILED {r['case']}: {r['error']}")

    P("\n## Pass 1: components across repeats\n")
    P("| Case | Component | Found | Kind | Count / grams value | Per-unit grams | Nominal grams | Grams spread | Origin | Canonical names |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for case in CASES["cases"]:
        ok = [r for r in by_case[case["id"]] if r["status"] == "ok"]
        for exp in case["expect"]:
            hits = []
            for r in ok:
                m = [c for c in r["pass1"]["components"] if has_alias(c["canonical_name"] + " " + c["name"], exp["aliases"])]
                if m:
                    hits.append(m[0])
            g = [grams(c["portion"])[1] for c in hits]
            P(f"| {case['id']} | {exp['key']} | {len(hits)}/{len(ok)} | {vals(c['portion']['kind'] for c in hits)} | "
              f"{vals(num(c['portion']['value']) for c in hits)} | {vals(num(c['portion'].get('per_unit_grams')) for c in hits)} | "
              f"{vals(g)} | {pct(spread(g))} | {vals(c['portion']['origin'] for c in hits)} | {vals(c['canonical_name'] for c in hits)} |")
        counts = [len(r["pass1"]["components"]) for r in ok]
        if len(set(counts)) > 1 or (counts and counts[0] != len(case["expect"])):
            P(f"| {case['id']} | (component count) | | | {vals(counts)} expected {len(case['expect'])} | | | | | "
              f"{vals(c['canonical_name'] for r in ok for c in r['pass1']['components'])} |")

    P("\n## Pass 2 on frozen components\n")
    P("Each row is one frozen pass-1 component, run repeatedly. Spread here is caused by pass 2 and USDA matching only.\n")
    P("| Component (frozen grams) | OK | Kcal per run | Kcal spread | Ingredient grams / component grams | Ingredient keys (presence; grams; distinct names; distinct rows) |")
    P("|---|---|---|---|---|---|")
    by_comp = collections.defaultdict(list)
    for r in p2:
        by_comp[r["case"]].append(r)
    p2_spreads = []
    for cid, runs in by_comp.items():
        ok = [r for r in runs if r["status"] == "ok"]
        comp = runs[0]["component"]
        cg = grams(comp["portion"])[1]
        k = [r["kcal"][1] for r in ok]
        p2_spreads.append(spread(k))
        ratios = [sum(i["grams"][1] for i in r["ingredients"]) / cg for r in ok if cg]
        keys = collections.defaultdict(list)
        for r in ok:
            for i in r["ingredients"]:
                keys[ing_key(i["canonical_name"])].append(i)
        parts = []
        for key, items in sorted(keys.items(), key=lambda kv: -sum(i["kcal"][1] for i in kv[1])):
            gs = sorted(i["grams"][1] for i in items)
            parts.append(f"{key} {len(items)}/{len(ok)}; {gs[0]}-{gs[-1]} g; "
                         f"{len({i['canonical_name'] for i in items})}n; {len({i['fdc_id'] for i in items})}r")
        P(f"| {cid} {comp['canonical_name']} ({cg} g) | {len(ok)}/{len(runs)} | {', '.join(map(str, k))} | {pct(spread(k))} | "
          f"{', '.join(f'{x:.2f}' for x in ratios)} | {'<br>'.join(parts)} |")
    sp = [s for s in p2_spreads if s is not None]
    if sp:
        P(f"\nMedian kcal spread {pct(statistics.median(sp))}, worst {pct(max(sp))}.")
    for r in p2:
        if r["status"] != "ok":
            P(f"- FAILED {r['case']}: {r['error']}")

    if os.path.exists(usda_path):
        u = json.load(open(usda_path))
        P("\n## USDA: every ingredient name the runs produced\n")
        P("| Canonical name from pass 2 | Type | Uses | Matched row | Data type | Similarity | kcal/100 g |")
        P("|---|---|---|---|---|---|---|")
        for n in sorted(u["names"], key=lambda x: (ing_key(x["name"]), x["name"])):
            flag = "" if n["kcal_present"] else " (no energy value)"
            P(f"| {n['name']} | {n['type']} | {n['uses']} | {n['fdc_id']} {n['description']} | {n['data_type']} | "
              f"{n['similarity']:.3f} | {n['kcal_per_100g']:.0f}{flag} |")
        by_key = collections.defaultdict(list)
        for n in u["names"]:
            by_key[ing_key(n["name"])].append(n)
        drift = {k: v for k, v in by_key.items() if len({n["fdc_id"] for n in v}) > 1}
        P(f"\n{len(u['names'])} distinct names, {len(by_key)} ingredient keys (text before the first comma). "
          f"{len(drift)} keys resolve to more than one row:\n")
        P("| Ingredient key | Names | Rows | kcal/100 g range |")
        P("|---|---|---|---|")
        for k, v in sorted(drift.items(), key=lambda kv: -(max(n["kcal_per_100g"] for n in kv[1]) - min(n["kcal_per_100g"] for n in kv[1]))):
            ks = [n["kcal_per_100g"] for n in v]
            P(f"| {k} | {len(v)} | {len({n['fdc_id'] for n in v})} | {min(ks):.0f}-{max(ks):.0f} |")
        zero = [n for n in u["names"] if not n["kcal_present"]]
        P(f"\nNames matched to a row with no energy value: {len(zero)}" + "".join(f"\n- {n['name']} -> {n['description']}" for n in zero))
        same = sum(len({t["fdc_id"] for t in g["terms"]}) == 1 for g in u["groups"])
        P(f"\nResolver name groups (usda-resolver.cases.json): {same}/{len(u['groups'])} groups resolve every term to the same row.")
        zg = sum(any(not t["kcal_present"] for t in g["terms"]) for g in u["groups"])
        P(f"Groups with at least one term on a row with no energy value: {zg}.")

    P("\n## Timing and tokens\n")
    P("| Stage | Calls | Median ms | p90 ms | Median prompt tokens | Median completion tokens | Reasoning tokens (max) | Finish reasons |")
    P("|---|---|---|---|---|---|---|---|")
    calls = [c for r in e2e for c in r["calls"]] + [r["call"] for r in p2 if "call" in r]
    for stage in ("pass1", "pass2"):
        cs = [c for c in calls if c["stage"] == stage]
        if cs:
            ms = sorted(c["ms"] for c in cs)
            P(f"| {stage} | {len(cs)} | {statistics.median(ms):.0f} | {ms[int(len(ms) * 0.9)]} | "
              f"{statistics.median(c['prompt_tokens'] for c in cs):.0f} | {statistics.median(c['completion_tokens'] for c in cs):.0f} | "
              f"{max(c['reasoning_tokens'] or 0 for c in cs)} | {vals(c['finish_reason'] for c in cs)} |")
    walls = sorted(r["wall_ms"] for r in e2e if r["status"] == "ok")
    if walls:
        P(f"\nE2E wall time (run {WORKERS} at a time, so indicative only): median {statistics.median(walls) / 1000:.1f} s, max {walls[-1] / 1000:.1f} s.")


if __name__ == "__main__":
    cmd, label = sys.argv[1], sys.argv[2]
    d = os.path.join(HERE, "runs", label)
    os.makedirs(d, exist_ok=True)
    repeats = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    {"e2e": lambda: cmd_e2e(d, repeats), "pass2": lambda: cmd_pass2(d, repeats),
     "usda": lambda: cmd_usda(d), "report": lambda: cmd_report(d)}[cmd]()
