#!/usr/bin/env python3
"""Run the golden variance set (../cases/golden.cases.json); see ../cases/golden-cases.md.

Reuses run.py's copies of pipeline behaviour (model call, component JSON,
grams rule, USDA query, scaling) and adds what the golden set needs:
  * each case's own context (country, locale, time zone, capture time),
    sent to pass 1 and to pass 2;
  * frozen pass-2 components keep their case, so pass 2 sees the same context;
  * a report with tags, USDA per-unit weights and optional entries.

Commands (each writes into runs/<label>/):
  e2e    <label> [repeats] [--live] [--prompt P]             pass 1 -> pass 2 -> USDA for every case
  pass2  <label> [repeats] [--live] [--prompt P] [--from L]  pass 2 -> USDA on the first ok pass-1 output
                                                             of each case (or on runs/L/pass2-frozen.json)
  report <label>                                             print the tables as Markdown
  score  <label> [<label> ...]                               re-score recorded runs under the offline
                                                             variants in variants.py (no model calls)
  accuracy <label> [<label> ...]                             compare recorded e2e runs with the USDA Survey
                                                             references in ../cases/golden-references.json, for
                                                             the pipeline, rescale+cooked and direct dish matching

--prompt P uses prompts/P.txt as the pass-2 system prompt (eval-only variants; default: snapshot.json).
Without --live, e2e and pass2 print how many model calls they would make and stop.
Default repeats: 3. Needs what run.py needs: OPENAI_API_KEY, Ollama on :11435, usda_db.
"""
import collections, concurrent.futures as cf, datetime, json, os, statistics, sys, time, zoneinfo

import run  # same directory; loads snapshot.json
import variants

HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN = json.load(open(os.environ.get("GOLDEN_CASES", os.path.join(HERE, "../cases/golden.cases.json"))))
CASES = {c["id"]: c for c in GOLDEN["cases"]}
PROMPT = {"name": None, "text": None}  # pass-2 prompt variant, set by --prompt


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
    out, call = run.llm("pass2", context_prefix(context_of(case)) + "\n\n" + run.go_component_json(comp), PROMPT["text"])
    for ing in out["ingredients"]:
        if ing["portion"]["kind"] == "EXACT" and ing["portion"].get("per_unit_grams") is None:
            raise RuntimeError(f"portion_validation: {ing['name']}: EXACT portion requires per_unit_grams")
    en = run.enrich(out["ingredients"])
    for e, raw in zip(en, out["ingredients"]):
        e["portion"] = raw["portion"]  # kept so offline variants can recompute grams
    call["prompt"] = PROMPT["name"] or "snapshot"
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


def cmd_pass2(d, repeats, live, src=None):
    frozen, seen = [], set()
    if src:
        frozen = json.load(open(os.path.join(HERE, "runs", src, "pass2-frozen.json")))
    for r in [] if src else run.load(os.path.join(d, "e2e.jsonl")):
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

def match_expected(case, runs):
    """Map each expected key to [(run, component index)] over ok e2e runs. Plural-tolerant aliases;
    required entries claim components first, so an optional entry only takes a component no required entry took."""
    def matches(c, aliases):
        return run.has_alias(c["canonical_name"] + " " + c["name"], aliases + [a + "s" for a in aliases])

    claimed = {id(r): set() for r in runs}
    found = {}
    for exp in sorted(case["expect"], key=lambda e: bool(e.get("optional"))):
        found[exp["key"]] = []
        for r in runs:
            m = [i for i, c in enumerate(r["pass1"]["components"])
                 if i not in claimed[id(r)] and matches(c, exp["aliases"])]
            if m:
                claimed[id(r)].add(m[0])
                found[exp["key"]].append((r, m[0]))
    return found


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
    for case in GOLDEN["cases"]:
        ok = [r for r in by_case[case["id"]] if r["status"] == "ok"]
        found = match_expected(case, ok)
        for exp in case["expect"]:
            hits = [r["pass1"]["components"][i] for r, i in found[exp["key"]]]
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


VARIANTS = [(), ("rescale",), ("cooked",), ("units",), ("rescale", "cooked"), ("rescale", "units"),
            ("rescale", "cooked", "units")]


def vname(v):
    return "+".join(v) or "as-is"


def cmd_score(labels):
    """Spread per case (e2e) and per frozen component (pass 2) under each offline variant."""
    P, pct = print, run.pct
    for label in labels:
        d = os.path.join(HERE, "runs", label)
        e2e, p2 = run.load(os.path.join(d, "e2e.jsonl")), run.load(os.path.join(d, "pass2.jsonl"))
        variants.prefetch(e2e + p2)
        prompts = {c.get("prompt", "snapshot") for r in e2e for c in r.get("calls", []) if c["stage"] == "pass2"} | \
                  {r["call"].get("prompt", "snapshot") for r in p2 if r.get("call")}
        P(f"# Variant scores: {label} (pass-2 prompt: {', '.join(sorted(prompts))})\n")
        P("Each cell: spread (max - min) / median, then median nominal kcal. "
          f"Rescale guard {variants.GUARD}; cooked margin {variants.MARGIN}.\n")
        for title, recs, key in (("E2E per case", e2e, lambda r: r["case"]),
                                 ("Pass 2 on frozen components", p2, lambda r: f"{r['case']}#{r['idx']}")):
            if not recs:
                continue
            groups = collections.defaultdict(list)
            for r in recs:
                if r.get("status") == "ok":
                    groups[key(r)].append(r)
            P(f"## {title}\n")
            P("| Item | Sum ratio (ingredients / component) | " + " | ".join(vname(v) for v in VARIANTS) + " |")
            P("|---|---|" + "---|" * len(VARIANTS))
            summary = {v: [] for v in VARIANTS}
            guarded, factors = collections.Counter(), []
            for item, rs in groups.items():
                cells = []
                for v in VARIANTS:
                    totals = []
                    for r in rs:
                        t = 0
                        for c in variants.components_of(r):
                            kcal, f, g = variants.score_component(c, set(v))
                            t += kcal[1]
                            if v == ("rescale",):
                                guarded[item] += g
                                if f:
                                    factors.append(1 / f)
                        totals.append(t)
                    s = run.spread(totals)
                    summary[v].append(s)
                    cells.append(f"{pct(s)} ({statistics.median(totals):.0f})")
                ratios = []
                for r in rs:
                    for c in variants.components_of(r):
                        _, f, _ = variants.score_component(c, set())
                        ratios.append(f"{1 / f:.2f}" if f else "-")
                name = rs[0]["component"]["canonical_name"] if "component" in rs[0] else ""
                P(f"| {item} {name}{' (guarded ' + str(guarded[item]) + ')' if guarded[item] else ''} | "
                  f"{', '.join(ratios[:9])}{' ...' if len(ratios) > 9 else ''} | " + " | ".join(cells) + " |")
            P("\n| Variant | Median spread | Mean spread | Worst | Items over 25% |")
            P("|---|---|---|---|---|")
            for v in VARIANTS:
                xs = [x for x in summary[v] if x is not None]
                P(f"| {vname(v)} | {pct(statistics.median(xs))} | {pct(statistics.mean(xs))} | {pct(max(xs))} | "
                  f"{sum(x > 0.25 for x in xs)}/{len(xs)} |")
            if factors:
                fs = sorted(factors)
                P(f"\nSum ratio over {len(fs)} component runs: median {statistics.median(fs):.2f}, "
                  f"min {fs[0]:.2f}, max {fs[-1]:.2f}; within 0.9-1.1: {sum(0.9 <= x <= 1.1 for x in fs)}/{len(fs)}; "
                  f"rescale skipped by guard: {sum(guarded.values())}.\n")
        # matching changes made by the cooked variant
        changed = {}
        for r in e2e + p2:
            for c in variants.components_of(r):
                for i in c["ingredients"]:
                    row = variants.pick(i["canonical_name"], i["type"], True)
                    if row and row["fdc_id"] != i["fdc_id"]:
                        changed[i["canonical_name"]] = (i["description"], i["kcal_per_100g"], row["description"], row["kcal_per_100g"])
        if changed:
            P("## Rows changed by the cooked variant\n")
            P("| Canonical name | Pipeline row (kcal/100 g) | Cooked-aware row (kcal/100 g) |")
            P("|---|---|---|")
            for n, (a, ak, b, bk) in sorted(changed.items()):
                P(f"| {n} | {a} ({ak:.0f}) | {b} ({bk:.0f}) |")
            P("")


METHODS = [
    ("pipeline", lambda c: variants.score_component(c, set())[0]),
    ("rescale+cooked", lambda c: variants.score_component(c, {"rescale", "cooked"})[0]),
    ("dish", lambda c: variants.score_dish(c, False)[0]),
    ("dish-gated", lambda c: variants.score_dish(c, True)[0]),
]


def err_cell(vals, ref):
    """Median of the values and the median signed error against ref."""
    if not vals:
        return "-"
    m = statistics.median(vals)
    return f"{m:.0f} ({(m - ref) / ref * 100:+.0f}%)"


def cmd_accuracy(labels):
    P, pct = print, run.pct
    refs = json.load(open(os.path.join(HERE, "../cases/golden-references.json")))["references"]
    for label in labels:
        e2e = [r for r in run.load(os.path.join(HERE, "runs", label, "e2e.jsonl")) if r["status"] == "ok"]
        variants.prefetch(e2e)
        variants.dish_rows([c["component"]["canonical_name"] for r in e2e for c in r["components"]])
        by_case = collections.defaultdict(list)
        for r in e2e:
            by_case[r["case"]].append(r)
        P(f"# Accuracy against USDA Survey: {label}\n")
        P("Each cell: median over runs, then its error against the reference. Density is component kcal per 100 g "
          "of the pass-1 component weight, so it ignores portion size. `dish` uses the nearest Survey row for every "
          "component; `dish-gated` only when the row shares a non-generic word with the dish name, else rescale+cooked.\n")
        density_err = {m: [] for m, _ in METHODS}
        total_err = {m: [] for m, _ in METHODS}
        rows_d, rows_t, picks = [], [], []
        for ref in refs:
            hits = match_expected(CASES[ref["case"]], by_case[ref["case"]])[ref["key"]]
            comps = [r["components"][i] for r, i in hits]
            cells_d, cells_t = [], []
            for m, fn in METHODS:
                dens, tots = [], []
                for c in comps:
                    k = fn(c)[1]
                    g = run.grams(c["component"]["portion"])[1]
                    tots.append(k)
                    if g > 0:
                        dens.append(k / g * 100)
                cells_d.append(err_cell(dens, ref["kcalPer100g"]))
                if dens:
                    density_err[m].append((statistics.median(dens) - ref["kcalPer100g"]) / ref["kcalPer100g"])
                if "grams" in ref:
                    rk = ref["kcalPer100g"] * ref["grams"] / 100
                    cells_t.append(err_cell(tots, rk))
                    if tots:
                        total_err[m].append((statistics.median(tots) - rk) / rk)
            rows_d.append(f"| {ref['case']} | {ref['key']} | {ref['row']} | {ref['kcalPer100g']} | {len(comps)} | " + " | ".join(cells_d) + " |")
            if "grams" in ref:
                rows_t.append(f"| {ref['case']} | {ref['key']} | {ref['basis']} | {ref['kcalPer100g'] * ref['grams'] / 100:.0f} | " + " | ".join(cells_t) + " |")
            chosen = collections.Counter()
            for c in comps:
                row = variants._dish.get(c["component"]["canonical_name"])
                if row:
                    ok = variants.dish_accepted(c["component"], row)
                    chosen[f"{row['description']} ({row['kcal_per_100g']:.0f}{'' if ok else ', rejected'})"] += 1
            picks.append(f"| {ref['case']} | {ref['key']} | {ref['row']} | {run.vals(chosen.elements())} |")
        names = " | ".join(m for m, _ in METHODS)
        P("## Energy density (kcal per 100 g)\n")
        P(f"| Case | Component | Reference row | Ref | Runs | {names} |")
        P("|---|---|---|---|---|" + "---|" * len(METHODS))
        P("\n".join(rows_d))
        P("\n## Totals where the amount is stated\n")
        P(f"| Case | Component | Reference basis | Ref kcal | {names} |")
        P("|---|---|---|---|" + "---|" * len(METHODS))
        P("\n".join(rows_t))
        P("\n## Summary\n")
        P("Errors are per-reference medians; spread is per case over all components, as in `score`.\n")
        P("| Method | Density: median abs error | Density: median signed | Density within 20% | Totals: median abs error | "
          "Case spread: median | mean | worst |")
        P("|---|---|---|---|---|---|---|---|")
        for m, fn in METHODS:
            d, t = density_err[m], total_err[m]
            spreads = []
            for cid, rs in by_case.items():
                spreads.append(run.spread([sum(fn(c)[1] for c in r["components"]) for r in rs]))
            sp = [x for x in spreads if x is not None]
            P(f"| {m} | {pct(statistics.median(abs(x) for x in d))} | {pct(statistics.median(d))} | "
              f"{sum(abs(x) <= 0.2 for x in d)}/{len(d)} | {pct(statistics.median(abs(x) for x in t))} | "
              f"{pct(statistics.median(sp))} | {pct(statistics.mean(sp))} | {pct(max(sp))} |")
        P("\n## Survey rows the dish method picked\n")
        P("| Case | Component | Reference row | Rows picked (kcal/100 g), count |")
        P("|---|---|---|---|")
        P("\n".join(picks))
        P("")


if __name__ == "__main__":
    argv, opts = sys.argv[1:], {}
    for flag in ("--prompt", "--from"):
        if flag in argv:
            i = argv.index(flag)
            opts[flag] = argv[i + 1]
            del argv[i:i + 2]
    live = "--live" in argv
    args = [a for a in argv if a != "--live"]
    if len(args) < 2 or args[0] not in ("e2e", "pass2", "report", "score", "accuracy"):
        sys.exit(__doc__)
    if "--prompt" in opts:
        PROMPT.update(name=opts["--prompt"], text=open(os.path.join(HERE, "prompts", opts["--prompt"] + ".txt")).read())
    cmd, label = args[0], args[1]
    if cmd in ("score", "accuracy"):
        (cmd_score if cmd == "score" else cmd_accuracy)(args[1:])
        sys.exit(0)
    repeats = int(args[2]) if len(args) > 2 else 3
    d = os.path.join(HERE, "runs", label)
    os.makedirs(d, exist_ok=True)
    {"e2e": lambda: cmd_e2e(d, repeats, live), "pass2": lambda: cmd_pass2(d, repeats, live, opts.get("--from")),
     "report": lambda: cmd_report(d)}[cmd]()
