#!/usr/bin/env python3
"""Jev evals on recorded golden runs: Jev calls only, no OpenAI calls. See ../records/2026-12-01-jev-evals.md.

Commands (raw Jev answers go to runs/2026-12-01-jev/<command>.jsonl or .json, so analysis can be redone offline):
  latency      round-trip time (new vs reused connection, 1 to 200 questions) and repeat consistency
  candidates   build USDA candidate shortlists for every ingredient name in the recorded runs (no Jev)
  rerank       USDA row choice by Jev across state, option-text and none-handling variants
  quantity     gram estimates by Jev across scale, question-type, input and country variants
  dish         USDA Survey dish row choice for pass-1 components (the skip-pass-2 path)
  portions     second round: count x USDA portion for the picked dish row
  decisions    other closed decisions: stated amount, optional ingredients, fat level, branded, counts, meal type
  direct       calories estimated directly by Jev, per meal and per expected component (no USDA)
  rerank2      follow-up row-display variants: data source only, and no branded rows for BASE names
  branded      branded or generic, asked with the user's meal text

Needs TYPESAFE_API_KEY or TYPESAFE_API_KEY_FILE (never printed), Ollama on :11435 and the usda_db container.
"""
import collections, concurrent.futures as cf, json, math, os, re, statistics, subprocess, sys, time

import golden, jev, run

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "runs", "2026-12-01-jev")
RUNS = ["2026-11-30-golden-baseline", "2026-12-01-p2-snapshot", "2026-12-01-p2-served",
        "2026-12-01-e2e-snapshot", "2026-12-01-e2e-served"]
E2E_RUNS = ["2026-11-30-golden-baseline", "2026-12-01-e2e-snapshot", "2026-12-01-e2e-served"]
PAR = 4  # parallel Jev requests


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as f:
        if name.endswith(".jsonl"):
            for rec in obj:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        else:
            json.dump(obj, f, ensure_ascii=False, indent=1)


def load(name):
    p = os.path.join(OUT, name)
    if name.endswith(".jsonl"):
        return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
    return json.load(open(p)) if os.path.exists(p) else None


def country(case_id):
    return golden.context_of(golden.CASES[case_id])["countryCode"]


# ---- latency and repeat consistency ---------------------------------------------------------

GRAMS31 = [1, 2, 3, 4, 5, 7, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400,
           500, 600, 750, 1000, 1250, 1500]


def cmd_latency():
    res = {}
    noul = {"q": {"type": "noul", "instructions": "Does the meal include rice?"}}
    state = {"meal": "3 roti, dal, chawal, bhindi sabzi and raita", "country": "IN"}
    res["new_connection_ms"] = [jev.ask(state, noul, fresh=True)["_ms"] for _ in range(5)]
    jev.ask(state, noul)  # warm up
    res["reused_connection_ms"] = [jev.ask(state, noul)["_ms"] for _ in range(10)]
    foods = ["rice", "roti", "dal", "okra", "yogurt", "paneer", "chicken", "egg", "potato", "onion"]
    for n in (10, 50, 200):
        qs = {f"q{i}": {"type": "noul", "instructions": f"Does the meal include {foods[i % 10]}? (check {i})"}
              for i in range(n)}
        res[f"{n}_questions_ms"] = [jev.ask(state, qs)["_ms"] for _ in range(3)]
    grams = {"type": "choice", "instructions": "How many grams of dal, as served, did the user most likely eat?",
             "criteria": {f"{g} g": None for g in GRAMS31}}
    res["choice31_x1_ms"] = [jev.ask(state, {"q": grams})["_ms"] for _ in range(3)]
    res["choice31_x40_ms"] = [jev.ask(state, {f"q{i}": grams for i in range(40)})["_ms"] for _ in range(3)]
    # repeat consistency: the same request five times, and the same question 40 times inside one request
    reps = [jev.ask(state, {"q": grams})["answers"]["q"]["probabilities"] for _ in range(5)]
    res["repeat_identical_across_requests"] = all(r == reps[0] for r in reps)
    res["repeat_max_abs_diff"] = max(abs(r[k] - reps[0][k]) for r in reps for k in r)
    inside = jev.ask(state, {f"q{i}": grams for i in range(40)})["answers"]
    res["repeat_identical_within_request"] = all(a["probabilities"] == inside["q0"]["probabilities"] for a in inside.values())
    res["example_probabilities"] = {k: v for k, v in reps[0].items() if v}
    save("latency.json", res)
    for k, v in res.items():
        if isinstance(v, list):
            print(f"{k}: median {statistics.median(v):.0f} ms (min {min(v):.0f}, max {max(v):.0f})")
        else:
            print(f"{k}: {v}")



# ---- USDA candidates -------------------------------------------------------------------------

def occurrences(runs=RUNS):
    """Every ingredient occurrence in the recorded runs, with its case and component."""
    occ = []
    for rl in runs:
        for f in ("e2e.jsonl", "pass2.jsonl"):
            for ri, r in enumerate(run.load(os.path.join(HERE, "runs", rl, f))):
                if r.get("status") != "ok":
                    continue
                comps = r["components"] if "components" in r else [r]
                for ci, c in enumerate(comps):
                    for ii, i in enumerate(c["ingredients"]):
                        occ.append({"run": rl, "file": f, "rec": ri, "comp": ci, "ing": ii, "case": r["case"],
                                    "component": c["component"]["canonical_name"], "component_name": c["component"]["name"],
                                    "name": i["name"], "canonical": i["canonical_name"], "type": i["type"],
                                    "pipeline_fdc": i["fdc_id"], "pipeline_desc": i["description"],
                                    "pipeline_kcal": i["kcal_per_100g"]})
    return occ


def psql(sql):
    out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                         input=sql, capture_output=True, text=True, check=True).stdout
    return [json.loads(l) for l in out.splitlines() if l.startswith("{")]


def norm(s):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


ROW = "fdc_id, data_type, description, kcal_per_100g"
CAND_SQL = """SET enable_indexscan = off; SET enable_bitmapscan = off;
SELECT row_to_json(t) FROM (SELECT 'embedding' AS via, {row}, 1 - (embedding <=> '{v}'::vector) AS sim FROM usda_foods
 WHERE (data_type IS NULL OR data_type <> 'branded_food') AND embedding IS NOT NULL
 ORDER BY embedding <=> '{v}'::vector LIMIT 15) t;
SET enable_indexscan = on; SET enable_bitmapscan = on; SET hnsw.ef_search = 200;
SELECT row_to_json(t) FROM (SELECT 'branded' AS via, {row}, 1 - (embedding <=> '{v}'::vector) AS sim FROM usda_foods
 WHERE data_type = 'branded_food' AND embedding IS NOT NULL ORDER BY embedding <=> '{v}'::vector LIMIT 5) t;
{lex}"""
LEX_SQL = """SELECT row_to_json(t) FROM (SELECT 'lexical' AS via, {row}, word_similarity('{q}', normalized_name) AS sim
 FROM usda_foods WHERE (data_type IS NULL OR data_type <> 'branded_food') AND '{q}' <% normalized_name
 ORDER BY word_similarity('{q}', normalized_name) DESC, length(description) LIMIT 3) t;"""


def lexical_terms(canonical):
    segs = [norm(s) for s in canonical.split(",") if norm(s)]
    terms = []
    if segs:
        terms.append(segs[0])
    if len(segs) > 1:
        terms.append(segs[0] + " " + segs[1])
    return [t.replace("'", "''") for t in dict.fromkeys(terms)]


def cmd_candidates():
    occ = occurrences()
    names = sorted({(o["canonical"], o["type"]) for o in occ})
    canon = sorted({n for n, _ in names})
    emb = []
    for i in range(0, len(canon), 100):
        emb += run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                                   "input": ["task: search result | query: " + n for n in canon[i:i + 100]]})["embeddings"]
    pipeline = collections.defaultdict(dict)
    for o in occ:
        pipeline[o["canonical"]][o["pipeline_fdc"]] = {"via": "pipeline", "fdc_id": o["pipeline_fdc"], "description": o["pipeline_desc"],
                                                       "kcal_per_100g": o["pipeline_kcal"], "data_type": None, "sim": None}

    def one(i):
        vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
        lex = "\n".join(LEX_SQL.format(row=ROW, q=t) for t in lexical_terms(canon[i]))
        rows = psql(CAND_SQL.format(row=ROW, v=vec, lex=lex))
        seen, out = set(), []
        for r in rows + list(pipeline[canon[i]].values()):
            if r["fdc_id"] not in seen:
                seen.add(r["fdc_id"])
                out.append(r)
        return out

    with cf.ThreadPoolExecutor(6) as ex:
        cands = dict(zip(canon, ex.map(one, range(len(canon)))))
    uses = collections.Counter(o["canonical"] for o in occ)
    save("candidates.json", {"names": [{"canonical": n, "uses": uses[n], "candidates": cands[n]} for n in canon]})
    sizes = [len(c) for c in cands.values()]
    print(f"{len(occ)} occurrences, {len(canon)} canonical names; shortlist size median {statistics.median(sizes):.0f} "
          f"(min {min(sizes)}, max {max(sizes)})")


# ---- reranking ---------------------------------------------------------------------------------

COUNTRY_NAMES = {"IN": "India", "US": "United States", "GB": "United Kingdom", "KR": "South Korea", "MX": "Mexico",
                 "IT": "Italy", "NG": "Nigeria"}
DT = {"survey_food": "USDA Survey food", "sr_legacy_food": "USDA SR Legacy food",
      "foundation_food": "USDA Foundation food", "branded_food": "branded product"}
NONE = "None of these"
RERANK_VARIANTS = ["name-desc", "name-kcal", "country-desc", "country-kcal", "meal-desc", "meal-kcal", "meal-desc-gate"]


def options(cands, kcal, none=True):
    """Choice criteria in alphabetical order (neutral to search rank), and option key -> fdc_id.
    kcal: True (data source and kcal), "type" (data source only) or False (description only)."""
    crit, fdc = {}, {}
    for r in sorted(cands, key=lambda r: r["description"].lower()):
        k, base, n = r["description"].strip(), r["description"].strip(), 2
        while k in crit:
            k, n = f"{base} ({n})", n + 1
        if kcal == "type":
            crit[k] = DT.get(r.get("data_type"), "USDA food")
        else:
            crit[k] = f"{DT.get(r.get('data_type'), 'USDA food')}, {r['kcal_per_100g']:.0f} kcal per 100 g" if kcal else None
        fdc[k] = r["fdc_id"]
    if none:
        crit[NONE] = "No listed food is the same food in the same form and cooking state"
        fdc[NONE] = None
    return crit, fdc


def rerank_jobs(occ, cands, rep):
    jobs = []  # (state, qid, question, meta)
    seen = set()
    for o in occ:
        cs = cands[o["canonical"]]
        cc = country(o["case"])
        ing = f'the ingredient "{o["canonical"]}" (shown to the user as "{o["name"]}")'
        for v in RERANK_VARIANTS:
            scope, opt = v.split("-")[0], v.split("-")[1]
            if scope == "name":
                key = (v, o["canonical"], o["type"])
                state = {"task": "Match a food ingredient to a USDA FoodData Central food."}
                where = ""
            elif scope == "country":
                key = (v, o["canonical"], o["type"], cc)
                state = {"task": "Match a food ingredient to a USDA FoodData Central food.", "country": COUNTRY_NAMES.get(cc, cc)}
                where = ""
            else:
                key = (v, o["canonical"], o["type"], o["case"], o["component_name"])
                state = {"meal": golden.CASES[o["case"]]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
                where = f' in the dish "{o["component_name"]}"'
            if key in seen:
                continue
            seen.add(key)
            gate = v.endswith("gate")
            crit, fdc = options(cs, opt == "kcal", none=not gate)
            q = {"type": "choice", "criteria": crit,
                 "instructions": f"Which USDA food is the same food as {ing}{where}, in the same form and cooking state "
                                 f"as it is eaten?" + ("" if gate else f' Pick "{NONE}" if no listed food is the same food.')}
            meta = {"variant": v, "rep": rep, "key": list(key[1:]), "fdc": fdc}
            jobs.append((state, f"{len(jobs)}", q, meta))
            if gate:
                listing = "; ".join(k for k in crit)
                jobs.append((state, f"{len(jobs)}", {"type": "noul", "instructions":
                             f"Is at least one of these USDA foods the same food as {ing}{where}, in the same form and "
                             f"cooking state as it is eaten? Foods: {listing}"}, {**meta, "noul": True}))
    return jobs


def run_jobs(jobs):
    """Group jobs by state, ask each group in batches, return answers aligned with jobs and request timings."""
    groups = collections.defaultdict(list)
    for j in jobs:
        groups[json.dumps(j[0], sort_keys=True)].append(j)
    results, timings = {}, []

    def one(item):
        state_s, js = item
        answers, ms = jev.ask_many(json.loads(state_s), {qid: q for _, qid, q, _ in js})
        return answers, ms

    with cf.ThreadPoolExecutor(PAR) as ex:
        for answers, ms in ex.map(one, groups.items()):
            results.update(answers)
            timings += ms
    return [results[qid] for _, qid, _, _ in jobs], timings


def cmd_rerank(reps=3):
    occ = occurrences()
    cands = {n["canonical"]: n["candidates"] for n in load("candidates.json")["names"]}
    out, all_ms = [], []
    for rep in range(reps):
        jobs = rerank_jobs(occ, cands, rep)
        t0 = time.time()
        answers, ms = run_jobs(jobs)
        all_ms += ms
        for (_, _, q, meta), a in zip(jobs, answers):
            rec = {k: v for k, v in meta.items() if k != "fdc"}
            if meta.get("noul"):
                rec["noul"] = a["noul"]
            else:
                rec["probs"] = {str(meta["fdc"][k]): p for k, p in a["probabilities"].items() if p}
                rec["choice"] = meta["fdc"][a["choice"]]
                rec["confidence"] = a["confidence"]
            out.append(rec)
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests, {time.time() - t0:.0f} s", flush=True)
    save("rerank.jsonl", out)
    print(f"request ms: median {statistics.median(all_ms):.0f}, p90 {sorted(all_ms)[int(len(all_ms) * 0.9)]:.0f}")


# ---- quantity ------------------------------------------------------------------------------------

USER_GRAMS = [1, 2, 5, 8, 10, 20, 30, 40, 50, 75, 100, 120, 150, 200, 250, 300, 400, 500, 750, 1000, 1500]  # the user's list, extended
SCORE10 = [("a pinch or a few drops (under 3 g)", 2), ("a teaspoon or a small piece (3 to 10 g)", 5.5),
           ("a tablespoon or a few bites (10 to 30 g)", 17), ("a small side portion (30 to 75 g)", 47),
           ("a small serving (75 to 150 g)", 106), ("a regular serving, like a bowl or a plate portion (150 to 250 g)", 194),
           ("a large serving (250 to 400 g)", 316), ("a very large serving (400 to 600 g)", 490),
           ("a sharing-size amount (600 to 1000 g)", 775), ("more than 1 kg", 1250)]
STATED_GRAMS = {("ctrl-rice-grams", "rice"): 150, ("it-carbonara-grams", "carbonara"): 200}
QUANTITY_VARIANTS = ["c31-user", "c31-llm", "userlist-user", "score10-user", "c31-user-nocountry", "c31-key", "c31-user-total"]


def e2e_items():
    """Expected items found in each recorded e2e pass-1 output: (case, exp, run label, run, component)."""
    items = []
    for rl in E2E_RUNS:
        by_case = collections.defaultdict(list)
        for r in run.load(os.path.join(HERE, "runs", rl, "e2e.jsonl")):
            if r["status"] == "ok":
                by_case[r["case"]].append(r)
        for cid, rs in by_case.items():
            case = golden.CASES[cid]
            found = golden.match_expected(case, rs)
            for exp in case["expect"]:
                for r, i in found[exp["key"]]:
                    items.append((cid, exp, rl, r, r["pass1"]["components"][i]))
    return items


def grams_question(scale, text):
    if scale == "score10":
        return {"type": "score", "instructions": text, "criteria": [d for d, _ in SCORE10]}
    vals = GRAMS31 if scale == "c31" else USER_GRAMS
    return {"type": "choice", "instructions": text, "criteria": {f"{g} g": None for g in vals}}


def quantity_jobs(rep):
    jobs, seen = [], set()
    for cid, exp, rl, r, comp in e2e_items():
        case, cc = golden.CASES[cid], country(cid)
        count = exp.get("count")
        p1 = r["pass1"]
        for v in QUANTITY_VARIANTS:
            if v == "c31-user-total" and not count:
                continue
            scale = v.split("-")[0]
            if v == "c31-llm":
                state = {"meal": p1["name"], "quantity": p1["quantity"], "country": COUNTRY_NAMES.get(cc, cc)}
                item = comp["canonical_name"]
            else:
                state = {"meal": case["text"]}
                if v != "c31-user-nocountry":
                    state["country"] = COUNTRY_NAMES.get(cc, cc)
                item = exp["aliases"][0] if v == "c31-key" else comp["name"]
            if count and v != "c31-user-total":
                text = (f'The user ate {count} x "{item}". How many grams does one of them weigh, as served '
                        f'(cooked, including any filling, sauce or water it is served with)?')
                per = "unit"
            else:
                text = (f'How many grams of "{item}" did the user eat in total, weighed as served '
                        f'(cooked, including any water or sauce it is served with)?')
                per = "total"
            key = (v, json.dumps(state, sort_keys=True), text)
            meta = {"variant": v, "rep": rep, "case": cid, "item": exp["key"], "run": rl, "per": per, "count": count,
                    "pass1_grams": run.grams(comp["portion"])[1], "pass1_name": comp["name"]}
            if key in seen:  # identical question (the c31-key variant): record it for this occurrence without a new call
                jobs.append((None, key, None, meta))
                continue
            seen.add(key)
            jobs.append((state, key, grams_question(scale, text), meta))
    return jobs


def expected_grams(answer, scale):
    if scale == "score10":
        return sum(p * SCORE10[int(k)][1] for k, p in answer["probabilities"].items())
    return sum(p * float(k.split()[0]) for k, p in answer["probabilities"].items())


def cmd_quantity(reps=3):
    out = []
    for rep in range(reps):
        jobs = quantity_jobs(rep)
        real = [(s, f"q{n}", q, m) for n, (s, k, q, m) in enumerate(jobs) if s is not None]
        qid_of = {}
        for n, (s, k, q, m) in enumerate(jobs):
            if s is not None:
                qid_of[k] = f"q{n}"
        answers, ms = run_jobs(real)
        by_qid = {qid: a for (_, qid, _, _), a in zip(real, answers)}
        for s, k, q, m in jobs:
            a = by_qid[qid_of[k]]
            scale = m["variant"].split("-")[0]
            out.append({**m, "probs": a["probabilities"], "ev_grams": round(expected_grams(a, scale), 1),
                        "top": a.get("choice", a.get("score")), "confidence": a.get("confidence")})
        print(f"rep {rep}: {len(real)} questions ({len(jobs)} item answers) in {len(ms)} requests", flush=True)
    save("quantity.jsonl", out)


# ---- dish rows (skip pass 2) -----------------------------------------------------------------------

DISH_SQL = """SET enable_indexscan = off; SET enable_bitmapscan = off;
SELECT row_to_json(t) FROM (SELECT 'embedding' AS via, {row}, 1 - (embedding <=> '{v}'::vector) AS sim FROM usda_foods
 WHERE data_type = 'survey_food' AND embedding IS NOT NULL ORDER BY embedding <=> '{v}'::vector LIMIT 15) t;
{lex}"""
DISH_LEX = """SELECT row_to_json(t) FROM (SELECT 'lexical' AS via, {row}, word_similarity('{q}', normalized_name) AS sim
 FROM usda_foods WHERE data_type = 'survey_food' AND '{q}' <% normalized_name
 ORDER BY word_similarity('{q}', normalized_name) DESC, length(description) LIMIT 4) t;"""
DISH_VARIANTS = ["meal-desc", "meal-kcal", "meal-desc-gate", "name-desc"]


def e2e_components():
    out = []
    for rl in E2E_RUNS:
        for ri, r in enumerate(run.load(os.path.join(HERE, "runs", rl, "e2e.jsonl"))):
            if r["status"] == "ok":
                for ci, c in enumerate(r["components"]):
                    out.append({"run": rl, "rec": ri, "comp": ci, "case": r["case"], "name": c["component"]["name"],
                                "canonical": c["component"]["canonical_name"], "portion": c["component"]["portion"]})
    return out


def dish_candidates(comps):
    keys = sorted({(c["canonical"], c["name"]) for c in comps})
    emb = []
    for i in range(0, len(keys), 100):
        emb += run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                                   "input": ["task: search result | query: " + k[0] for k in keys[i:i + 100]]})["embeddings"]

    def one(i):
        vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
        terms = lexical_terms(keys[i][0]) + [norm(keys[i][1].split(",")[0]).replace("'", "''")]
        lex = "\n".join(DISH_LEX.format(row=ROW, q=t) for t in dict.fromkeys(t for t in terms if t))
        seen, out = set(), []
        for r in psql(DISH_SQL.format(row=ROW, v=vec, lex=lex)):
            if r["fdc_id"] not in seen:
                seen.add(r["fdc_id"])
                out.append(r)
        return out

    with cf.ThreadPoolExecutor(6) as ex:
        return {f"{k[0]}|{k[1]}": v for k, v in zip(keys, ex.map(one, range(len(keys))))}


def cmd_dish(reps=3):
    comps = e2e_components()
    cands = load("dish_candidates.json")
    if cands is None:
        cands = dish_candidates(comps)
        save("dish_candidates.json", cands)
    out = []
    for rep in range(reps):
        jobs, seen = [], set()
        for c in comps:
            cs, cc = cands[f'{c["canonical"]}|{c["name"]}'], country(c["case"])
            for v in DISH_VARIANTS:
                gate, kcal = v.endswith("gate"), "kcal" in v
                if v.startswith("meal"):
                    state = {"meal": golden.CASES[c["case"]]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
                    what = f'the dish "{c["name"]}" ({c["canonical"]}) as the user ate it, including any changes the user described'
                else:
                    state = {"task": "Match a dish to a USDA Survey food."}
                    what = f'the dish "{c["canonical"]}"'
                key = (v, json.dumps(state, sort_keys=True), what)
                if key in seen:
                    continue
                seen.add(key)
                crit, fdc = options(cs, kcal, none=not gate)
                q = {"type": "choice", "criteria": crit, "instructions": f"Which USDA Survey food is the same dish as {what}?"
                     + ("" if gate else f' Pick "{NONE}" if no listed food is the same dish.')}
                meta = {"variant": v, "rep": rep, "case": c["case"], "name": c["name"], "canonical": c["canonical"], "fdc": fdc}
                jobs.append((state, f"{len(jobs)}", q, meta))
                if gate:
                    listing = "; ".join(crit)
                    jobs.append((state, f"{len(jobs)}", {"type": "noul", "instructions":
                                 f"Is at least one of these USDA Survey foods the same dish as {what}? Foods: {listing}"},
                                 {**meta, "noul": True}))
        answers, ms = run_jobs(jobs)
        for (_, _, q, meta), a in zip(jobs, answers):
            rec = {k: v for k, v in meta.items() if k != "fdc"}
            if meta.get("noul"):
                rec["noul"] = a["noul"]
            else:
                rec["probs"] = {str(meta["fdc"][k]): p for k, p in a["probabilities"].items() if p}
                rec["choice"] = meta["fdc"][a["choice"]]
                rec["confidence"] = a["confidence"]
            out.append(rec)
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("dish.jsonl", out)


# ---- portions: second round after the dish row is picked ----------------------------------------------

MULTS = [0.5, 1, 1.5, 2, 3, 4]
SKIP_PORTION = re.compile(r"surface inch|cubic inch|linear inch|^1 oz|fl oz", re.I)


def survey_portions():
    import zipfile
    z = zipfile.ZipFile(os.path.join(HERE, "../../raw_data/FoodData_Central_survey_food_json_2024-10-31.zip"))
    foods = json.load(z.open(z.namelist()[0]))["SurveyFoods"]
    return {f["fdcId"]: [(p.get("portionDescription") or "", p["gramWeight"]) for p in f.get("foodPortions", [])] for f in foods}


def portion_options(portions):
    crit, grams = {}, {}
    for desc, g in portions:
        if SKIP_PORTION.search(desc) or g <= 0:
            continue
        label = "typical serving, amount not specified" if desc.lower().startswith("quantity not specified") else desc
        for m in MULTS:
            k = f"{m:g} x {label} ({g:g} g each)"
            if k not in crit:
                crit[k], grams[k] = None, m * g
    order = sorted(crit, key=lambda k: grams[k])
    return {k: None for k in order}, grams


def cmd_portions(reps=3):
    picks = {}  # first-repeat meal-desc pick per (case, name)
    for r in load("dish.jsonl"):
        if r["variant"] == "meal-desc" and r["rep"] == 0 and not r.get("noul") and r["choice"]:
            picks[(r["case"], r["name"])] = r["choice"]
    allp = survey_portions()
    used = {fdc: allp.get(fdc, []) for fdc in set(picks.values())}
    save("portions_used.json", {str(k): v for k, v in used.items()})
    out = []
    for rep in range(reps):
        jobs = []
        for (cid, name), fdc in sorted(picks.items()):
            crit, grams = portion_options(used[fdc])
            if not crit:
                continue
            cc = country(cid)
            state = {"meal": golden.CASES[cid]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            q = {"type": "choice", "criteria": crit, "instructions":
                 f'How much "{name}" did the user eat? Pick the count and USDA portion that matches best.'}
            jobs.append((state, f"{len(jobs)}", q, {"rep": rep, "case": cid, "name": name, "fdc": fdc, "grams": grams}))
        answers, ms = run_jobs(jobs)
        for (_, _, _, m), a in zip(jobs, answers):
            ev = sum(p * m["grams"][k] for k, p in a["probabilities"].items())
            out.append({"rep": rep, "case": m["case"], "name": m["name"], "fdc": m["fdc"], "choice": a["choice"],
                        "choice_grams": m["grams"][a["choice"]], "ev_grams": round(ev, 1), "confidence": a["confidence"]})
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("portions.jsonl", out)


# ---- other closed decisions ------------------------------------------------------------------------------

# Whether the input states the amount: a weight, a measure, or a count of pieces or packets. Vague containers
# (bowl, plate) and implied singulars are ambiguous and left out of the accuracy count.
STATED = {("ctrl-banana", "banana"): True, ("ctrl-rice-grams", "rice"): True, ("in-thali-unstated", "roti"): True,
          ("in-idli-misspelled", "idli"): True, ("in-butter-chicken-addition", "naan"): True,
          ("kr-ramyun-branded", "ramyun"): True, ("kr-ramyun-branded", "egg"): True, ("mx-tacos-prep", "taco"): True,
          ("it-carbonara-grams", "carbonara"): True}
FAT_LEVELS = ["none", "a little added fat (about a teaspoon of oil, ghee or butter per serving)",
              "a moderate amount (about a tablespoon per serving)", "a lot (two tablespoons or more per serving)"]
FATS = ("oil", "ghee", "butter", "lard", "fat")


def cmd_decisions(reps=3):
    items = e2e_items()
    comps = e2e_components()
    # optional ingredients: keys present in some but not all pass-2 runs of the same frozen component
    presence = collections.defaultdict(lambda: collections.Counter())
    nruns, fatg = collections.Counter(), collections.defaultdict(list)
    comp_name = {}
    for rl in ("2026-12-01-p2-snapshot", "2026-12-01-p2-served"):
        for r in run.load(os.path.join(HERE, "runs", rl, "pass2.jsonl")):
            if r["status"] != "ok":
                continue
            k = (rl, r["case"], r["idx"])
            nruns[k] += 1
            comp_name[k] = r["component"]["name"]
            keys = {run.ing_key(i["canonical_name"]) for i in r["ingredients"]}
            presence[k].update(keys)
            fatg[k].append(sum(i["grams"][1] for i in r["ingredients"] if any(f in i["canonical_name"].lower() for f in FATS)))
    optional = [(k, ing, presence[k][ing] / nruns[k]) for k in presence for ing in presence[k]
                if 0 < presence[k][ing] < nruns[k]]
    out = []
    for rep in range(reps):
        jobs = []
        for cid, exp, rl, r, comp in items:
            cc = country(cid)
            state = {"meal": golden.CASES[cid]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            jobs.append((state, f"{len(jobs)}", {"type": "noul", "instructions":
                         f'Did the user state how much "{comp["name"]}" they ate, as a weight, a measure, or a number of pieces or packets?'},
                         {"kind": "stated", "case": cid, "item": exp["key"], "run": rl,
                          "pass1_origin": comp["portion"]["origin"]}))
        for (rl, cid, idx), ing, rate in optional:
            cc = country(cid)
            state = {"meal": golden.CASES[cid]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            jobs.append((state, f"{len(jobs)}", {"type": "noul", "instructions":
                         f'Does the "{comp_name[(rl, cid, idx)]}" the user ate contain {ing}?'},
                         {"kind": "optional", "case": cid, "idx": idx, "run": rl, "ingredient": ing, "pass2_rate": rate}))
        for k in sorted(fatg):
            rl, cid, idx = k
            cc = country(cid)
            state = {"meal": golden.CASES[cid]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            jobs.append((state, f"{len(jobs)}", {"type": "score", "criteria": FAT_LEVELS, "instructions":
                         f'How much added fat (oil, ghee or butter) does the "{comp_name[k]}" the user ate contain?'},
                         {"kind": "fat", "case": cid, "idx": idx, "run": rl, "pass2_fat_grams": fatg[k]}))
        for name in sorted({o["canonical"] for o in occurrences()}):
            jobs.append(({"task": "Classify food ingredients."}, f"{len(jobs)}", {"type": "noul", "instructions":
                         f'Is "{name}" a specific commercial brand-name product, rather than a generic food?'},
                         {"kind": "branded", "name": name}))
        eng = golden.CASES["gb-full-english-partial"]
        for item in ("sausages", "bacon rashers", "fried eggs", "slices of toast", "hash browns"):
            jobs.append(({"meal": eng["text"], "country": "United Kingdom"}, f"{len(jobs)}", {"type": "choice",
                         "criteria": {f"{m:g}": None for m in [0, 0.5, 1, 1.5, 2, 3, 4]},
                         "instructions": f"How many {item} did the user actually eat?"},
                         {"kind": "count", "case": "gb-full-english-partial", "item": item}))
        for cid, case in golden.CASES.items():
            ctx = golden.context_of(case)
            state = {"meal": case["text"], "country": COUNTRY_NAMES.get(ctx["countryCode"], ctx["countryCode"]),
                     "local time": golden.context_prefix(ctx).split("Capture Time: ")[1].strip()}
            jobs.append((state, f"{len(jobs)}", {"type": "choice", "instructions": "Which meal of the day is this?",
                         "criteria": {"breakfast": None, "lunch": None, "dinner": None, "snack": None}},
                         {"kind": "meal_type", "case": cid}))
        answers, ms = run_jobs(jobs)
        for (_, _, _, m), a in zip(jobs, answers):
            out.append({**m, "rep": rep, "answer": a})
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("decisions.jsonl", out)


# ---- direct calorie estimate (no USDA) ----------------------------------------------------------------------

KCAL30 = [10, 20, 30, 40, 50, 60, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900,
          1000, 1200, 1400, 1600, 1800, 2000, 2500, 3000]


def cmd_direct(reps=3):
    out = []
    for rep in range(reps):
        jobs = []
        for cid, case in golden.CASES.items():
            cc = country(cid)
            state = {"meal": case["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            crit = {f"{k} kcal": None for k in KCAL30}
            jobs.append((state, f"{len(jobs)}", {"type": "choice", "criteria": crit, "instructions":
                         "How many kilocalories did the user eat in this meal, counting only what they actually ate?"},
                         {"case": cid, "item": None}))
            for exp in case["expect"]:
                jobs.append((state, f"{len(jobs)}", {"type": "choice", "criteria": crit, "instructions":
                             f'How many kilocalories were in the "{exp["aliases"][0]}" the user ate?'},
                             {"case": cid, "item": exp["key"]}))
        answers, ms = run_jobs(jobs)
        for (_, _, _, m), a in zip(jobs, answers):
            ev = sum(p * float(k.split()[0]) for k, p in a["probabilities"].items())
            out.append({**m, "rep": rep, "choice": a["choice"], "ev_kcal": round(ev, 1), "confidence": a["confidence"],
                        "probs": {k: p for k, p in a["probabilities"].items() if p}})
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("direct.jsonl", out)


# ---- follow-ups: row display and branded with meal context ---------------------------------------------------

RERANK2_VARIANTS = ["name-type", "name-desc-basepool", "meal-type"]


def cmd_rerank2(reps=3):
    occ = occurrences()
    cands = {n["canonical"]: n["candidates"] for n in load("candidates.json")["names"]}
    out = []
    for rep in range(reps):
        jobs, seen = [], set()
        for o in occ:
            cc = country(o["case"])
            ing = f'the ingredient "{o["canonical"]}" (shown to the user as "{o["name"]}")'
            for v in RERANK2_VARIANTS:
                cs = cands[o["canonical"]]
                if v == "name-desc-basepool" and o["type"] == "BASE":
                    cs = [r for r in cs if r.get("data_type") != "branded_food"]
                if v.startswith("name"):
                    key = (v, o["canonical"], o["type"])
                    state, where = {"task": "Match a food ingredient to a USDA FoodData Central food."}, ""
                else:
                    key = (v, o["canonical"], o["type"], o["case"], o["component_name"])
                    state = {"meal": golden.CASES[o["case"]]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
                    where = f' in the dish "{o["component_name"]}"'
                if key in seen:
                    continue
                seen.add(key)
                crit, fdc = options(cs, "type" if v.endswith("type") else False)
                q = {"type": "choice", "criteria": crit, "instructions": f"Which USDA food is the same food as {ing}{where}, "
                     f'in the same form and cooking state as it is eaten? Pick "{NONE}" if no listed food is the same food.'}
                jobs.append((state, f"{len(jobs)}", q, {"variant": v, "rep": rep, "key": list(key[1:]), "fdc": fdc}))
        answers, ms = run_jobs(jobs)
        for (_, _, q, meta), a in zip(jobs, answers):
            rec = {k: v for k, v in meta.items() if k != "fdc"}
            rec["probs"] = {str(meta["fdc"][k]): p for k, p in a["probabilities"].items() if p}
            rec["choice"] = meta["fdc"][a["choice"]]
            rec["confidence"] = a["confidence"]
            out.append(rec)
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("rerank2.jsonl", out)


def cmd_branded(reps=3):
    occ = occurrences()
    out = []
    for rep in range(reps):
        jobs, seen = [], set()
        for o in occ:
            key = (o["canonical"], o["name"], o["case"])
            if key in seen:
                continue
            seen.add(key)
            cc = country(o["case"])
            state = {"meal": golden.CASES[o["case"]]["text"], "country": COUNTRY_NAMES.get(cc, cc)}
            jobs.append((state, f"{len(jobs)}", {"type": "noul", "instructions":
                         f'Is the "{o["name"]}" ({o["canonical"]}) in this meal a specific commercial brand-name product, '
                         f'such as a named packaged product, rather than a generic food?'},
                         {"rep": rep, "canonical": o["canonical"], "name": o["name"], "case": o["case"]}))
        answers, ms = run_jobs(jobs)
        for (_, _, _, m), a in zip(jobs, answers):
            out.append({**m, "noul": a["noul"]})
        print(f"rep {rep}: {len(jobs)} questions in {len(ms)} requests", flush=True)
    save("branded.jsonl", out)

if __name__ == "__main__":
    cmds = {"latency": cmd_latency, "candidates": cmd_candidates, "rerank": cmd_rerank, "quantity": cmd_quantity, "dish": cmd_dish, "portions": cmd_portions, "decisions": cmd_decisions, "direct": cmd_direct, "rerank2": cmd_rerank2, "branded": cmd_branded}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
