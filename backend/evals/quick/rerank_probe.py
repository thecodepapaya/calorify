#!/usr/bin/env python3
"""Candidate recall for USDA reranking: is the right row in the shortlist a reranker would see?

For names the pipeline matched to a wrong row (golden runs, 2026-11-30 and 2026-12-01), find the rank of
the first acceptable row among the top 50 non-branded rows by embedding (the pipeline's query) and by
trigram similarity on normalized_name, and whether it is in the union of the top K of each.
No model calls: Ollama and the usda_db container only. Writes runs/<label>/results.json.

Usage: python3 rerank_probe.py recall <label> [K]          (default K 15)
       python3 rerank_probe.py index <label> <run-label> ...  pipeline pick (default HNSW search) against an
                                                              exact scan, for every name in recorded golden runs
"""
import collections, concurrent.futures as cf, json, os, re, subprocess, sys

import run

HERE = os.path.dirname(os.path.abspath(__file__))

# name as the pipeline wrote it -> acceptable fdc_ids (hand-labelled), and what the pipeline matched
CASES = [
    ("Idli, steamed", [2708346], "Oysters, steamed"),
    ("Idli, rice and black gram, steamed", [2708346], "Black beans and white rice (dish method)"),
    ("Roti, whole wheat, cooked", [2707713], "Whole wheat cereal, cooked (dish method)"),
    ("Coconut, meat, raw", [170169, 2707500], "Veal, ground, raw"),
    ("Pork, bacon, back, cooked, pan-fried", [168383, 2705884, 167914, 167712, 168321, 749420, 2705885],
     "Pork, bacon, rendered fat, cooked"),
    ("Plantains, ripe, cooked", [2709558, 2709561, 2709562, 2709559, 169131], "Plantains, ripe, raw"),
    ("Plantains, ripe, fried", [168200, 2709559], "Plantains, green, fried"),
    ("Noodles, instant, spicy, cooked", [2709152], "INSTANT NOODLES (branded, dry)"),
    ("Pasta, dry, cooked", [2708357, 169751, 169737, 172014, 168928], "Pasta, dry, unenriched"),
    ("Milk, whole, fluid", [2705385, 746782, 171265, 172217], "Milk, buttermilk, fluid, whole"),
    ("Cheese, American, pasteurized process, slice", [170853, 325198, 171290],
     "Cheese, pasteurized process, American, low fat"),
    ("Wheat flour, whole grain", [168893, 168944], "Flour, oat, whole grain"),
    ("Ginger, cooked", [169231], "Ginger root, raw (H3 moved it to pickled)"),
]

EMB_SQL = """SET hnsw.ef_search = 200;
SELECT row_to_json(t) FROM (SELECT fdc_id, description FROM usda_foods
 WHERE (data_type IS NULL OR data_type <> 'branded_food') AND embedding IS NOT NULL
 ORDER BY embedding <=> '{v}'::vector LIMIT 50) t;"""
TRGM_SQL = """SET pg_trgm.similarity_threshold = 0.15;
SELECT row_to_json(t) FROM (SELECT fdc_id, description, similarity(normalized_name, '{q}') AS sim FROM usda_foods
 WHERE (data_type IS NULL OR data_type <> 'branded_food') AND normalized_name % '{q}'
 ORDER BY sim DESC LIMIT 50) t;"""


def psql(sql):
    out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                         input=sql, capture_output=True, text=True, check=True).stdout
    return [json.loads(l) for l in out.splitlines() if l.startswith("{")]


def norm(s):  # same shape as usda_foods.normalized_name: lowercase words, no punctuation
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.lower()).split())


def rank(rows, good):
    return next((i + 1 for i, r in enumerate(rows) if r["fdc_id"] in good), None)


def main(label, k):
    names = [c[0] for c in CASES]
    emb = run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                               "input": ["task: search result | query: " + n for n in names]})["embeddings"]
    results = []
    for (name, good, matched), e in zip(CASES, emb):
        vec = "[" + ",".join(f"{x:.6f}" for x in e) + "]"
        er = psql(EMB_SQL.format(v=vec))
        tr = psql(TRGM_SQL.format(q=norm(name).replace("'", "''")))
        union = {r["fdc_id"] for r in er[:k]} | {r["fdc_id"] for r in tr[:k]}
        results.append({"name": name, "pipeline_matched": matched, "acceptable": good,
                        "embedding_rank": rank(er, good), "trigram_rank": rank(tr, good),
                        "in_union_top_k": bool(union & set(good)), "union_size": len(union),
                        "embedding_top3": [r["description"] for r in er[:3]],
                        "trigram_top3": [r["description"] for r in tr[:3]]})
    d = os.path.join(HERE, "runs", label)
    os.makedirs(d, exist_ok=True)
    json.dump({"k": k, "results": results}, open(os.path.join(d, "results.json"), "w"), indent=1, ensure_ascii=False)
    print(f"| Name | Pipeline matched | Embedding rank | Trigram rank | In union of top {k} |")
    print("|---|---|---|---|---|")
    for r in results:
        print(f"| {r['name']} | {r['pipeline_matched']} | {r['embedding_rank'] or '>50'} | "
              f"{r['trigram_rank'] or '>50'} | {'yes' if r['in_union_top_k'] else 'no'} |")
    hit = sum(r["in_union_top_k"] for r in results)
    e_hit = sum((r["embedding_rank"] or 99) <= k for r in results)
    t_hit = sum((r["trigram_rank"] or 99) <= k for r in results)
    sizes = [r["union_size"] for r in results]
    print(f"\nTop {k}: embedding {e_hit}/{len(results)}, trigram {t_hit}/{len(results)}, union {hit}/{len(results)}; "
          f"union size {min(sizes)} to {max(sizes)}.")


PICK_SQL = """{prefix}
SELECT row_to_json(t) FROM (
 (SELECT 'base' AS src, fdc_id, description, kcal_per_100g, 1 - (embedding <=> '{v}'::vector) AS similarity FROM usda_foods
  WHERE (data_type IS NULL OR data_type != 'branded_food') AND embedding IS NOT NULL ORDER BY embedding <=> '{v}'::vector LIMIT 1)
 UNION ALL
 (SELECT 'branded' AS src, fdc_id, description, kcal_per_100g, 1 - (embedding <=> '{v}'::vector) AS similarity FROM usda_foods
  WHERE data_type = 'branded_food' AND embedding IS NOT NULL ORDER BY embedding <=> '{v}'::vector LIMIT 1)) t;"""
EXACT = "SET enable_indexscan = off; SET enable_bitmapscan = off;"


def pick(rows, itype):  # the pipeline's choice: preferred pool by ingredient type, else the other
    by = {r["src"]: r for r in rows}
    first, second = ("branded", "base") if itype == "BRANDED" else ("base", "branded")
    return by.get(first) or by.get(second)


def index_check(label, run_labels):
    uses = collections.Counter()
    for rl in run_labels:
        for f in ("e2e.jsonl", "pass2.jsonl"):
            for r in run.load(os.path.join(HERE, "runs", rl, f)):
                comps = r.get("components", [r]) if r.get("status") == "ok" else []
                for c in comps:
                    uses.update((i["canonical_name"], i["type"]) for i in c.get("ingredients", []))
    names = sorted(uses)
    emb = run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                               "input": ["task: search result | query: " + n for n, _ in names]})["embeddings"]

    def one(i):
        vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
        return (pick(psql(PICK_SQL.format(prefix="", v=vec)), names[i][1]),
                pick(psql(PICK_SQL.format(prefix=EXACT, v=vec)), names[i][1]))

    with cf.ThreadPoolExecutor(run.WORKERS) as ex:
        pairs = list(ex.map(one, range(len(names))))
    diff = [(n, t, uses[(n, t)], a, b) for (n, t), (a, b) in zip(names, pairs) if a and b and a["fdc_id"] != b["fdc_id"]]
    out = {"runs": run_labels, "names": len(names), "uses": sum(uses.values()),
           "different": [{"name": n, "type": t, "uses": u, "default": a, "exact": b} for n, t, u, a, b in diff]}
    d = os.path.join(HERE, "runs", label)
    os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, "index.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{len(diff)}/{len(names)} distinct names ({sum(x[2] for x in diff)}/{sum(uses.values())} uses) "
          "get a different row from the default HNSW search than from an exact scan.\n")
    print("| Name | Type | Uses | Default search (kcal/100 g, similarity) | Exact scan (kcal/100 g, similarity) |")
    print("|---|---|---|---|---|")
    for n, t, u, a, b in sorted(diff, key=lambda x: -x[2]):
        print(f"| {n} | {t} | {u} | {a['description']} ({a['kcal_per_100g']:.0f}, {a['similarity']:.3f}) | "
              f"{b['description']} ({b['kcal_per_100g']:.0f}, {b['similarity']:.3f}) |")


if __name__ == "__main__":
    if sys.argv[1] == "recall":
        main(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 15)
    elif sys.argv[1] == "index":
        index_check(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
