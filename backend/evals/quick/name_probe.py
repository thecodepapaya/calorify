#!/usr/bin/env python3
"""Probe: does searching with several names per dish find the right USDA row?

For each dish, every name (a USDA-style name plus alternatives, as pass 1
might write them) is embedded and searched the way db.go searchUsda does it,
over non-branded rows. Makes no OpenAI calls; needs Ollama on :11435 and the
usda_db container.

It reports, per name:
  * the top row, its kcal per 100 g and similarity;
  * the right row's similarity and rank under today's index (description only);
  * the right row's best similarity if it were indexed as
    "description; alternative name" (from the Survey file's foodAttributes).
And per dish, which row three combination rules would pick:
  primary  - top row of the first name only
  max      - the highest-scoring top row across all names
  vote     - the top row found by the most names (ties: highest total score)

Limitation: the alternative-name index is simulated for the right row only,
so it shows whether the right row would rise, not whether other rows indexed
with noisy alternatives ("cheese", "dried beans") would start winning too.

Usage:
  python3 -I name_probe.py [--cases cases.json] [--top 5] [--json out.json]
cases.json: [{"dish": "idli", "expect": 2708346 or null, "names": ["Idli", ...]}]
"""
import argparse, json, math, os, subprocess, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11435")
MODEL = "embeddinggemma-2"
QUERY_PREFIX = "task: search result | query: "   # service.go enrichUsdaMacro
DOC_PREFIX = "title: none | content: "            # cmd/usda embed
SURVEY_ZIP = os.path.join(HERE, "../../raw_data/FoodData_Central_survey_food_json_2024-10-31.zip")

CASES = [
    {"dish": "idli", "expect": 2708346,
     "names": ["Idli", "Steamed white rice cake", "Rice and lentil cake, steamed", "Idli, rice and black gram, steamed"]},
    {"dish": "dal", "expect": 2707427,
     "names": ["Dal", "Lentils, cooked, Indian style", "Yellow lentil curry", "Dal, yellow lentils, cooked"]},
    {"dish": "roti", "expect": 2707713,
     "names": ["Roti", "Chapati", "Whole wheat flatbread", "Bread, roti, whole wheat, cooked"]},
    {"dish": "rajma chawal", "expect": 2708993,
     "names": ["Rajma chawal", "Kidney beans and rice", "Red kidney bean curry with rice"]},
    {"dish": "sambar", "expect": 2707430,
     "names": ["Sambar", "Lentil vegetable stew", "Sambar, lentil and vegetable stew"]},
    {"dish": "dosa", "expect": 2708347,
     "names": ["Dosa", "Rice and lentil crepe", "Dosa, plain"]},
    {"dish": "chicken biryani", "expect": 2706538,
     "names": ["Chicken biryani", "Spiced chicken rice", "Biryani with chicken"]},
    {"dish": "aloo paratha", "expect": 2707715,
     "names": ["Aloo paratha", "Potato stuffed flatbread", "Bread, paratha, potato stuffed"]},
    {"dish": "omelette", "expect": 2707198,
     "names": ["Omelette", "Egg omelet", "Egg omelet or scrambled egg"]},
    {"dish": "upma", "expect": 2709128,
     "names": ["Upma", "Savory semolina porridge", "Semolina, cooked with vegetables"]},
    {"dish": "raita (no Survey row)", "expect": None,
     "names": ["Raita", "Yogurt with cucumber", "Cucumber yogurt dip"]},
    {"dish": "aloo sabzi (no Survey row)", "expect": None,
     "names": ["Aloo sabzi", "Potato curry, dry", "Spiced potatoes, stir-fried"]},
]


def embed(texts):
    req = urllib.request.Request(OLLAMA + "/api/embed", json.dumps({"model": MODEL, "input": texts}).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["embeddings"]


def psql(sql):
    out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                         input=sql, capture_output=True, text=True, check=True).stdout
    return [json.loads(line) for line in out.splitlines() if line]


def vec(v):
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


NON_BRANDED = "(data_type IS NULL OR data_type != 'branded_food') AND embedding IS NOT NULL"


def top_rows(v, k):
    return psql(f"""SELECT row_to_json(t) FROM (
      SELECT fdc_id, description, kcal_per_100g, 1 - (embedding <=> '{v}'::vector) AS sim
      FROM usda_foods WHERE {NON_BRANDED}
      ORDER BY embedding <=> '{v}'::vector LIMIT {k}) t;""")


def right_row(v, fdc):
    rows = psql(f"""SELECT row_to_json(t) FROM (
      SELECT r.description, 1 - (r.embedding <=> '{v}'::vector) AS sim,
             1 + (SELECT count(*) FROM usda_foods f WHERE {NON_BRANDED}
                  AND (f.embedding <=> '{v}'::vector) < (r.embedding <=> '{v}'::vector)) AS rank
      FROM usda_foods r WHERE r.fdc_id = {fdc}) t;""")
    return rows[0] if rows else None


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def survey_alternatives(fdc_ids):
    with zipfile.ZipFile(SURVEY_ZIP) as z:
        data = json.load(z.open(z.namelist()[0]))
    foods = data.get("SurveyFoods") or next(iter(data.values()))
    out = {}
    for f in foods:
        if f["fdcId"] in fdc_ids:
            out[f["fdcId"]] = (f["description"], [a["value"] for a in f.get("foodAttributes", [])
                                                  if a.get("foodAttributeType", {}).get("name") == "Additional Description"])
    return out


def pick(results, rule):
    tops = [r["top"][0] for r in results if r["top"]]
    if not tops:
        return None
    if rule == "primary":
        return tops[0]
    if rule == "max":
        return max(tops, key=lambda t: t["sim"])
    votes = {}
    for t in tops:
        n, s, row = votes.get(t["fdc_id"], (0, 0.0, t))
        votes[t["fdc_id"]] = (n + 1, s + t["sim"], row)
    return max(votes.values(), key=lambda x: (x[0], x[1]))[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--json")
    args = ap.parse_args()
    cases = json.load(open(args.cases)) if args.cases else CASES

    names = [n for c in cases for n in c["names"]]
    qv = dict(zip(names, embed([QUERY_PREFIX + n for n in names])))

    expected = {c["expect"] for c in cases if c["expect"]}
    alts = survey_alternatives(expected)
    doc_texts = {}
    for fdc, (desc, alist) in alts.items():
        doc_texts[fdc] = [desc] + [f"{desc}; {a}" for a in alist]
    flat = [(fdc, t) for fdc, ts in doc_texts.items() for t in ts]
    dv = embed([DOC_PREFIX + t for _, t in flat]) if flat else []
    docs = {}
    for (fdc, t), v in zip(flat, dv):
        docs.setdefault(fdc, []).append((t, v))

    report = []
    for c in cases:
        print(f"\n## {c['dish']}" + (f"  (right row: {c['expect']} {alts.get(c['expect'], ('?',))[0]})" if c["expect"] else ""))
        print("| Name | Top row | kcal/100g | Sim | Right row sim, rank | Best sim with 'desc; alt' |")
        print("|---|---|---|---|---|---|")
        results = []
        for n in c["names"]:
            v = vec(qv[n])
            top = top_rows(v, args.top)
            r = {"name": n, "top": top}
            right, alt_cell = "", ""
            if c["expect"]:
                rr = right_row(v, c["expect"])
                r["right"] = rr
                if rr:
                    right = f"{rr['sim']:.3f}, #{rr['rank']}"
                scored = [(cosine(qv[n], dvec), t) for t, dvec in docs.get(c["expect"], [])]
                if scored:
                    best = max(scored)
                    r["right_desc_only_local"] = scored[0][0]
                    r["right_best_alt"] = {"sim": best[0], "text": best[1]}
                    alt_cell = f"{best[0]:.3f} ({best[1]})"
            t0 = top[0] if top else {}
            mark = " ✓" if c["expect"] and t0.get("fdc_id") == c["expect"] else ""
            print(f"| {n} | {t0.get('description', '-')}{mark} | {t0.get('kcal_per_100g', '-')} | "
                  f"{t0.get('sim', 0):.3f} | {right} | {alt_cell} |")
            results.append(r)
        picks = {}
        for rule in ("primary", "max", "vote"):
            p = pick(results, rule)
            ok = "right" if c["expect"] and p and p["fdc_id"] == c["expect"] else ("wrong" if p else "-")
            picks[rule] = {"row": p, "verdict": ok if c["expect"] else "should fall through"}
            print(f"- {rule}: {p['description'] if p else '-'} ({p['sim']:.3f}) -> {picks[rule]['verdict']}")
        report.append({"case": c, "names": results, "picks": picks})

    # Sanity check: locally embedded description-only doc should match the stored embedding's score.
    drift = [abs(r["right_desc_only_local"] - r["right"]["sim"]) for x in report for r in x["names"]
             if r.get("right") and "right_desc_only_local" in r]
    if drift:
        print(f"\nCheck: stored vs locally embedded description, max difference {max(drift):.4f} "
              "(should be near 0; if not, the alt-name column is not comparable)")
    if args.json:
        json.dump(report, open(args.json, "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
