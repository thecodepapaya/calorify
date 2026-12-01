#!/usr/bin/env python3
"""Offline analysis of the recorded Jev evals (runs/2026-12-01-jev/). No Jev or OpenAI calls.

Usage: python3 jev_report.py > runs/2026-12-01-jev/report.md
Needs Ollama and usda_db only for the H3 (cooked) baseline, which re-picks rows from the recorded names.
"""
import collections, itertools, json, os, statistics

import golden, jev_eval as E, run, variants

HERE = os.path.dirname(os.path.abspath(__file__))
P = print
pct = run.pct


def spread(xs):
    return run.spread(xs)


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def f0(x):
    return "-" if x is None else f"{x:.0f}"


LABELS = json.load(open(os.path.join(HERE, "../cases/usda-row-labels.json")))["labels"]
REFS = json.load(open(os.path.join(HERE, "../cases/golden-references.json")))["references"]
CANDS = {n["canonical"]: {r["fdc_id"]: r for r in n["candidates"]} for n in E.load("candidates.json")["names"]}
DISH_CANDS = {k: {r["fdc_id"]: r for r in v} for k, v in E.load("dish_candidates.json").items()}


def kcal_of(name, fdc):
    r = CANDS.get(name, {}).get(fdc)
    return r["kcal_per_100g"] if r else None


def acceptable(name, fdc):
    """Pick (fdc or None) against the label: listed, or within 10% kcal of a listed row; None only if 'none' listed."""
    acc = LABELS[name]["acceptable"]
    if fdc is None:
        return "none" in acc
    if fdc in acc:
        return True
    k = kcal_of(name, fdc)
    ks = [kcal_of(name, a) for a in acc if a != "none"]
    return k is not None and any(x is not None and abs(k - x) <= 0.10 * max(x, 1) for x in ks)


# ---- latency ------------------------------------------------------------------------------------------

def section_latency():
    L = E.load("latency.json")
    P("## 1. Latency and repeat consistency\n")
    P("| Request | Median ms | Min | Max |")
    P("|---|---|---|---|")
    for k, v in L.items():
        if isinstance(v, list):
            P(f"| {k.replace('_ms', '').replace('_', ' ')} | {statistics.median(v):.0f} | {min(v):.0f} | {max(v):.0f} |")
    P(f"\nSame request five times identical: {L['repeat_identical_across_requests']}; same question 40 times in one request "
      f"identical: {L['repeat_identical_within_request']}; largest probability difference {L['repeat_max_abs_diff']:.2f}.\n")


# ---- reranking ------------------------------------------------------------------------------------------

def section_rerank():
    recs = E.load("rerank.jsonl") + E.load("rerank2.jsonl")
    occ = E.occurrences()
    pipe = collections.defaultdict(collections.Counter)
    grams = collections.defaultdict(list)
    for o in occ:
        pipe[o["canonical"]][o["pipeline_fdc"]] += 1
    for rl in E.RUNS:
        for f in ("e2e.jsonl", "pass2.jsonl"):
            for r in run.load(os.path.join(HERE, "runs", rl, f)):
                if r.get("status") == "ok":
                    for c in (r["components"] if "components" in r else [r]):
                        for i in c["ingredients"]:
                            grams[i["canonical_name"]].append(i["grams"][1])
    choice = [r for r in recs if not r.get("noul")]
    noul = {(r["variant"], r["rep"], tuple(r["key"])): r["noul"] for r in recs if r.get("noul")}
    by_v = collections.defaultdict(list)
    for r in choice:
        by_v[r["variant"]].append(r)

    def is_branded(name, fdc):
        row = CANDS.get(name, {}).get(fdc)
        return bool(row) and row.get("data_type") == "branded_food"

    P("## 2. USDA row choice (reranking)\n")
    P(f"{len(LABELS)} labelled names ({sum(len(grams[n]) for n in LABELS)} of {len(occ)} ingredient uses), chosen by calories at "
      "stake. Accuracy is per answer, averaged per name, then over names; stake-weighted uses each name's calories at stake.\n")
    P("| Variant | Same pick in all 3 repeats | Labelled names: acceptable | Stake-weighted acceptable | Picked 'none' | "
      "Picked a branded row for a BASE name | Acceptable when confidence ≥ 0.8 (share of answers) |")
    P("|---|---|---|---|---|---|---|")
    pipe_acc = statistics.mean(acceptable(n, pipe[n].most_common(1)[0][0]) for n in LABELS)
    stake = {}
    for n in LABELS:
        ks = [kcal_of(n, f) for f in set(pipe[n]) | {r["choice"] for r in choice if r["key"][0] == n and r["choice"]}]
        ks = [k for k in ks if k is not None]
        stake[n] = (max(ks) - min(ks)) * (med(grams[n]) or 0) / 100 * len(grams[n]) if ks else 0
    pipe_w = sum(stake[n] * acceptable(n, pipe[n].most_common(1)[0][0]) for n in LABELS) / sum(stake.values())
    P(f"| pipeline (top-1 embedding, recorded) | - | {pct(pipe_acc)} | {pct(pipe_w)} | - | "
      f"{pct(statistics.mean(is_branded(o['canonical'], o['pipeline_fdc']) for o in occ if o['type'] == 'BASE'))} | - |")
    summary = {}
    for v in ALL_RERANK:
        rs = by_v[v]
        ctx = collections.defaultdict(list)
        for r in rs:
            ctx[tuple(r["key"])].append(r["choice"])
        same = statistics.mean(len(set(c)) == 1 for c in ctx.values())
        per_name = collections.defaultdict(list)
        hi = []
        for r in rs:
            n = r["key"][0]
            pick = r["choice"]
            if v.endswith("gate"):
                g = noul.get((v, r["rep"], tuple(r["key"])))
                if g is not None and g < 0.5:
                    pick = None
            if n in LABELS:
                ok = acceptable(n, pick)
                per_name[n].append(ok)
                if r["confidence"] >= 0.8:
                    hi.append(ok)
        acc = statistics.mean(statistics.mean(x) for x in per_name.values())
        w = sum(stake[n] * statistics.mean(x) for n, x in per_name.items()) / sum(stake[n] for n in per_name)
        none = statistics.mean(r["choice"] is None for r in rs)
        branded = statistics.mean(is_branded(r["key"][0], r["choice"]) for r in rs if r["key"][1] == "BASE")
        summary[v] = (acc, w)
        P(f"| {v} | {pct(same)} | {pct(acc)} | {pct(w)} | {pct(none)} | {pct(branded)} | "
          f"{pct(statistics.mean(hi)) if hi else '-'} ({pct(len(hi) / max(1, sum(len(x) for x in per_name.values())))}) |")
    # none handling on the names whose right answer is "none"
    none_names = [n for n, l in LABELS.items() if l["acceptable"] == ["none"]]
    P(f"\nNames whose right answer is 'none' ({len(none_names)}): " + ", ".join(none_names) + ".\n")
    P("| Variant | Picked 'none' on those | Picked 'none' on names that have a right row |")
    P("|---|---|---|")
    for v in ALL_RERANK:
        rs = by_v[v]

        def picked_none(r):
            if v.endswith("gate"):
                g = noul.get((v, r["rep"], tuple(r["key"])))
                return g is not None and g < 0.5
            return r["choice"] is None
        a = [picked_none(r) for r in rs if r["key"][0] in none_names]
        b = [picked_none(r) for r in rs if r["key"][0] in LABELS and r["key"][0] not in none_names]
        P(f"| {v} | {pct(statistics.mean(a)) if a else '-'} | {pct(statistics.mean(b)) if b else '-'} |")
    # wrong picks on the most expensive names
    P("\nMost common pick per labelled name, top 15 by calories at stake:\n")
    P("| Name | Pipeline | name-desc | name-type | meal-kcal |")
    P("|---|---|---|---|---|")
    for n in sorted(LABELS, key=lambda n: -stake[n])[:15]:
        cells = []
        for v in ("name-desc", "name-type", "meal-kcal"):
            c = collections.Counter(r["choice"] for r in by_v[v] if r["key"][0] == n)
            f, k = c.most_common(1)[0]
            desc = "none" if f is None else CANDS[n][f]["description"][:40]
            cells.append(f"{desc} ({f0(kcal_of(n, f))}) {'ok' if acceptable(n, f) else 'WRONG'}")
        pf = pipe[n].most_common(1)[0][0]
        P(f"| {n} | {CANDS[n][pf]['description'][:40]} ({f0(kcal_of(n, pf))}) {'ok' if acceptable(n, pf) else 'WRONG'} | "
          + " | ".join(cells) + " |")
    return by_v, noul


ALL_RERANK = E.RERANK_VARIANTS + E.RERANK2_VARIANTS


def rerank_lookup(by_v, noul, v, rep=0):
    """(context key) -> fdc for one variant and repeat; None means 'none' (fall back to the pipeline row)."""
    out = {}
    for r in by_v[v]:
        if r["rep"] != rep:
            continue
        pick = r["choice"]
        if v.endswith("gate"):
            g = noul.get((v, rep, tuple(r["key"])))
            if g is not None and g < 0.5:
                pick = None
        out[tuple(r["key"])] = pick
    return out


def scope_key(v, case, comp_name, ing):
    scope = v.split("-")[0]
    if scope == "name":
        return (ing["canonical_name"], ing["type"])
    if scope == "country":
        return (ing["canonical_name"], ing["type"], E.country(case))
    return (ing["canonical_name"], ing["type"], case, comp_name)


def component_kcal(c, case, rows=None, rescale=False):
    """Nominal kcal of one recorded component; rows maps ingredient index -> kcal per 100 g override."""
    comp = c["component"]
    cg = run.grams(comp["portion"])[1]
    gs = [variants.ingredient_grams(i, False)[1] for i in c["ingredients"]]
    if rescale and sum(gs):
        f = cg / sum(gs)
        if variants.GUARD[0] <= f <= variants.GUARD[1]:
            gs = [g * f for g in gs]
    total = 0
    for k, (i, g) in enumerate(zip(c["ingredients"], gs)):
        per100 = rows[k] if rows and rows.get(k) is not None else i["kcal_per_100g"]
        total += per100 * g / 100
    return total


def density_errors(records, comp_fn):
    """Median abs density error against the USDA Survey references, over the reference components found."""
    errs = []
    by_case = collections.defaultdict(list)
    for r in records:
        by_case[r["case"]].append(r)
    for ref in REFS:
        found = golden.match_expected(golden.CASES[ref["case"]], by_case[ref["case"]])[ref["key"]]
        dens = []
        for r, i in found:
            c = r["components"][i]
            g = run.grams(c["component"]["portion"])[1]
            if g > 0:
                dens.append(comp_fn(r, i) / g * 100)
        if dens:
            errs.append((statistics.median(dens) - ref["kcalPer100g"]) / ref["kcalPer100g"])
    return errs


def section_rerank_downstream(by_v, noul):
    P("\n### Downstream: golden cases with each variant's rows (first repeat; 'none' keeps the pipeline row)\n")
    P("Spread is per case over its 3 runs, as in `golden.py score`. Density error is against the 15 USDA Survey references.\n")
    for label in ("2026-12-01-e2e-snapshot", "2026-12-01-e2e-served"):
        recs = [r for r in run.load(os.path.join(HERE, "runs", label, "e2e.jsonl")) if r["status"] == "ok"]
        variants.prefetch(recs)
        P(f"**{label}**\n")
        P("| Rows | Grams | Case spread: median | mean | worst | Density: median abs error | within 20% |")
        P("|---|---|---|---|---|---|---|")
        setups = [("pipeline", None), ("cooked (H3)", "cooked")] + [(v, v) for v in ALL_RERANK]
        for name, v in setups:
            look = rerank_lookup(by_v, noul, v) if v and v != "cooked" else None
            for rescale in (False, True):
                def comp_fn(r, i, look=look, v=v, rescale=rescale):
                    c = r["components"][i]
                    rows = {}
                    for k, ing in enumerate(c["ingredients"]):
                        if v == "cooked":
                            row = variants.pick(ing["canonical_name"], ing["type"], True)
                            rows[k] = row["kcal_per_100g"] if row else None
                        elif look is not None:
                            f = look.get(scope_key(v, r["case"], c["component"]["name"], ing))
                            rows[k] = kcal_of(ing["canonical_name"], f) if f else None
                    return component_kcal(c, r["case"], rows, rescale)
                by_case = collections.defaultdict(list)
                for r in recs:
                    by_case[r["case"]].append(sum(comp_fn(r, i) for i in range(len(r["components"]))))
                sp = [s for s in (spread(x) for x in by_case.values()) if s is not None]
                errs = density_errors(recs, comp_fn)
                P(f"| {name} | {'rescaled' if rescale else 'as recorded'} | {pct(statistics.median(sp))} | "
                  f"{pct(statistics.mean(sp))} | {pct(max(sp))} | {pct(statistics.median(abs(e) for e in errs))} | "
                  f"{sum(abs(e) <= 0.2 for e in errs)}/{len(errs)} |")
        P("")


# ---- quantity ---------------------------------------------------------------------------------------------

REF_UNIT = {("ctrl-banana", "banana"): (126, "1 banana"), ("in-thali-unstated", "roti"): (40, "medium roti (small 27, large 52)"),
            ("in-idli-misspelled", "idli"): (38, "1 idli"), ("kr-ramyun-branded", "egg"): (50, "1 egg"),
            ("mx-tacos-prep", "taco"): (105, "1 taco"), ("in-butter-chicken-addition", "naan"): (177, "1 naan, 10 in (quarter 44)"),
            ("in-hinglish-poha-chai", "chai"): (240, "1 US cup"), ("kr-ramyun-branded", "ramyun"): (440, "1 container, prepared")}
REF_STATED = {("ctrl-rice-grams", "rice"): 150, ("it-carbonara-grams", "carbonara"): 200}
REF_TYPICAL = {("in-thali-unstated", "dal"): 240, ("in-idli-misspelled", "sambar"): 124, ("in-thali-unstated", "bhindi"): 83,
               ("in-thali-unstated", "rice"): 122, ("us-burger-no-bun", "fries"): 110, ("mx-tacos-prep", "guacamole"): 60,
               ("in-palak-tofu-substitution", "palak"): 100, ("in-butter-chicken-addition", "butter-chicken"): 240,
               ("ng-jollof-plantain", "plantain"): 85, ("in-idli-misspelled", "chutney"): 32,
               ("in-masala-dosa-removal", "dosa"): 80}


def dist_median(r):
    """Grams at the 50th percentile of one answer."""
    scale = r["variant"].split("-")[0]
    if scale == "score10":
        pts = sorted((E.SCORE10[int(k)][1], p) for k, p in r["probs"].items())
    else:
        pts = sorted((float(k.split()[0]), p) for k, p in r["probs"].items())
    cum = 0
    for g, p in pts:
        cum += p
        if cum >= 0.5:
            return g
    return pts[-1][0]


def ref_for(case, item):
    if (case, item) in REF_UNIT:
        return REF_UNIT[(case, item)][0]
    return REF_STATED.get((case, item), REF_TYPICAL.get((case, item)))


def section_quantity():
    recs = E.load("quantity.jsonl")
    P("\n## 3. Quantities (grams)\n")
    P("Expected value = sum of probability x grams. 'Repeat spread' is (max - min) / median of the expected value over 3 "
      "repeats of the same question; 'run spread' is the same over the 9 recorded pass-1 runs of an item (first repeat), "
      "so it includes the LLM's wording. Pass 1's own grams over the same 9 runs are the baseline.\n")
    by = collections.defaultdict(list)
    for r in recs:
        by[(r["variant"], r["case"], r["item"], r["run"], r["pass1_name"])].append(r)
    P("| Variant | Repeat spread of expected value (median) | Most likely option changed between repeats | "
      "Run spread (median over items) | worst item |")
    P("|---|---|---|---|---|")
    p1 = collections.defaultdict(list)
    for r in recs:
        if r["variant"] == "c31-user" and r["rep"] == 0:
            p1[(r["case"], r["item"])].append(r["pass1_grams"] * (1 if r["per"] == "total" else 1))
    p1s = [spread(v) for v in p1.values() if spread(v) is not None]
    for v in E.QUANTITY_VARIANTS:
        reps = [spread([x["ev_grams"] for x in rs]) for k, rs in by.items() if k[0] == v]
        flips = [len({max(x["probs"], key=x["probs"].get) for x in rs}) > 1 for k, rs in by.items() if k[0] == v]
        items = collections.defaultdict(list)
        for r in recs:
            if r["variant"] == v and r["rep"] == 0:
                items[(r["case"], r["item"])].append(r["ev_grams"])
        rs_ = [spread(x) for x in items.values() if spread(x) is not None]
        P(f"| {v} | {pct(med(reps))} | {pct(statistics.mean(flips))} | {pct(med(rs_))} | {pct(max(rs_)) if rs_ else '-'} |")
    P(f"| pass-1 grams (LLM, recorded) | - | - | {pct(med(p1s))} | {pct(max(p1s))} |")

    def ev(v, case, item):
        xs = [r["ev_grams"] for r in recs if r["variant"] == v and r["case"] == case and r["item"] == item and r["rep"] == 0]
        return med(xs)

    P("\nAgainst references (median over the item's runs; per-piece items are grams per piece):\n")
    P("| Item | Reference | Pass 1 (LLM) | c31-user | c31-llm | userlist-user | score10-user | c31-user-nocountry | c31-key | c31-user-total / count |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    keys = sorted({(r["case"], r["item"]) for r in recs})
    errs = collections.defaultdict(list)
    for case, item in keys:
        unit = next((r for r in recs if r["case"] == case and r["item"] == item), None)
        per = unit["per"]
        if (case, item) in REF_UNIT:
            ref, note = REF_UNIT[(case, item)]
        elif (case, item) in REF_STATED:
            ref, note = REF_STATED[(case, item)], "stated by the user"
        elif (case, item) in REF_TYPICAL:
            ref, note = REF_TYPICAL[(case, item)], "USDA typical (US)"
        else:
            ref, note = None, ""
        p1g = med([r["pass1_grams"] / (r["count"] if per == "unit" and r["count"] else 1)
                   for r in recs if r["variant"] == "c31-user" and r["case"] == case and r["item"] == item and r["rep"] == 0])
        cells = []
        for v in E.QUANTITY_VARIANTS:
            if v == "c31-user-total":
                xs = [r["ev_grams"] / r["count"] for r in recs if r["variant"] == v and r["case"] == case and r["item"] == item and r["rep"] == 0]
                x = med(xs)
            else:
                x = ev(v, case, item)
            cells.append(f0(x))
            if ref and x:
                errs[v].append(abs(x - ref) / ref)
        if ref and p1g:
            errs["pass1"].append(abs(p1g - ref) / ref)
        P(f"| {case} {item} ({per}) | {f0(ref)} {note} | {f0(p1g)} | " + " | ".join(cells) + " |")
    merrs, uerrs = collections.defaultdict(list), collections.defaultdict(list)
    for case, item in keys:
        ref = ref_for(case, item)
        if not ref:
            continue
        for v in E.QUANTITY_VARIANTS:
            rs = [r for r in recs if r["variant"] == v and r["case"] == case and r["item"] == item and r["rep"] == 0]
            if not rs:
                continue
            div = (lambda r: r["count"]) if v == "c31-user-total" else (lambda r: 1)
            merrs[v].append(abs(statistics.median(dist_median(r) / div(r) for r in rs) - ref) / ref)
            if (case, item) in REF_UNIT:
                uerrs[v].append(abs(statistics.median(r["ev_grams"] / div(r) for r in rs) - ref) / ref)
        if (case, item) in REF_UNIT:
            unit = [r for r in recs if r["variant"] == "c31-user" and r["case"] == case and r["item"] == item and r["rep"] == 0]
            uerrs["pass1"].append(abs(statistics.median(r["pass1_grams"] / r["count"] for r in unit) - ref) / ref)
    P("\n| Variant | Expected value: median abs error | within 25% | Median of answer: median abs error | within 25% | "
      "Per-piece items only (8): median abs error |")
    P("|---|---|---|---|---|---|")
    for v in ["pass1"] + E.QUANTITY_VARIANTS:
        e, m, u = errs[v], merrs.get(v, []), uerrs.get(v, [])
        if e:
            P(f"| {v} | {pct(statistics.median(e))} | {sum(x <= 0.25 for x in e)}/{len(e)} | "
              f"{pct(statistics.median(m)) if m else '-'} | {sum(x <= 0.25 for x in m)}/{len(m)} | "
              f"{pct(statistics.median(u)) if u else '-'} |")
    # clarification trigger: width of the c31-user distribution
    P("\nWidth of the c31-user answer (10th to 90th percentile, first repeat, median over runs); a wide range on a "
      "high-calorie item is where a clarification question pays off:\n")
    P("| Item | 10th pct g | 90th pct g | ratio |")
    P("|---|---|---|---|")
    for case, item in keys:
        qs = []
        for r in recs:
            if r["variant"] == "c31-user" and r["case"] == case and r["item"] == item and r["rep"] == 0:
                pts = sorted((float(k.split()[0]), p) for k, p in r["probs"].items())
                cum, lo, hi = 0, None, None
                for g, p in pts:
                    cum += p
                    if lo is None and cum >= 0.1:
                        lo = g
                    if hi is None and cum >= 0.9:
                        hi = g
                qs.append((lo, hi))
        lo, hi = med([q[0] for q in qs]), med([q[1] for q in qs])
        P(f"| {case} {item} | {f0(lo)} | {f0(hi)} | {hi / lo:.1f}x |" if lo and hi else f"| {case} {item} | - | - | - |")


# ---- dish rows and the Jev-centred flow ------------------------------------------------------------------------

NO_ROW = {("in-hinglish-poha-chai", "poha"), ("in-thali-unstated", "raita"), ("in-butter-chicken-addition", "butter-chicken"),
          ("in-idli-misspelled", "chutney"), ("ng-jollof-plantain", "jollof"), ("it-carbonara-grams", "carbonara"),
          ("us-burger-no-bun", "burger")}
EXTRA_REFS = {("ng-jollof-plantain", "plantain"): 2709559}


def dish_kcal(case, name, canonical, fdc):
    r = DISH_CANDS.get(f"{canonical}|{name}", {}).get(fdc)
    return r["kcal_per_100g"] if r else None


def section_dish():
    recs = [r for r in E.load("dish.jsonl")]
    choice = [r for r in recs if not r.get("noul")]
    noul = {(r["variant"], r["rep"], r["case"], r["name"], r["canonical"]): r["noul"] for r in recs if r.get("noul")}
    ref_of = {(x["case"], x["key"]): (x["fdc"], x["kcalPer100g"]) for x in REFS}
    for k, f in EXTRA_REFS.items():
        ref_of[k] = (f, 144)
    # map each recorded e2e component (case, name, canonical) to its expected key
    keymap = {}
    for cid, exp, rl, r, comp in E.e2e_items():
        keymap[(cid, comp["name"], comp["canonical_name"])] = exp["key"]
    P("\n## 4. Survey dish rows (the skip-pass-2 path)\n")
    P("A pick is right if it is the reference row or within 10% of its kcal; for dishes with no Survey row the right "
      "answer is 'none'. Nearest neighbour is the top embedding row, as in the 2026-12-01 accuracy record.\n")
    P("| Variant | Same pick in all 3 repeats | Has a row: right | wrong row | 'none' | No row: 'none' (right) | picked a row |")
    P("|---|---|---|---|---|---|---|")
    stats = {}
    for v in E.DISH_VARIANTS + ["nearest neighbour"]:
        same, hr, hw, hn, nr, np_ = [], [], [], [], [], []
        groups = collections.defaultdict(list)
        if v == "nearest neighbour":
            for (cid, name, canon), key in keymap.items():
                cands = E.load("dish_candidates.json")[f"{canon}|{name}"]
                emb = [r for r in cands if r["via"] == "embedding"]
                groups[(cid, name, canon)] = [emb[0]["fdc_id"]] if emb else [None]
        else:
            for r in choice:
                if r["variant"] != v:
                    continue
                pick = r["choice"]
                if v.endswith("gate"):
                    g = noul.get((v, r["rep"], r["case"], r["name"], r["canonical"]))
                    if g is not None and g < 0.5:
                        pick = None
                groups[(r["case"], r["name"], r["canonical"])].append(pick)
        for (cid, name, canon), picks in groups.items():
            key = keymap.get((cid, name, canon))
            if key is None:
                continue
            same.append(len(set(picks)) == 1)
            for pick in picks:
                if (cid, key) in ref_of:
                    rf, rk = ref_of[(cid, key)]
                    k = dish_kcal(cid, name, canon, pick) if pick else None
                    ok = pick == rf or (k is not None and abs(k - rk) <= 0.1 * rk)
                    hr.append(ok)
                    hn.append(pick is None)
                    hw.append(pick is not None and not ok)
                elif (cid, key) in NO_ROW:
                    nr.append(pick is None)
                    np_.append(pick is not None)
        stats[v] = groups
        P(f"| {v} | {pct(statistics.mean(same)) if same and v != 'nearest neighbour' else '-'} | {pct(statistics.mean(hr))} | "
          f"{pct(statistics.mean(hw))} | {pct(statistics.mean(hn))} | {pct(statistics.mean(nr))} | {pct(statistics.mean(np_))} |")
    P("\nPicks for the reference and no-row dishes (meal-desc, all runs and repeats):\n")
    P("| Case | Item | Reference | meal-desc picks |")
    P("|---|---|---|---|")
    picks_by_item = collections.defaultdict(collections.Counter)
    for (cid, name, canon), picks in stats["meal-desc"].items():
        key = keymap.get((cid, name, canon))
        if key:
            for p in picks:
                d = "none" if p is None else DISH_CANDS[f"{canon}|{name}"][p]["description"][:38]
                picks_by_item[(cid, key)][d] += 1
    for (cid, key), c in sorted(picks_by_item.items()):
        if (cid, key) in ref_of:
            ref = next((x["row"] for x in REFS if x["case"] == cid and x["key"] == key), "Plantain, cooked with oil")
        elif (cid, key) in NO_ROW:
            ref = "none (no Survey row)"
        else:
            continue
        P(f"| {cid} | {key} | {ref} | " + ", ".join(f"{d} x{n}" for d, n in c.most_common()) + " |")
    return stats, keymap


def section_flow(stats, keymap, by_v=None, noul=None):
    """Jev-centred flow on the recorded e2e runs: dish row (meal-desc, first repeat) x grams; 'none' -> pipeline."""
    qrecs = E.load("quantity.jsonl")
    q_ev = {}
    for r in qrecs:
        if r["variant"] == "c31-user" and r["rep"] == 0:
            g = r["ev_grams"] * (r["count"] if r["per"] == "unit" and r["count"] else 1)
            q_ev[(r["case"], r["pass1_name"])] = g
    port = {(r["case"], r["name"]): r["ev_grams"] for r in E.load("portions.jsonl") if r["rep"] == 0}
    pick0 = {}
    for r in E.load("dish.jsonl"):
        if r["variant"] == "meal-desc" and r["rep"] == 0 and not r.get("noul"):
            pick0[(r["case"], r["name"], r["canonical"])] = r["choice"]
    direct = collections.defaultdict(list)
    for r in E.load("direct.jsonl"):
        if r["item"] is None:
            direct[r["case"]].append(r["ev_kcal"])
    P("\n## 5. The Jev-centred flow, simulated on the recorded runs\n")
    P("Each recorded e2e run (9 per case: 3 run folders x 3 repeats) is re-scored: a component with a Survey row picked "
      "by Jev (meal-desc, first repeat) gets that row's kcal per 100 g times the grams; a component Jev answered 'none' for "
      "keeps the pipeline's recorded kcal (pass 2 still runs for it). The last two setups replace that fallback with pass 2 "
      "as it would run in the new design: Jev's rows (name-desc, first repeat) and grams rescaled to the component. "
      "Direct is Jev's calorie estimate for the whole meal (3 repeats, no USDA).\n")
    setups = {"pipeline (recorded)": None, "dish row x pass-1 grams": "p1", "dish row x Jev grams": "jev",
              "dish row x Jev portion (second round)": "port",
              "pass 2 with Jev rows (name-desc), rescaled": "p2jev",
              "dish row x Jev grams, else pass 2 with Jev rows, rescaled": "jev+p2jev"}
    look = rerank_lookup(by_v, noul, "name-desc") if by_v else {}

    def fallback(r, c):
        rows = {}
        for k, ing in enumerate(c["ingredients"]):
            f = look.get(scope_key("name-desc", r["case"], c["component"]["name"], ing))
            rows[k] = kcal_of(ing["canonical_name"], f) if f else None
        return component_kcal(c, r["case"], rows, rescale=True)
    totals = {s: collections.defaultdict(list) for s in setups}
    hits = collections.Counter()
    comp_count = 0
    recs_all = []
    for rl in E.E2E_RUNS:
        for r in run.load(os.path.join(HERE, "runs", rl, "e2e.jsonl")):
            if r["status"] != "ok":
                continue
            recs_all.append(r)
            for s, mode in setups.items():
                t = 0
                for c in r["components"]:
                    comp = c["component"]
                    kcal = c["kcal"][1]
                    if mode == "p2jev":
                        t += fallback(r, c)
                        continue
                    if mode == "jev+p2jev":
                        kcal = fallback(r, c)
                    if mode:
                        f = pick0.get((r["case"], comp["name"], comp["canonical_name"]))
                        k = dish_kcal(r["case"], comp["name"], comp["canonical_name"], f) if f else None
                        if k is not None:
                            g = run.grams(comp["portion"])[1]
                            if mode in ("jev", "jev+p2jev"):
                                g = q_ev.get((r["case"], comp["name"]), g)
                            elif mode == "port":
                                g = port.get((r["case"], comp["name"]), g)
                            kcal = k * g / 100
                            if s == "dish row x pass-1 grams":
                                hits["hit"] += 1
                        elif s == "dish row x pass-1 grams":
                            hits["miss"] += 1
                    t += kcal
                totals[s][(rl, r["case"])].append(t)
    P(f"Components with a Jev dish row: {hits['hit']} of {hits['hit'] + hits['miss']} "
      f"({pct(hits['hit'] / (hits['hit'] + hits['miss']))}); the rest would still need pass 2.\n")
    P("Spread is per case within one run folder (3 runs), then summarised over the 42 case-folder pairs.\n")
    P("| Setup | Case spread: median | mean | worst | Cases over 25% |")
    P("|---|---|---|---|---|")
    for s in setups:
        sp = [x for x in (spread(v) for v in totals[s].values()) if x is not None]
        P(f"| {s} | {pct(statistics.median(sp))} | {pct(statistics.mean(sp))} | {pct(max(sp))} | {sum(x > 0.25 for x in sp)}/{len(sp)} |")
    sp = [x for x in (spread(v) for v in direct.values()) if x is not None]
    P(f"| direct Jev estimate (3 repeats) | {pct(statistics.median(sp))} | {pct(statistics.mean(sp))} | {pct(max(sp))} | "
      f"{sum(x > 0.25 for x in sp)}/{len(sp)} |")
    P("\nMedian kcal per case:\n")
    P("| Case | " + " | ".join(setups) + " | direct |")
    P("|---|" + "---|" * (len(setups) + 1))
    for cid in golden.CASES:
        P(f"| {cid} | " + " | ".join(f0(med([x for (rl, c), v in totals[s].items() if c == cid for x in v])) for s in setups)
          + f" | {f0(med(direct[cid]))} |")
    worst = []
    for s in setups:
        for k, v in totals[s].items():
            sp_ = spread(v)
            if sp_ is not None:
                worst.append((sp_, s, k, v))
    worst.sort(reverse=True)
    P("\nLargest spreads: " + "; ".join(f"{s} on {k[1]} ({k[0].split('-')[-1]}): {', '.join(f0(x) for x in v)}"
                                       for sp_, s, k, v in worst[:5]) + ".")


# ---- other decisions -----------------------------------------------------------------------------------------

def section_decisions():
    recs = E.load("decisions.jsonl")
    P("\n## 6. Other closed decisions\n")
    st = [r for r in recs if r["kind"] == "stated"]
    lab = [(r, E.STATED.get((r["case"], r["item"]), False)) for r in st
           if (r["case"], r["item"]) in E.STATED or (r["case"], r["item"]) not in AMBIGUOUS_STATED]
    jev_ok = statistics.mean((r["answer"]["noul"] >= 0.5) == y for r, y in lab)
    p1_ok = statistics.mean((r["pass1_origin"] == "USER_STATED") == y for r, y in lab if r["rep"] == 0)
    P(f"**Stated amount** (Noul ≥ 0.5 = stated; ambiguous items such as 'a bowl', 'a plate' and 'a cup' left out): "
      f"Jev {pct(jev_ok)} right over {len(lab)} answers; pass 1's USER_STATED flag {pct(p1_ok)} over the same items.\n")
    amb = collections.defaultdict(list)
    for r in st:
        if (r["case"], r["item"]) in AMBIGUOUS_STATED:
            amb[(r["case"], r["item"])].append(r["answer"]["noul"])
    if amb:
        P("Ambiguous items, Jev's probability that the amount was stated: " +
          "; ".join(f"{c} {i} {statistics.mean(v):.2f}" for (c, i), v in amb.items()) + ".\n")
    opt = [r for r in recs if r["kind"] == "optional"]
    by = collections.defaultdict(list)
    for r in opt:
        by[(r["run"], r["case"], r["idx"], r["ingredient"])].append(r)
    rows = []
    for k, rs in by.items():
        ps = [x["answer"]["noul"] for x in rs]
        rows.append((rs[0]["pass2_rate"], statistics.mean(ps), max(ps) - min(ps), k))
    flips_llm = statistics.mean(1 for _ in rows)  # every row is an item pass 2 flipped on
    agree = statistics.mean((m >= 0.5) == (rate >= 0.5) for rate, m, _, _ in rows)
    stable = statistics.mean((min(x["answer"]["noul"] for x in by[k]) >= 0.5) == (max(x["answer"]["noul"] for x in by[k]) >= 0.5)
                             for _, _, _, k in rows)
    P(f"**Optional ingredients**: {len(rows)} ingredients that pass 2 listed in some runs of a frozen component but not "
      f"others. Jev's yes/no (at 0.5) was the same in all 3 repeats for {pct(stable)} of them, and agreed with pass 2's "
      f"majority for {pct(agree)}. Largest repeat difference in probability: {max(r[2] for r in rows):.2f}.\n")
    P("| Component (run) | Ingredient | Pass 2 listed it in | Jev probability (mean of 3) |")
    P("|---|---|---|---|")
    for rate, m, d, (rl, cid, idx, ing) in sorted(rows, key=lambda x: -abs(x[0] - 0.5))[:0] + sorted(rows, key=lambda x: x[3])[:25]:
        P(f"| {cid}#{idx} ({rl.split('-')[-1]}) | {ing} | {pct(rate)} | {m:.2f} |")
    fatg = collections.defaultdict(list)
    for rl in ("2026-12-01-p2-snapshot", "2026-12-01-p2-served"):
        for r in run.load(os.path.join(HERE, "runs", rl, "pass2.jsonl")):
            if r["status"] == "ok":
                fatg[(rl, r["case"], r["idx"])].append(sum(i["grams"][1] for i in r["ingredients"] if is_fat(i["canonical_name"])))
    fat = [r for r in recs if r["kind"] == "fat"]
    byf = collections.defaultdict(list)
    for r in fat:
        byf[(r["run"], r["case"], r["idx"])].append(r)
    P("\n**Added fat level** (Score 0 none, 1 a teaspoon, 2 a tablespoon, 3 two or more per serving), against pass 2's fat grams "
      "over its 5 runs of the same frozen component:\n")
    P("| Component (run) | Jev score (3 repeats) | Pass-2 fat grams per run |")
    P("|---|---|---|")
    for k, rs in sorted(byf.items()):
        rl, cid, idx = k
        P(f"| {cid}#{idx} ({rl.split('-')[-1]}) | {', '.join(f'{x['answer']['score']:.2f}' for x in rs)} | "
          f"{', '.join(f0(g) for g in fatg[k])} |")
    br = [r for r in recs if r["kind"] == "branded"]
    byb = collections.defaultdict(list)
    for r in br:
        byb[r["name"]].append(r["answer"]["noul"])
    types = collections.defaultdict(collections.Counter)
    for o in E.occurrences():
        types[o["canonical"]][o["type"]] += 1
    yes = sorted(n for n, ps in byb.items() if statistics.mean(ps) >= 0.5)
    b2 = E.load("branded.jsonl")
    by2 = collections.defaultdict(list)
    for r in b2:
        by2[(r["canonical"], r["name"], r["case"])].append(r["noul"])

    def truly_branded(k):
        return k[2] == "kr-ramyun-branded" and any(w in k[0].lower() for w in ("noodle", "ramen", "ramyun", "seasoning", "soup"))
    ok2 = statistics.mean((statistics.mean(ps) >= 0.5) == truly_branded(k) for k, ps in by2.items())
    yes2 = sorted({k[0] for k, ps in by2.items() if statistics.mean(ps) >= 0.5})
    flip2 = sum(1 for ps in by2.values() if (min(ps) >= 0.5) != (max(ps) >= 0.5))
    p2ok = statistics.mean((types[k[0]]["BRANDED"] > types[k[0]]["BASE"]) == truly_branded(k) for k in by2)
    p2b = sorted(n for n, c in types.items() if c["BRANDED"] > c["BASE"])
    flip = sum(1 for ps in byb.values() if (min(ps) >= 0.5) != (max(ps) >= 0.5))
    P(f"\n**Branded or generic** ({len(byb)} ingredient names): Jev says branded for {len(yes)}: {', '.join(yes) or 'none'}. "
      f"Pass 2 marked {len(p2b)} as BRANDED in most uses: {', '.join(p2b) or 'none'}. Answers that changed between repeats: {flip}. "
      f"That test showed Jev only the generic name, so it could not know.\n")
    P(f"Asked again with the user's meal text ({len(by2)} name-in-meal pairs; branded = the instant-noodle and seasoning "
      f"ingredients of the Shin Ramyun case): Jev {pct(ok2)} right, pass 2's flag {pct(p2ok)} right; answers that changed "
      f"between repeats: {flip2}. Jev said branded for: {', '.join(yes2) or 'none'}.\n")
    cnt = [r for r in recs if r["kind"] == "count"]
    byc = collections.defaultdict(list)
    for r in cnt:
        byc[r["item"]].append(r["answer"])
    P("**Counts with 'only ate half'** (full English): " + "; ".join(
        f"{it}: {', '.join(a['choice'] for a in ans)} (expected {statistics.mean(sum(float(k) * p for k, p in a['probabilities'].items()) for a in ans):.2f})"
        for it, ans in byc.items()) + ".\n")
    mt = [r for r in recs if r["kind"] == "meal_type"]
    p1mt = collections.defaultdict(collections.Counter)
    for rl in E.E2E_RUNS:
        for r in run.load(os.path.join(HERE, "runs", rl, "e2e.jsonl")):
            if r["status"] == "ok":
                p1mt[r["case"]][r["pass1"]["meal_type"]] += 1
    agree = []
    rows = []
    for cid in golden.CASES:
        js = [r["answer"]["choice"] for r in mt if r["case"] == cid]
        top = p1mt[cid].most_common(1)[0][0].lower() if p1mt[cid] else "-"
        agree.append(all(j == top for j in js))
        rows.append(f"{cid}: Jev {'/'.join(sorted(set(js)))}, pass 1 {dict(p1mt[cid])}")
    P(f"**Meal type**: Jev matched pass 1's most common meal type in all repeats for {sum(agree)}/{len(agree)} cases. "
      + "Differences: " + "; ".join(r for r, a in zip(rows, agree) if not a) + ".\n")


FAT_WORDS = {"oil", "oils", "ghee", "butter", "lard", "shortening", "margarine", "vanaspati"}


def is_fat(canonical):
    head = canonical.split(",")[0].lower().replace("-", " ").split()
    return bool(set(head) & FAT_WORDS) and "buttermilk" not in head and "peanut" not in head


AMBIGUOUS_STATED = {("in-hinglish-poha-chai", "poha"), ("in-hinglish-poha-chai", "chai"), ("in-palak-tofu-substitution", "palak"),
                    ("us-burger-no-bun", "burger"), ("in-masala-dosa-removal", "dosa"), ("gb-full-english-partial", "sausage"),
                    ("gb-full-english-partial", "bacon"), ("gb-full-english-partial", "egg"), ("gb-full-english-partial", "beans"),
                    ("gb-full-english-partial", "toast")}


# ---- direct estimates and median of k ------------------------------------------------------------------------------

STATED_TOTALS = {("ctrl-banana", "banana"): 122, ("ctrl-rice-grams", "rice"): 194, ("in-thali-unstated", "roti"): 359,
                 ("in-idli-misspelled", "idli"): 97, ("mx-tacos-prep", "taco"): 665}


def section_direct_and_median():
    recs = E.load("direct.jsonl")
    P("\n## 7. Direct calorie estimates (no USDA)\n")
    P("| Item | Reference kcal (USDA Survey, stated amount) | Jev expected kcal (3 repeats) |")
    P("|---|---|---|")
    errs = []
    for (cid, key), ref in STATED_TOTALS.items():
        xs = [r["ev_kcal"] for r in recs if r["case"] == cid and r["item"] == key]
        errs.append(abs(statistics.median(xs) - ref) / ref)
        P(f"| {cid} {key} | {ref} | {', '.join(f0(x) for x in xs)} |")
    P(f"\nMedian abs error {pct(statistics.median(errs))} on these {len(errs)} items. Meal-level repeat spread: "
      f"median {pct(med([spread([r['ev_kcal'] for r in recs if r['case'] == c and r['item'] is None]) for c in golden.CASES]))}.\n")
    P("## 8. Median of k pass-2 runs (offline, no new calls)\n")
    P("For each frozen component with 5 recorded pass-2 runs: spread of single runs against the spread of the medians of "
      "every 3 of the 5 runs (what running pass 2 three times and taking the median would give).\n")
    P("| Run | Single runs: median spread | Median of 3: median spread | worst single | worst median of 3 |")
    P("|---|---|---|---|---|")
    for rl in ("2026-12-01-p2-snapshot", "2026-12-01-p2-served"):
        by = collections.defaultdict(list)
        for r in run.load(os.path.join(HERE, "runs", rl, "pass2.jsonl")):
            if r["status"] == "ok":
                by[(r["case"], r["idx"])].append(r["kcal"][1])
        single = [spread(v) for v in by.values() if len(v) >= 5]
        meds = [spread([statistics.median(c) for c in itertools.combinations(v, 3)]) for v in by.values() if len(v) >= 5]
        P(f"| {rl} | {pct(statistics.median(single))} | {pct(statistics.median(meds))} | {pct(max(single))} | {pct(max(meds))} |")


if __name__ == "__main__":
    P("# Jev evals: report\n")
    P("Generated by `quick/jev_report.py` from the raw answers in this folder. Model `jev-1.14.0`.\n")
    section_latency()
    by_v, noul = section_rerank()
    section_rerank_downstream(by_v, noul)
    section_quantity()
    stats, keymap = section_dish()
    section_flow(stats, keymap, by_v, noul)
    section_decisions()
    section_direct_and_median()
