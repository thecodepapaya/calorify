#!/usr/bin/env python3
"""Run the golden variance set (../cases/golden.cases.json); see ../cases/golden-cases.md.

Reuses run.py's copies of pipeline behaviour (model call, component JSON,
grams rule, USDA query, scaling) and adds what the golden set needs:
  * each case's own context (country, locale, time zone, capture time),
    sent to pass 1 and to pass 2;
  * frozen pass-2 components keep their case, so pass 2 sees the same context;
  * a report with tags, USDA per-unit weights and optional entries.

Commands (each writes into runs/<label>/):
  e2e    <label> [repeats] [--live]  pass 1 -> pass 2 -> USDA for every case
  pass2  <label> [repeats] [--live]  pass 2 -> USDA on the first ok pass-1 output of each case
  report <label>                     print the tables as Markdown

Without --live, e2e and pass2 print how many model calls they would make and stop.
Default repeats: 3. Needs what run.py needs: OPENAI_API_KEY, Ollama on :11435, usda_db.
"""
import collections, concurrent.futures as cf, datetime, json, os, statistics, sys, time, zoneinfo

import run  # same directory; loads snapshot.json

HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN = json.load(open(os.environ.get("GOLDEN_CASES", os.path.join(HERE, "../cases/golden.cases.json"))))
CASES = {c["id"]: c for c in GOLDEN["cases"]}


def context_of(case):
    return case.get("context") or GOLDEN["context"]


def context_prefix(c):  # utils.go buildContextPrefix, for one case's context
    t = datetime.datetime.fromisoformat(c["capturedAt"].replace("Z", "+00:00"))
    t = t.astimezone(zoneinfo.ZoneInfo(c["timeZone"]))
    return ("CONTEXT METADATA:\n"
            f"- Geographic Country: {c['countryCode']}\n- User Locale: {c['locale']}\n"
            f"- Timezone: {c['timeZone']}\n- Capture Time: {t.isoformat()}\n")


def pass1(case):
    out, call = run.llm("pass1", [{"type": "text", "text": context_prefix(context_of(case))},
                                  {"type": "text", "text": case["text"]}])
    if not out.get("components"):
        raise RuntimeError("pass 1 returned no components")
    return out, call


def run_component(case, comp):
    out, call = run.llm("pass2", context_prefix(context_of(case)) + "\n\n" + run.go_component_json(comp))
    for ing in out["ingredients"]:
        if ing["portion"]["kind"] == "EXACT" and ing["portion"].get("per_unit_grams") is None:
            raise RuntimeError(f"portion_validation: {ing['name']}: EXACT portion requires per_unit_grams")
    en = run.enrich(out["ingredients"])
    return {"component": comp, "ingredients": en, "call": call,
            "kcal": [sum(i["kcal"][k] for i in en) for k in range(3)]}


def run_e2e(case):
    start = time.time()
    rec = {"case": case["id"], "calls": []}
    try:
        p1, call = pass1(case)
        rec["calls"].append(call)
        rec["pass1"] = p1
        t1 = time.time()
        with cf.ThreadPoolExecutor(10) as ex:  # one pass-2 call per component, in parallel
            comps = list(ex.map(lambda c: run_component(case, c), p1["components"]))
        rec["pass2_wall_ms"] = int((time.time() - t1) * 1000)
        rec["components"] = comps
        rec["calls"] += [c["call"] for c in comps]
        rec["kcal"] = [sum(c["kcal"][k] for c in comps) for k in range(3)]
        rec["status"] = "ok"
    except Exception as e:  # recorded, never stops the session
        rec["status"], rec["error"] = "failed", str(e)
    rec["wall_ms"] = int((time.time() - start) * 1000)
    return rec


def gate(live, calls, what):
    print(f"{what}: about {calls} model calls.")
    if not live:
        print("Dry run. Add --live to make the calls.")
        sys.exit(0)


def cmd_e2e(d, repeats, live):
    est = repeats * sum(1 + max(1, sum(not e.get("optional") for e in c["expect"])) for c in GOLDEN["cases"])
    gate(live, est, f"e2e, {len(GOLDEN['cases'])} cases x {repeats} repeats")
    jobs = [c for _ in range(repeats) for c in GOLDEN["cases"]]  # round-robin over cases
    run.record(os.path.join(d, "e2e.jsonl"), jobs, run_e2e)


def cmd_pass2(d, repeats, live):
    frozen, seen = [], set()
    for r in run.load(os.path.join(d, "e2e.jsonl")):
        if r["status"] == "ok" and r["case"] not in seen:
            seen.add(r["case"])
            frozen += [{"case": r["case"], "idx": i, "component": c["component"]} for i, c in enumerate(r["components"])]
    if not frozen:
        sys.exit("No successful e2e runs in this label; run e2e first.")
    gate(live, repeats * len(frozen), f"pass2, {len(frozen)} frozen components x {repeats} repeats")
    json.dump(frozen, open(os.path.join(d, "pass2-frozen.json"), "w"), ensure_ascii=False, indent=1)

    def one(job):
        rec = {"case": job["case"], "idx": job["idx"]}
        try:
            rec.update(run_component(CASES[job["case"]], job["component"]), status="ok")
        except Exception as e:
            rec.update(status="failed", error=str(e), component=job["component"])
        return rec

    run.record(os.path.join(d, "pass2.jsonl"), [j for _ in range(repeats) for j in frozen], one)


# ---- report ---------------------------------------------------------------------

def cmd_report(d):
    P, pct, vals, spread, num = print, run.pct, run.vals, run.spread, run.num
    e2e, p2 = run.load(os.path.join(d, "e2e.jsonl")), run.load(os.path.join(d, "pass2.jsonl"))
    by_case = collections.defaultdict(list)
    for r in e2e:
        by_case[r["case"]].append(r)

    P(f"# Golden set report: {os.path.basename(d)} (cases v{GOLDEN['version']})\n")
    P("## E2E: calories per case\n")
    P("| Case | Tags | OK | Nominal kcal per run | Median | Spread | Components per run |")
    P("|---|---|---|---|---|---|---|")
    case_spread = {}
    for case in GOLDEN["cases"]:
        runs = by_case[case["id"]]
        ok = [r for r in runs if r["status"] == "ok"]
        k = [r["kcal"][1] for r in ok]
        case_spread[case["id"]] = s = spread(k)
        n = [len(r["pass1"]["components"]) for r in ok]
        P(f"| {case['id']} | {', '.join(case['tags'])} | {len(ok)}/{len(runs)} | {', '.join(map(str, k))} | "
          f"{statistics.median(k) if k else '-'} | {pct(s)} | {vals(n)} |")
    sp = [s for s in case_spread.values() if s is not None]
    if sp:
        P(f"\nSpread = (max - min) / median. Median spread {pct(statistics.median(sp))}, worst {pct(max(sp))}.\n")
    for r in e2e:
        if r["status"] != "ok":
            P(f"- FAILED {r['case']}: {r['error']}")

    P("\n## Spread by tag\n")
    P("| Tag | Cases | Median spread | Worst |")
    P("|---|---|---|---|")
    tags = collections.defaultdict(list)
    for case in GOLDEN["cases"]:
        for t in case["tags"]:
            tags[t].append(case_spread[case["id"]])
    for t, xs in sorted(tags.items()):
        xs = [x for x in xs if x is not None]
        P(f"| {t} | {len(tags[t])} | {pct(statistics.median(xs)) if xs else '-'} | {pct(max(xs)) if xs else '-'} |")

    P("\n## Pass 1: expected components across repeats\n")
    P("| Case | Component | Found | Kind | Count / grams value | Per-unit grams | USDA per-unit | Nominal grams | Grams spread | Origin | Canonical names |")
    P("|---|---|---|---|---|---|---|---|---|---|---|")
    def matches(c, aliases):  # plural-tolerant: "taco" also matches "Tacos"
        return run.has_alias(c["canonical_name"] + " " + c["name"], aliases + [a + "s" for a in aliases])

    for case in GOLDEN["cases"]:
        ok = [r for r in by_case[case["id"]] if r["status"] == "ok"]
        # Required entries claim components first; an optional entry only matches a component no required entry took.
        order = sorted(case["expect"], key=lambda e: bool(e.get("optional")))
        claimed = {id(r): set() for r in ok}
        found = {}
        for exp in order:
            found[exp["key"]] = []
            for r in ok:
                m = [i for i, c in enumerate(r["pass1"]["components"])
                     if i not in claimed[id(r)] and matches(c, exp["aliases"])]
                if m:
                    claimed[id(r)].add(m[0])
                    found[exp["key"]].append(r["pass1"]["components"][m[0]])
        for exp in case["expect"]:
            hits = found[exp["key"]]
            g = [run.grams(c["portion"])[1] for c in hits]
            ref = exp.get("perUnitGrams")
            key = exp["key"] + (" (optional)" if exp.get("optional") else "")
            P(f"| {case['id']} | {key} | {len(hits)}/{len(ok)} | {vals(c['portion']['kind'] for c in hits)} | "
              f"{vals(num(c['portion']['value']) for c in hits)} | {vals(num(c['portion'].get('per_unit_grams')) for c in hits)} | "
              f"{', '.join(map(str, ref['grams'])) if ref else '-'} | {vals(g)} | {pct(spread(g))} | "
              f"{vals(c['portion']['origin'] for c in hits)} | {vals(c['canonical_name'] for c in hits)} |")

    if p2:
        P("\n## Pass 2 on frozen components\n")
        P("| Case | Component | OK | kcal per run | Spread | Ingredient count per run |")
        P("|---|---|---|---|---|---|")
        groups = collections.defaultdict(list)
        for r in p2:
            groups[(r["case"], r["idx"])].append(r)
        for (cid, idx), rs in groups.items():
            ok = [r for r in rs if r["status"] == "ok"]
            name = ok[0]["component"]["canonical_name"] if ok else rs[0].get("component", {}).get("canonical_name", "?")
            k = [r["kcal"][1] for r in ok]
            P(f"| {cid} | {name} | {len(ok)}/{len(rs)} | {', '.join(map(str, k))} | {pct(spread(k))} | "
              f"{vals(len(r['ingredients']) for r in ok)} |")
        for r in p2:
            if r["status"] != "ok":
                P(f"- FAILED {r['case']}#{r['idx']}: {r['error']}")

    calls = [c for r in e2e for c in r.get("calls", [])] + [r["call"] for r in p2 if r.get("call")]
    if calls:
        P(f"\n{len(calls)} model calls recorded: {sum(c['prompt_tokens'] or 0 for c in calls):,} input and "
          f"{sum(c['completion_tokens'] or 0 for c in calls):,} output tokens.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--live"]
    live = "--live" in sys.argv
    if len(args) < 2 or args[0] not in ("e2e", "pass2", "report"):
        sys.exit(__doc__)
    cmd, label = args[0], args[1]
    repeats = int(args[2]) if len(args) > 2 else 3
    d = os.path.join(HERE, "runs", label)
    os.makedirs(d, exist_ok=True)
    {"e2e": lambda: cmd_e2e(d, repeats, live), "pass2": lambda: cmd_pass2(d, repeats, live),
     "report": lambda: cmd_report(d)}[cmd]()
