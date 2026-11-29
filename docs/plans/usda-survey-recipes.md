# USDA Survey Recipes Plan

Status: design agreed 2026-11-17; DDL not written. Open points in section 8.
Scope: storing the recipes of USDA Survey (FNDDS) dishes in the USDA database, and the `cmd/usda` changes that load them.
Related: [latency plan L3](meal-analysis-latency-optimization.md#l3-pass-2-recipe-table) (the feature that reads this table), [USDA Database Tool](../../backend/docs/usda-database.md), [USDA raw data guide](../../backend/raw_data/usda-raw-data-guide.md).

## 1. Purpose

Expand a matched Survey dish into its ingredients. Later, the reverse: "which dishes use X". This is a new item, outside the active evals scope.

## 2. Source data

Only Survey dishes have recipes, under `inputFoods`. Foundation's `inputFoods` are lab samples; SR Legacy has none. Counts below were measured on 2026-11-17 against the archives in `backend/raw_data/` (Survey 2024-10-31, Foundation 2026-04-30, SR Legacy 2018-04).

| Item | Count |
|---|---|
| Dishes with a recipe | 5,431 |
| Ingredient lines | 18,584 |
| Lines whose `ingredientCode` is an `ndbNumber` (SR Legacy or Foundation food) | 14,370 |
| Lines whose `ingredientCode` is a `foodCode` (another Survey dish, a nested recipe) | 4,214 |
| `ndbNumber` lines that resolve to nothing: fortification entries, e.g. 51 "Vitamin D as ingredient", 33 "Iron as ingredient", 32 "Folic acid as ingredient", at fractions of a gram | 217 |
| `foodCode` lines that resolve to nothing | 0 |

Nesting depth of dishes, following `foodCode` lines: 0 levels for 2,854 dishes, 1 for 730, 2 for 1,027, 3 for 335, 4 for 406, 5 for 78, 6 for 2. No cycles. Nested lines are sub-recipes, not pass-1 components: "Vegetable oil, NFS" and "Puerto Rican seasoning with ham" in the beef stew, "Curry sauce" in Lentil curry.

Each line has `ingredientCode`, `ingredientDescription`, `ingredientWeight` (grams, before cooking), `amount`, `unit`, `portionCode`, `retentionCode` and `sequenceNumber`.

## 3. Decisions

| Decision | Rationale |
|---|---|
| One row per ingredient line, keyed by dish `fdc_id` and sequence number | Plain joins to `usda_foods`, recursive CTEs for nested dishes, and an index for the reverse query. Speed did not decide it (section 5) |
| Link a line to its ingredient by code, not by description or embedding | Codes are USDA's stable identifiers. Embeddings reintroduce the preparation-state trap; exact text breaks when descriptions are reworded (section 4) |
| Add `ndb_number`, `food_code` and a source-release column to `usda_foods` | `usda_foods` stores neither code today, so no line can be resolved. The release column (for example `foundation_food_2026-04-30`, built from the archive name) records where each row came from |
| When a code exists in both Foundation and SR Legacy, use Foundation; otherwise use whichever has it | Follows USDA's newer data. With this rule, no line resolved to a different food (section 4) |
| Drop `usda_dataset_version` and `usda_resolver_fallback_foods` | The fallback table is read by no code. `usda_dataset_version` is used only by `cmd/usda` for skipping loaded archives and for the `status` line; the release column replaces it |
| Stale lines are cleared by `--expunge`, not by `--force` | Upserts cannot remove lines a new release drops. `--expunge` (added 2026-11-17) empties the USDA tables after typed confirmation and re-reads every archive |
| Deletes only on the user's express request | Recorded in [backend/AGENTS.md](../../backend/AGENTS.md); `--expunge` is the only deleting path |

DDL is written by the user; `cmd/usda` changes are tooling and may be written on request.

## 4. Linking: how a line finds its ingredient

A line has two ends. The dish end is free: `inputFoods` sits inside the dish's record, so its `fdc_id` is known at ingest. The ingredient end needs a link, because USDA gives only `ingredientCode`.

### Options considered

| Option | Result |
|---|---|
| A. Store the raw code, resolve at query time | Cannot work alone: `usda_foods` has no code columns to join on |
| B. Resolve to an `fdc_id` at ingest | Survey must load after Foundation and SR Legacy. A partial reload (only a new Survey archive) cannot resolve without the codes in the database |
| C. Add the code columns to `usda_foods` | Chosen. Works for any reload order and makes A or B possible |

`fdcId` is assigned by USDA per published record and, as far as is known, can change when a record is revised. That is why recipes reference `ndbNumber` and `foodCode`, and why links are built on those.

### Codes are not unique across datasets

`ndbNumber` is unique within each dataset, but 190 codes appear in both Foundation (363 codes) and SR Legacy (7,793). A later release can add more rows for the same code. Hence the Foundation-first rule.

### Foundation-first, measured on the 14,370 `ndbNumber` lines

| Result | Lines |
|---|---|
| Resolved text identical to the line's text | 11,771 |
| Resolved to the Foundation version of the same food (14 foods, e.g. "Apricots, raw" to "Apricot, with skin, raw") | 2,250 |
| Wording differs only ("Bread, white, commercially prepared" vs "... (includes soft bread crumbs)") | 132 |
| Unresolved | 217 |
| Different food | 0 |

Resolving SR Legacy first was worse: "Apples, honeycrisp" resolved to "Apples, raw, golden delicious". Foundation has honeycrisp under the same code.

### Alternatives rejected

- **Exact description match.** 98% of lines (18,235) match some row's description exactly, 1,810 of them ambiguously. Rejected because a rename between archive releases breaks the match; Survey and Foundation are released separately.
- **Embedding match with a high cutoff.** Rejected as the primary method. Raw and cooked white rice score above 0.9 against each other ([pipeline doc](../../backend/docs/meal-analysis-pipeline.md), known limitations), so a cutoff does not stop "Lentils, cooked, boiled" matching dry lentils at about 3x the calories. It is also less deterministic and makes ingest depend on Ollama.

## 5. Shape: one row per line

Example, Dal (`fdc_id` 2707427). Column names are illustrative, not DDL:

| dish_fdc_id | seq | ingredient_code | description | grams | source_release |
|---|---|---|---|---|---|
| 2707427 | 1 | 16070 | Lentils, mature seeds, cooked, boiled, without salt | 96 | survey_food_2024-10-31 |
| 2707427 | 2 | 1003 | Butter oil, anhydrous | 4 | survey_food_2024-10-31 |
| 2707427 | 3 | 2047 | Salt, table | 0.8 | survey_food_2024-10-31 |

The alternative was one row per dish with the lines in a JSONB array.

| Concern | JSONB per dish | Row per line (chosen) |
|---|---|---|
| Re-ingest drops a line | Array replaced, line gone | Old row stays; needs `--expunge` |
| One dish's recipe | One row | Index range scan |
| Nested expansion | Unpack JSONB at each level | Recursive CTE |
| Reverse query | Full scan or GIN index | Plain index on the ingredient code |

Speed: both are well under 1 ms for one dish; the table (about 18,600 lines) fits in memory, and an analysis already spends seconds in model calls. Correctness on re-ingest and query ergonomics are the real differences.

### Re-ingest and stale rows

`--force` upserts, so it misses three cases:

1. A line dropped by a new release keeps its row.
2. A recipe that shrinks after renumbering keeps its tail rows.
3. A dish given a new `fdc_id` keeps all its old lines, and its old row in `usda_foods` stays searchable.

`--force` now prints that rows missing from the new archives are kept and that `--expunge` gives a clean database. Filtering by release and a current-line flag were considered and not chosen.

## 6. Cooked weight versus recipe weight

Recipe grams are weights before cooking; a user's portion is weighed after. Scaling a portion against the raw recipe total treats water that boiled off as food eaten.

| Dish | Raw total | Ingredient kcal | Dish kcal/100 g | Implied cooked weight | 300 g portion: dish value | 300 g portion: scaled to raw total |
|---|---|---|---|---|---|---|
| Sambar, vegetable stew | 1,289 g (474 g water) | 996 | 86 | about 1,158 g | 258 kcal | 232 kcal (10% low) |
| Beef stew with potatoes, Puerto Rican style | 1,320 g (474 g water) | 1,537 | 220 | about 700 g | 660 kcal | 349 kcal (47% low) |
| Dal | 101 g | 146 | 145 | 101 g | 435 kcal | 434 kcal |

- Matching ingredients does not fix this: water is 0 kcal but still takes 37% of a sambar portion instead of about 30%.
- The gap appears only where raw ingredients or added water change weight in cooking. Dal and Lentil curry use cooked ingredients and have none.
- Scaling against the implied cooked weight (ingredient kcal sum divided by dish kcal per 100 g) gives the dish value.
- `retentionCode` is the fraction of a nutrient that survives cooking. It mostly affects vitamins, not macros.
- USDA's dish values do not consistently use either dataset. Of 122 single-ingredient dishes whose code is in both, the dish's kcal is closer to SR Legacy in 55, to Foundation in 45, and equal in 22. Where the linked row's value differs from the one USDA used, the ingredient sum drifts from the dish total even with correct proportions: Coconut oil is 895 kcal/100 g as a dish, 892 in SR Legacy and 833 in Foundation (7% low).

## 7. `cmd/usda` changes

Done (2026-11-17):

- `--expunge` on `ingest` and `setup`: typed confirmation, one `TRUNCATE` of the tables in `expungeTables` that exist, then every archive is re-read. Rejected on other commands.
- `--force` prints the `--expunge` reminder.

To do, after the DDL:

- Read `ndbNumber`, `foodCode` and `inputFoods`; write the codes, the source release and the recipe lines.
- Replace the `usda_dataset_version` skip check and the `status` "active dataset" line with the source-release column.
- Add the recipe table to `expungeTables`. A table referencing `usda_foods` that is not listed makes `--expunge` fail rather than empty it silently.
- Report unresolved lines in `status`, so a broken link shows up as a count.

## 8. Open points

1. **DDL** (user): table name; which source fields to keep (`amount`, `unit`, `portionCode`, `retentionCode`); whether to store a resolved `fdc_id` as well as the raw code; foreign keys to `usda_foods`, given 217 unresolved lines; indexes for the reverse query; types, given that `foodCode` is a string in the JSON while `ingredientCode` is a number.
2. **Migration changes** (user): `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` for the new `usda_foods` columns and `DROP TABLE IF EXISTS` for the two dropped tables, so the migration stays repeatable.
3. **Unresolved lines**: keep them with a null link, or skip them.
4. **Source of the totals** (L3 Q4): when a dish is expanded, do calories come from the dish's per-100 g value, or from the ingredient sum scaled against a cooked weight?
5. **Cooked weight**: USDA records it per dish in `foodAttributes` as "Moisture change: -10%" (sambar; beef stew -47.1%; 976 dishes non-zero). Cooked weight = raw recipe total × (1 + change). Decide whether to keep it as a column.
6. **Foundation versus SR Legacy values**: where a linked row's value differs from the one USDA used, the ingredient sum drifts from the dish total (section 6). Decide whether that is acceptable or whether totals always come from the dish.
7. **Nested recipes** (L3 C1): one level covers 730 dishes fully; 1,848 nest two or more levels (section 2). Decide whether to expand one level and treat deeper sub-recipes as single ingredients, or expand fully.

8. **Dish hits before pass 2** (latency L3): pass 1 → match the component to a dish → on a hit use the dish's macros, else pass 2. Undecided: how a match is accepted (L3 M1) and how user modifications are handled. Additions can be split into their own components; removals, substitutions, preparation changes and partial amounts cannot, and "any modification forces pass 2" is the only rule that covers all of them. Before deciding, measure offline on stored analyses: the hit rate, and how often components are modified. Parked until the evals are done.

Settled after review (2026-11-17):

- **Skip check**: a partial load is fixed by re-running; ingest is idempotent.
- **Re-embedding cost** after `--expunge` (about 13,600 non-branded foods): accepted.
