# Dish Catalog Plan

Status: idea, from a brainstorm on 2026-11-30, reviewed the same day by seven independent reviewers (section 7). Nothing built, no decisions final. Not ready to build until the decisions in section 8 are made.
Scope: matching pass-1 components to known dishes without similarity judgement at request time.
Related: [latency plan L3](meal-analysis-latency-optimization.md#l3-pass-2-recipe-table) (recipe table, which this would replace or narrow), [USDA Survey Recipes](usda-survey-recipes.md), [USDA raw data guide](../../backend/docs/usda-raw-data-guide.md), [USDA reranking](usda-reranking.md) (shortlist plus Jev pick for ingredient rows).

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

Full record: [dish name probe](../../backend/evals/records/2026-11-30-name-probe.md). The plain dish name found the right Survey row for 9 of 10 dishes; adding alternative names did worse (8 by highest score, 5 by vote), because descriptive alternatives find US look-alikes or raw ingredients. Indexing Survey alternative names does not fix it, and no similarity cutoff separates right matches from dishes with no row.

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

## 7. Review findings, 2026-11-30

Seven reviewers (design, codebase accuracy, scope, naive reader, implementation readiness, structure, inventive) read this plan independently. Verdict: the direction holds, but exact lookup is not yet shown to be deterministic. Golden cases for measuring this: [`backend/evals/cases/golden-cases.md`](../../backend/evals/cases/golden-cases.md).

Blockers:

| Id | Finding |
|---|---|
| B1 | **The lookup key drifts.** Pass 1 wrote roti under 5 canonical names in 5 runs. Exact lookup can hit on one run and miss on the next, flipping the component between the catalog value and a pass-2 value: new variance. The probe used hand-written names, so it does not measure this. The only normaliser (`normalizeName` in `cmd/usda`) is in `package main` and drops non-Latin characters |
| B2 | **No modification detector.** `ComponentDTO` has no field for "extra ghee" or "no peanuts"; `origin` describes quantity. Pass 1 may write "Dal with ghee" (a miss), "Dal" (a hit that drops the change), or split the ghee out. Options: a pass-1 field, keyword rules, or let a modifier kept in the name cause a natural miss (check on stored outputs) |
| B3 | **Hit output undefined.** `Pass2DTO`, `UsdaEnriched`, tier-2 clarifications and the dashboard expect ingredients and one `PASS_2` row per component; `origin` has no catalog value. Suggested: a hit is one ingredient pointing at the dish row (what pass 2 returns when it keeps idli whole), plus a per-component source marker |
| B4 | **No success targets.** No target for spread (baseline: 11% median, 68% worst), hit rate per component and per meal, hit/miss consistency across repeats, or an accuracy guard |

Major findings:

- **Cheaper fixes first.** Rescaling pass-2 ingredient grams to the component's grams was the baseline's first recommendation and was never tried; it alone explains the omelette's 63% spread, and it helps misses too. Then prompt rules (keep single foods whole; oil and sugar only when stated), median of 3 pass-2 runs, and whether `seed` or `temperature` is accepted. Without these numbers, question 1 in section 8 cannot be answered. The [golden set baseline](../../backend/evals/records/2026-11-30-golden-baseline.md) (2026-11-30) supports this: the largest spreads came from pass-2 grams on single components (idli 58%, chutney 41%, roti 23%) and a raw-versus-cooked branded match (ramyun), not from stated modifications.
- **Storage.** A catalog table in the USDA database is wiped by `--expunge` or blocks it; the app database cannot reference the USDA database; `fdc_id` can change between releases. Suggested: a reviewed file in git, loaded into memory at start (like `clarifications_i18n.json`), failing start on unresolved references. An empty file switches it off.
- **Portion precedence.** A single default weight makes min equal max, so clarifications never fire for hits. Suggested: user-stated wins; otherwise, for text, the catalog's min/typical/max replaces the model's guess; for images, keep pass-1 grams. Separately, `PortionDTO.Grams()` ignores the count range (a small fix needing no catalog).
- **Expected gain not estimated.** A hit removes only pass-2 variance; pass-1 grams varied in 15 of 24 baseline components. Replaying stored pass-1 outputs against a draft catalog, with stored pass-2 results for misses, estimates the gain with no live calls.
- **Scope.** 50 to 100 hand recipes is 12 to 50 hours. Version 1 can cover only the eval-case dishes; the worst offenders (idli 95%, omelette 63%, sambar 51%, chutney 40%) all have Survey rows.
- **Hand recipes** repeat the raw-versus-cooked trap ([recipes plan](usda-survey-recipes.md) section 6); each needs a recorded cooked yield.
- **Consistent bias replaces noise.** A wrong entry is a systematic error that a variance metric reports as success. Check each entry's kcal per 100 g against the baseline's pass-2 median before approval.
- **Alias integrity.** Aliases unique across entries (checked at load); a never-alias list for generic words (curry, sabzi, rice); brand names are misses; the normaliser is versioned with the catalog; each entry has a default variant (omelette "NS as to fat").
- **Review queue.** Missed names are already in `meal_analysis.decomposed_component`, so a query or `cmd/` tool is enough. LLM drafting is a live call and needs approval each time; drafts stay apart from approved entries.
- **Observability.** Span attributes for hits and misses, and a catalog version stamped on each analysis.
- **Docs.** L3 still lists embedding-similarity lookup as decided. If the catalog is adopted, this plan becomes canonical for dish matching and L3 shrinks to a lever entry.

Ideas raised by reviewers, undecided: a folding key for spellings (aa to a, dh to d, doubled letters, plurals) applied to aliases and lookups; aliases harvested from what pass 1 actually wrote; family templates (sabzi = vegetable + oil fraction, raita = curd + addition); a pass-1 enum of catalog keys if flip rates stay high (revisits a rejected idea). All reviewers: defer CoFID; if used, never load it into `usda_foods`, where it would enter every embedding search.

Suggested staging, each stage measurable:

| Stage | Work | Live calls |
|---|---|---|
| 0 | Replay stored pass-1 outputs (65 baseline, 33 dev) against a throwaway alias list: hit rate, hit/miss consistency, whether modifiers survive in names, projected spread. Decides go or no-go | No |
| 1 | Gram rescale and prompt sum rules, measured on the golden set | Yes, approved |
| 2 | Catalog file, loader, normaliser, alias checks; Survey-row entries for eval dishes only | No |
| 3 | Lookup between pass 1 and pass 2; hit as one ingredient; source marker; telemetry | No |
| 4 | Golden-set run, catalog against baseline | Yes, approved |
| 5 | Miss-queue tool; hand recipes with cooked yields | Drafting needs approval |

## 8. Open questions and decisions

1. Accept the catalog trade-off (review time for deterministic matching), or first measure the cheaper fixes (stages 0 and 1)?
2. Lookup key and normaliser: `name`, `canonical_name` or both; folding rules; where the shared helper lives.
3. Modification signal: pass-1 field, name as detector, or keyword rules; whether a `preparation_method` conflict or a brand forces a miss.
4. Hit contract: one ingredient, source marker, `origin` and `similarity` values, display name from pass 1.
5. Portion precedence by origin and input type, with a per-entry min/typical/max band.
6. Storage: git file, reference key (`fdc_id` now, USDA codes later).
7. Acceptance targets: spread, hit rate, hit/miss consistency, accuracy guard.
8. Version 1 scope: eval-case dishes only, or the full seed list; whether single-ingredient Survey rows (roti) count as hits.
9. Alias coverage must match what pass 1 actually writes, which only stored analyses show.
10. Using the catalog as the `usda` eval gold set would let it grade itself; that eval is also ingredient-to-row, not dish-to-row.
11. Entry shape (2026-12-01): one fixed value per dish, or a family with a few attributes and fixed defaults (dal: lentil type, tempering fat none, light or heavy). Families absorb the assumed-fat variance (butter, oil) with one default per attribute, but each template is more to write and review.
12. Matching (2026-12-01): exact alias lookup, which hits or misses safely but misses spelling variants; or a Jev Choice over a retrieved shortlist ([USDA reranking plan](usda-reranking.md)), which catches variants but adds a pick that can be wrong. Roti matched wheat cereal (−84%) when its row was not in the shortlist. A stable wrong match is acceptable only if it is close; that one was not.
13. Order of entries without usage logs: dishes the evals show vary most (idli, dosa, sambar, chutney, dal, roti, oily sabzi, chai), then the seed list in section 3, then the miss queue once real users arrive.
