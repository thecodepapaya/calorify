"""Hypothesis variants, scored offline on recorded golden runs (no model calls).

Each variant changes how recorded model output becomes calories; none of them
exists in internal/analysis yet. Used by `golden.py score`.

  rescale  H1  Scale pass-2 ingredient grams so they sum to the pass-1 component
               grams (nominal, min and max separately). Skipped, and counted, when
               the factor is outside GUARD, which usually means pass 1 or pass 2
               described something else (a 1 g component, a whole pot).
  cooked   H3  USDA matching that respects preparation state: when the canonical
               name says cooked, skip rows that say raw/dry and branded rows that
               do not say cooked, within MARGIN similarity of the original pick.
  units    H4  Fixed per-unit grams (USDA portions, UNIT_GRAMS) for countable
               EXACT components and ingredients, replacing the model's guess.

The prompt variant (H2) is not here: it changes the model call, so it is a
recording option (`golden.py pass2|e2e --prompt served`).
"""
import concurrent.futures as cf, json, re, subprocess

import run

GUARD = (0.25, 4.0)
MARGIN = 0.08

# Per-unit grams from USDA Survey portions (the same rows golden.cases.json cites).
# Left out on purpose: naan (44 g quarter vs 177 g whole), dosa (filled vs plain),
# anything sold by volume or weight.
UNIT_GRAMS = [
    (["banana"], 126, "fdc 2709224 Banana, raw: 1 banana"),
    (["roti", "chapati", "chapatti", "chappatti", "phulka"], 40, "fdc 2707713 roti, medium"),
    (["idli", "idly"], 38, "fdc 2708346 Idli: 1 item"),
    (["chai", "tea"], 240, "fdc 2710506 Tea, hot, with milk: 1 cup"),
    (["egg"], 50, "fdc 2707154 Egg, whole, boiled or poached: 1 egg"),
    (["taco"], 105, "fdc 2708519 Taco, corn tortilla, chicken: 1 regular"),
    (["sausage"], 35, "fdc 2706190 Sausage, NFS: 1 piece"),
    (["bacon", "rasher"], 8, "fdc 2705885 Bacon, cooked: 1 medium slice"),
    (["toast"], 25, "fdc 2707599 Bread, white, toasted"),
]

COOKED = {"cooked", "boiled", "steamed", "fried", "roasted", "baked", "grilled", "prepared", "sauteed", "stewed",
          "braised", "poached", "scrambled", "toasted", "simmered", "microwaved", "broiled", "stir"}
RAW = {"raw", "dry", "dried", "uncooked", "unprepared", "dehydrated"}


def words(s):  # "non-fried" and "uncooked"-style negations must not read as cooked
    s = re.sub(r"\bnon[- ]?[a-z]+", " ", s.lower())
    return set(re.sub(r"[^a-z ]", " ", s).split())


def state(text):
    w = words(text)
    if w & COOKED:
        return "cooked"
    if w & RAW:
        return "raw"
    return None


# ---- H4 units -------------------------------------------------------------------

def unit_grams(name, canonical):
    for aliases, g, _ in UNIT_GRAMS:
        if run.has_alias(f"{canonical} {name}", aliases + [a + "s" for a in aliases]):
            return g
    return None


def fix_units(portion, name, canonical):
    """Return a copy of an EXACT portion with the table's per-unit grams, or the portion unchanged."""
    if portion["kind"] != "EXACT":
        return portion
    g = unit_grams(name, canonical)
    if g is None:
        return portion
    return {**portion, "per_unit_grams": g, "per_unit_min_grams": g, "per_unit_max_grams": g}


# ---- H3 cooked-state matching -------------------------------------------------------

TOPK_SQL = """
SELECT row_to_json(t) FROM (
 (SELECT 'base' AS src, fdc_id, data_type, description, kcal_per_100g, kcal_present,
         1 - (embedding <=> '{v}'::vector) AS similarity
  FROM usda_foods WHERE (data_type IS NULL OR data_type != 'branded_food') AND embedding IS NOT NULL
  ORDER BY embedding <=> '{v}'::vector ASC LIMIT 10)
 UNION ALL
 (SELECT 'branded' AS src, fdc_id, data_type, description, kcal_per_100g, kcal_present,
         1 - (embedding <=> '{v}'::vector) AS similarity
  FROM usda_foods WHERE data_type = 'branded_food' AND embedding IS NOT NULL
  ORDER BY embedding <=> '{v}'::vector ASC LIMIT 5)) t;
"""
_topk = {}


def topk(names):
    todo = [n for n in dict.fromkeys(names) if n not in _topk]
    if not todo:
        return
    emb = run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                               "input": ["task: search result | query: " + n for n in todo]})["embeddings"]

    def one(i):
        vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
        out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                             input=TOPK_SQL.format(v=vec), capture_output=True, text=True, check=True).stdout
        return [json.loads(l) for l in out.splitlines() if l]

    with cf.ThreadPoolExecutor(run.WORKERS) as ex:
        for n, rows in zip(todo, ex.map(one, range(len(todo)))):
            _topk[n] = rows


def pick(canonical, itype, cooked_aware):
    """The pipeline's pick (top base or top branded by type, falling back to the other), optionally state-aware."""
    rows = _topk[canonical]
    first, second = ("branded", "base") if itype == "BRANDED" else ("base", "branded")
    pool = [r for r in rows if r["src"] == first] + [r for r in rows if r["src"] == second]
    if not pool:
        return None
    orig = pool[0]
    if not cooked_aware or state(canonical) != "cooked":
        return orig

    def ok(r):
        s = state(r["description"])
        if r["src"] == "branded":
            return s == "cooked"
        return s != "raw" or bool(words(r["description"]) & COOKED)

    if ok(orig):
        return orig
    head = re.sub(r"[^a-z]", "", canonical.split(",")[0].lower()).rstrip("s")  # "Noodles" -> "noodle"
    near = [r for r in pool if r["similarity"] >= orig["similarity"] - MARGIN and ok(r)
            and head and head in r["description"].lower()]
    for r in [r for r in near if state(r["description"]) == "cooked"] + near:
        return r  # an explicitly cooked row first, then one with no stated state
    return orig


# ---- scoring ---------------------------------------------------------------------------

def ingredient_grams(ing, use_units):
    """Grams triple for a recorded ingredient. New records carry the raw portion; old ones only grams."""
    raw = ing.get("portion")
    if raw is None:
        return list(ing["grams"])
    if use_units:
        raw = fix_units(raw, ing["name"], ing["canonical_name"])
    return list(run.grams(raw))


def score_component(rec_comp, variant):
    """kcal triple and rescale factor for one recorded component under a variant (set of names)."""
    comp = rec_comp["component"]
    portion = fix_units(comp["portion"], comp["name"], comp["canonical_name"]) if "units" in variant else comp["portion"]
    cg = run.grams(portion)
    ings = rec_comp["ingredients"]
    gs = [ingredient_grams(i, "units" in variant) for i in ings]
    sums = [sum(g[k] for g in gs) for k in range(3)]
    factor = cg[1] / sums[1] if sums[1] else None
    guarded = False
    if "rescale" in variant and factor is not None:
        if GUARD[0] <= factor <= GUARD[1]:
            fs = [cg[k] / sums[k] if sums[k] else 1 for k in range(3)]
            gs = [[g[k] * fs[k] for k in range(3)] for g in gs]
        else:
            guarded = True
    kcal = [0, 0, 0]
    for ing, g in zip(ings, gs):
        if "cooked" in variant:
            row = pick(ing["canonical_name"], ing["type"], True)
            per100 = row["kcal_per_100g"] if row else 0
        else:
            per100 = ing["kcal_per_100g"]
        for k in range(3):
            kcal[k] += round(per100 * g[k] / 100)
    return kcal, factor, guarded


def prefetch(records):
    names = [i["canonical_name"] for r in records for c in components_of(r) for i in c["ingredients"]]
    topk(names)


def components_of(rec):
    if rec.get("status") != "ok":
        return []
    return rec["components"] if "components" in rec else [rec]


# ---- dish matching: pass-1 component straight to a USDA Survey row, no pass 2 ---------------

DISH_SQL = """
SELECT row_to_json(t) FROM (
  SELECT fdc_id, description, kcal_per_100g, 1 - (embedding <=> '{v}'::vector) AS similarity
  FROM usda_foods WHERE data_type = 'survey_food' AND embedding IS NOT NULL
  ORDER BY embedding <=> '{v}'::vector ASC LIMIT 1) t;
"""
# Words that say nothing about which dish it is; a gated match must share some other word.
GENERIC = {"cooked", "fried", "with", "plain", "prepared", "steamed", "grilled", "style", "indian", "south", "homemade",
           "sauce", "fresh", "white", "whole", "made", "without", "bowl", "home", "recipe", "restaurant", "from",
           "added", "fat", "and", "the", "nfs", "type", "spicy", "instant", "boiled", "baked", "roasted", "chicken",
           "beef", "pork", "vegetable", "vegetables", "meat", "rice", "cheese", "egg", "eggs", "potato", "potatoes"}
_dish = {}


def dish_rows(names):
    todo = [n for n in dict.fromkeys(names) if n not in _dish]
    if not todo:
        return
    emb = run.post(run.OLLAMA + "/api/embed", {"model": run.SNAP["embedding_model"],
                                               "input": ["task: search result | query: " + n for n in todo]})["embeddings"]

    def one(i):
        vec = "[" + ",".join(f"{x:.6f}" for x in emb[i]) + "]"
        out = subprocess.run(["docker", "exec", "-i", "usda_db", "psql", "-U", "user", "-d", "usda_db", "-At"],
                             input=DISH_SQL.format(v=vec), capture_output=True, text=True, check=True).stdout
        return json.loads(out.strip()) if out.strip() else None

    with cf.ThreadPoolExecutor(run.WORKERS) as ex:
        for n, row in zip(todo, ex.map(one, range(len(todo)))):
            _dish[n] = row


def dish_accepted(comp, row):
    """Gate: the Survey row shares a non-generic word (plural-tolerant) with the component's names."""
    def ws(t):
        return {w.rstrip("s") for w in words(t) if len(w) >= 3} - {g.rstrip("s") for g in GENERIC}
    return bool(ws(comp["canonical_name"] + " " + comp["name"]) & ws(row["description"]))


def score_dish(rec_comp, gated, fallback=("rescale", "cooked")):
    """kcal triple and the row used (None when the gate fell back to pass 2)."""
    comp = rec_comp["component"]
    row = _dish.get(comp["canonical_name"])
    if row is None or (gated and not dish_accepted(comp, row)):
        return score_component(rec_comp, set(fallback))[0], None
    return [round(row["kcal_per_100g"] * g / 100) for g in run.grams(comp["portion"])], row
