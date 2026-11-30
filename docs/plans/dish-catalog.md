# Dish Catalog Plan

Status: idea, from a brainstorm on 2026-11-30. Nothing built, no decisions final. Paused before the Goldfish review.
Scope: matching pass-1 components to known dishes without similarity judgement at request time.
Related: [latency plan L3](meal-analysis-latency-optimization.md#l3-pass-2-recipe-table) (recipe table, which this would replace or narrow), [USDA Survey Recipes](usda-survey-recipes.md), [USDA raw data guide](../../backend/docs/usda-raw-data-guide.md).

## 1. Why

Goal: variance first, accuracy second.

Matching a component to a Survey dish by embedding similarity (L3) has no accept rule (L3 M1): right and wrong matches score alike, and dishes with no Survey row still return a nearest row. A probe on 2026-11-30 (section 4) confirmed this. The catalog moves the judgement from every request to a one-time review per dish.

## 2. Working hypothesis

- **Catalog entry per dish**: its USDA Survey row, or a recipe written from USDA base foods where no row exists; reviewed aliases; a default unit weight (idli about 40 g).
- **Matching**: after pass 1, normalise the component name and look it up exactly among the aliases. No similarity score, no cutoff.
- **Hit**: the dish's values. **Miss**: pass 2, as today; the missed name is logged and becomes the next review item.
- **User-stated modifications** ("extra ghee", "no peanuts"): pass 2. Rule still to be accepted (L3 M7).
- **Drafting**: an LLM proposes aliases, unit weights and mappings offline; the user approves each.

## 3. Seed list

There are no usage logs yet. `meal_analysis` stores every input and pass-1 output, so logs exist from the first real user; the local dev database has 33 analyses and 34 distinct component names (roti under 5 names, raita under 3).

| Source | Size | Work |
|---|---|---|
| Indian dishes already in Survey (Dal, Sambar, Idli, Dosa, Upma, roti, paratha, puri, naan, three biryanis, curries, Palak Paneer, Channa Saag, Samosa, Pakora, Chutney, sweets, chai) | about 38 | Aliases and unit weights only |
| Everyday basics that already match well (rice, egg, milk, banana, curd) | about 30 | Same |
| Dish names counted across Indian restaurant menus | as needed | Frequency across menus ranks what to add next; the spelling variants become aliases |
| Home staples that menus miss (lauki sabzi, poha, khichdi, plain dal, curd rice) | 50 to 100 | Need hand-written recipes; about 15 to 30 minutes each |

Menu calorie values are for accuracy references in evals (a band per dish across restaurants), not catalog values: restaurant food is richer than home food, menus give calories per serving without grams, and often no macros. Restaurant and branded meals (L3 M6) could use them directly later. Check each source's terms; scraping aggregators is usually against them.

## 4. Evidence: name probe, 2026-11-30

[`backend/evals/quick/name_probe.py`](../../backend/evals/quick/name_probe.py), no OpenAI calls. 12 dishes, 3 to 4 names each, written by hand, not by pass 1. Non-branded rows were fully embedded. Results: [`runs/2026-11-30-name-probe/results.json`](../../backend/evals/quick/runs/2026-11-30-name-probe/results.json).

| Rule, 10 dishes with a Survey row | Right |
|---|---|
| Plain dish name only | 9 (miss: omelette, an L3 M2 variant) |
| Highest score across all names | 8 |
| Most names agreeing | 5 |

- Descriptive alternatives find US look-alikes or raw ingredients: "Steamed white rice cake" to "Rice cake" (392 kcal per 100 g against idli's 128), "Savory semolina porridge" to raw semolina.
- Embedding "description; alternative name" lifts the right row but not past the wrong one (idli 0.692 to 0.765 against "Rice cake" at 0.814).
- Dishes with no Survey row scored up to 0.830; right matches from 0.782. No cutoff separates them.
- Survey alternative names are not clean names: about 1,693 of 9,647 are scope notes ("NS as to fat added"), and some are single ingredients ("cheese" on 81 dishes, "dried beans" on Idli).
- A word-overlap accept rule (dish name shares a word with the row) accepted 8 right rows, rejected both no-row dishes, rejected rajma chawal (safe), and accepted the omelette variant. Weak: biryani passed on "chicken", not "biryani".

## 5. Rejected

| Idea | Reason |
|---|---|
| Embedding match with a similarity cutoff | Right and wrong scores overlap (section 4) |
| Alternative names from pass 1, combined by max or vote | Made matching worse (section 4) |
| Pass 1 judging whether a dish is in USDA | Pass 1 has never seen the USDA list; its answer is another varying guess |
| Classical ML (rules or a tagger) for pass 1 | Ambiguous "with", compound dish names, Hinglish, images; a tagger needs labelled data |
| Splitting additions into components; signed components | Recorded in [L3](meal-analysis-latency-optimization.md#decided-user-2026-11-17) |
| Restaurant menu calories as catalog values | Section 3 |

## 6. Other food composition sources

European food composition databases, as alternatives or second sources for dishes USDA lacks (not checked for current versions or licences):

| Database | Country | Recipes | Licence |
|---|---|---|---|
| CoFID (McCance and Widdowson's) | UK | Yes; includes South Asian dishes as eaten in the UK | Open Government Licence |
| Fineli | Finland | Yes | CC BY 4.0 |
| NEVO | Netherlands | Yes | Free with registration |
| BLS | Germany | Yes | Historically paid; check |
| Ciqual | France | No ingredient lists | Open |
| Frida | Denmark | Limited | Free |
| Open Food Facts | Global | Label ingredients only (branded) | ODbL |

Asian and African databases (same caveat). Most are small, cover raw ingredients rather than dishes, and ship as PDF or Excel. The FAO/INFOODS site links to most national tables.

| Database | Region | Size | Dishes | Licence |
|---|---|---|---|---|
| IFCT 2017 (NIN) | India | about 530 foods | No, raw foods only | Paid; declined |
| INDB | India | about 1,000 recipes | Yes | No licence file; declined |
| Bangladesh FCT 2013 (FAO/INFOODS) | Bangladesh | about 380 foods | A few | Free |
| Pakistan, Sri Lanka tables | South Asia | Small | Few | Pakistan's dates from 2001 |
| Standard Tables of Food Composition, 8th edition (MEXT) | Japan | about 2,500 foods | Some prepared dishes | Free |
| Korean Food Composition Table (RDA) | Korea | about 3,000 foods | Yes, Korean dishes | Free |
| China Food Composition Tables (China CDC) | China | Large | Some | Paid book |
| HPB nutrient database | Singapore | A few thousand items | Yes, hawker dishes including Indian ones (prata, briyani, thosai) | Free to search; reuse terms unclear |
| ASEAN, MyFCD, INMU | Southeast Asia | Medium | Some | Mixed formats |
| West African FCT 2019 (FAO/INFOODS) | West Africa | about 1,000 foods | Some mixed dishes | Free |
| Kenya FCT 2018 (FAO) | Kenya | about 800 foods | Some recipes | Free |
| Tanzania FCT | Tanzania | about 400 foods | Few | Free |
| SAFOODS (SAMRC) | South Africa | Large | Yes, recipes | Paid licence |

None matches USDA Survey's combination of cooked dishes, ingredient recipes, portion weights and structured download. For Indian home food, the outside options are CoFID's South Asian dishes and Singapore's hawker dishes; otherwise recipes written from USDA base foods.

Each source has its own codes and energy definitions; use one source per dish and record it, rather than mixing values. Expanding to a region means a source and catalog entries for that region. INDB and IFCT were declined on 2026-11-16.

## 7. Open questions

1. Accept the catalog trade-off (user review time for deterministic matching), or keep L3's similarity matching?
2. Seed with Survey dishes and basics only, or require recipes for missing home staples before it is useful?
3. Add CoFID as a second source?
4. Alias coverage: aliases must cover what pass 1 actually writes, which only stored analyses show.
5. Whether the catalog's reviewed mappings become the gold set for the `usda` eval.
