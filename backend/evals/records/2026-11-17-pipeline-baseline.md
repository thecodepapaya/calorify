# Pipeline Baseline Evaluation, 2026-11-17

A first measurement of the meal-analysis pipeline as it is today: how much results vary on identical input, which stage causes it, and how good the USDA matches are.

Run with the standalone scripts in [`quick/`](../quick/). Raw results and the full generated tables are in [`quick/runs/2026-11-17-baseline/`](../quick/runs/2026-11-17-baseline/report.md).

## Summary

1. **Simple foods are stable and correct.** Single-ingredient inputs with a stated quantity (2 boiled eggs, 150 g rice, 1 banana, 1 guava) gave the same total on every run, and all 15 runs with a reference were inside it.
2. **Composite dishes vary a lot.** Across 13 inputs run 5 times each, the median calorie spread was 11% and the worst 68% ("bread with 2 omlettes": 289 to 572 kcal).
3. **Pass 2 causes most of that variance.** Given the identical component five times, pass 2 alone produced a 63% spread for an omelette and 95% for idli. Pass 1 is steadier: it always found the right components and kept stated counts, though 15 of 24 components varied in grams.
4. **Pass 2 does not agree with itself on what a component's weight means.** For "2 omelettes, 100 g each" it returned 100 g, 150 g and 200 g of egg. For cooked dishes it returns raw-style recipes whose weights add up to 1.2 to 1.4 times the component.
5. **Two USDA matches were wrong enough to matter.** Coconut matched ground veal or ground pork, and idli matched "Black beans and white rice". A correct row exists for both.
6. **Reported ranges are wide.** The min-to-max range averaged 50% to 70% of the nominal value for composite dishes.
7. **No failures.** All 305 model calls completed with finish reason `stop` and zero reasoning tokens. No match landed on a row without an energy value.

## Method

| Item | Value |
|---|---|
| Model, reasoning effort | `gpt-6-luna`, `none` |
| Embedding model | `embeddinggemma-2` |
| Cases | 13 text inputs, context `en-IN`, `IN`, `Asia/Kolkata` ([`cases/baseline-2026-11-17.cases.json`](../cases/baseline-2026-11-17.cases.json)) |
| Repeats | 5 per case |
| Model calls | 305 (65 pass 1, 240 pass 2); 274,202 input and 75,500 output tokens |
| USDA database | Local; non-branded rows fully embedded, branded rows partly |

Three evals:

- **End to end:** pass 1, then pass 2 per component, then USDA matching and calorie scaling. 65 runs.
- **Pass 2 on frozen components:** the 24 components from the first run of each case, each sent to pass 2 five more times. 120 runs. Pass 1 is not called, so any spread is pass 2's and USDA matching's.
- **USDA:** every distinct ingredient name the runs produced (147), plus the 115 name groups in `usda-resolver.cases.json`.

The scripts do not run the backend. Prompts, schemas, model and reasoning effort are read from the current source into `snapshot.json`; the request shapes, portion-to-grams rule, USDA query and calorie scaling are copies of `internal/analysis`. As a check, the copies were run on six stored analyses: five matched the stored totals, and one differed by 44 kcal because its sunflower-oil row has since been given its energy value.

Spread means `(max - min) / median` of nominal kcal over the five runs.

## End to end

| Input | Kcal per run | Median | Spread | Reference | In band |
|---|---|---|---|---|---|
| bread with 2 omlettes | 289, 572, 385, 467, 415 | 415 | 68% | | |
| 3 idli with sambar and coconut chutney | 437, 592, 393, 426, 375 | 426 | 51% | | |
| banana milkshake | 231, 248, 257, 253, 193 | 248 | 26% | | |
| 1 plate chicken biryani | 819, 836, 773, 855, 662 | 819 | 24% | | |
| 4 roti with dal | 652, 698, 708, 693, 785 | 698 | 19% | | |
| roti and sabzi | 422, 484, 467, 411, 420 | 422 | 17% | | |
| 6 roti, daal, rice, aloo sabzi and raita | 1481, 1463, 1444, 1329, 1319 | 1444 | 11% | | |
| dal rice | 497, 471, 454, 509, 488 | 488 | 11% | | |
| 2 aloo paratha with curd | 602, 587, 605, 630, 573 | 602 | 9% | | |
| 1 banana | 105, 105, 105, 107, 105 | 105 | 2% | 90 to 121 | 5/5 |
| 2 boiled eggs | 155 x5 | 155 | 0% | 136 to 174 | 5/5 |
| 150 g cooked white rice | 195 x5 | 195 | 0% | 185 to 205 | 5/5 |
| 1 guava | 102 x5 | 102 | 0% | | |

References are computed from a USDA row and its portion weights; the source is written in the case file. Only three cases have one, and all three are single-ingredient foods, so this says nothing about the accuracy of composite dishes.

## Pass 1

Pass 1 found every expected component in every run (24 of 24 components, 5 of 5 runs each) and never added or dropped one.

| Behaviour | Result |
|---|---|
| Stated counts kept ("4 roti", "2 omlettes", "3 idli") | Always, as `USER_STATED` |
| Portion kind | Same on every run for every component |
| Grams identical on all 5 runs | 9 of 24 components |
| Grams spread, remaining 15 components | 2% to 50%, median 14% |

Where it varies:

| Component | What varied | Values |
|---|---|---|
| Bread in "bread with 2 omlettes" | Unstated count | 2 slices three times, 1 slice twice |
| Omelette | Grams per omelette | 100 g four times, 60 g once |
| Idli | Grams per idli | 40 g three times, 50 g twice |
| Aloo paratha | Grams per paratha | 160 g three times, 180 g twice |
| Dal, when not quantified | Grams | 180, 200, 225 |
| Banana milkshake | Grams | 250, 275, 300 |

Two further observations:

- **Canonical names drift, but harmlessly at this stage.** Roti got five different canonical names in five runs. Pass 1 names are not used for USDA matching, so the only effect is on what pass 2 is told.
- **The count range is not used.** For an unstated count pass 1 returns a range, for example bread with value 1, minimum 1, maximum 2. The grams rule multiplies per-unit grams by the value only, so the reported range for that bread is 25 to 40 g and does not include two slices. All 10 `MODEL_INFERRED` countable portions in this run carried such a range.

## Pass 2 on frozen components

Median spread 9%, worst 95%. Components that are a single food (rice, eggs, banana, guava, yogurt) had 0% spread.

| Frozen component | Kcal per run | Spread | Cause |
|---|---|---|---|
| Idli, 120 g | 192, 192, 192, 346, 164 | 95% | Three runs kept idli as one ingredient; two split it. One split added 40 g of sesame seeds (229 kcal) |
| Omelette, 2 at 100 g | 205, 302, 396, 302, 302 | 63% | Egg weight was 100 g, 150 g or 200 g |
| Sambar, 180 g | 219, 136, 193, 162, 150 | 51% | Lentils 42 to 70 g; vegetables present in 3 of 5 runs |
| Coconut chutney, 35 g | 67, 52, 46, 54, 49 | 40% | Oil present in 4 of 5 runs; small base |
| Vegetable curry, 175 g | 242, 173, 256, 254, 250 | 33% | One run listed potato, cauliflower and peas; four used "Vegetables, mixed, cooked" |
| Banana milkshake, 300 g | 214, 280, 293, 275, 269 | 29% | Sugar present in 4 of 5 runs; milk 190 to 220 g |
| Aloo sabzi, 140 g | 181, 195, 186, 178, 231 | 28% | Four different potato names resolving to four rows |
| Dal, 180 g | 182, 182, 177, 205, 221 | 24% | Oil, onion and tomato present in 1 of 5 runs |

Three patterns behind these:

- **Ingredient weights do not add up to the component.** The ratio of ingredient grams to component grams was 0.54 to 1.05 for the omelette, 0.62 to 0.69 for aloo paratha, and 1.2 to 1.4 for roti, dal and biryani. Pass 2 sometimes describes the cooked dish and sometimes the raw recipe with its water, and nothing reconciles the two.
- **Optional ingredients come and go.** Cooking oil, sugar, onion and tomato appear in some runs and not others for the same component.
- **Names for the same ingredient differ.** Oils got 20 different canonical names. All resolve to rows of 884 to 892 kcal per 100 g, so oil names cost nothing; potato and egg names do change the row.

Of 414 ingredients returned, 77 were `PINCH` seasonings and 40 were water. Both add output tokens and no calories.

### Which stage causes the end-to-end spread

| Input | End-to-end spread | Pass 2 alone, on its components |
|---|---|---|
| bread with 2 omlettes | 68% | Omelette 63%, bread 11% |
| 3 idli with sambar and coconut chutney | 51% | Idli 95%, sambar 51%, chutney 40% |
| banana milkshake | 26% | 29% |
| roti and sabzi | 17% | Roti 16%, sabzi 33% |
| 4 roti with dal | 19% | Roti 14%, dal 13% |

A component's spread and a meal's spread are not the same quantity, so these do not subtract. They do show that pass 2 alone, on fixed input, produces spreads of the same size as the end-to-end ones. Pass 1 adds to it in the omelette case, through the unstated bread count and the one 60 g omelette.

## USDA matching

147 distinct ingredient names were produced. Similarity ranged from 0.736 to 0.938, median 0.885.

Wrong matches, judged by reading all 147:

| Name from pass 2 | Matched row | Similarity | Effect |
|---|---|---|---|
| Coconut, meat, raw | Veal, ground, raw | 0.779 | 197 instead of 354 kcal per 100 g. "Nuts, coconut meat, raw" and "Coconut, fresh" exist |
| Coconut, meat, fresh, grated | Pork, fresh, ground, cooked | 0.777 | 297 instead of 354 |
| Idli, rice and black gram, steamed | Black beans and white rice | 0.736 | 160 instead of 128. A Survey row "Idli" exists |
| Rice and black gram, fermented batter, steamed | Black beans and white rice | 0.763 | Same |
| Mustard seed | Mustard (the condiment) | 0.832 | 69 instead of 508; amounts are under 1 g |
| Curry leaves, raw | Pumpkin leaves, raw | 0.832 | Negligible |
| Herbs, mint, raw | Parsley, raw | 0.800 | Negligible |

Approximate matches that change the value a little:

| Name from pass 2 | Matched row | kcal per 100 g |
|---|---|---|
| Bread, roti, whole wheat, cooked | Bread, whole wheat, toasted | 279, against 299 for the roti row |
| Potatoes, flesh and skin, cooked | Potatoes, flesh and skin, raw | 77, against 87 boiled |
| Rice, white, long-grain, cooked | Rice, white, long-grain, parboiled, unenriched, cooked | 123, against 130 |
| Vegetables, mixed, cooked | Classic mixed vegetables, cooked, from restaurant | 100; the row already includes fat, and pass 2 adds oil separately |
| Beans, urad dal, mature seeds, cooked | Beans, black turtle, mature seeds, cooked, boiled, with salt | 130 |

Other results:

- **Name drift:** grouping names by the text before the first comma gives 60 ingredients; 21 of them resolved to more than one row. The costly ones are rice (123 to 370, because one run named raw rice), onions (38 to 123), potatoes (77 to 126) and chicken (197 to 239).
- **Low similarity as a signal:** nine names scored under 0.80. Four are the coconut and idli mismatches, one is the mint mismatch, and four are spice blends mapped to curry powder or turmeric. No exact match scored under 0.80. Two wrong matches scored 0.832, so a floor would catch the material errors in this sample but not every error.
- **Rows without an energy value:** none matched. Sunflower and canola oil now resolve to their corrected rows at 884.
- **Resolver name groups:** in 44 of 115 groups every term resolved to the same row. These groups mix colloquial and formal names ("toor dal", "split pigeon pea"), so this is a harder test than the names pass 2 produces.

## Timing

| Stage | Calls | Median | 90th percentile | Median output tokens |
|---|---|---|---|---|
| Pass 1 | 65 | 2.8 s | 4.2 s | 216 |
| Pass 2 (per call) | 240 | 2.5 s | 5.5 s | 159 |

End-to-end wall time had a median of 5.5 s and a maximum of 14.4 s. Six runs were in flight at a time and nothing was stored, so treat these as indicative.

## What this suggests

In order of effect on variance:

1. **Make pass 2 account for the component's weight.** Either state in the prompt that ingredient grams describe the dish as eaten and must sum to the component, or scale the ingredients to the component's grams after the call. This addresses the omelette and the 1.2 to 1.4 ratios.
2. **Stop pass 2 from choosing between "keep whole" and "split".** Idli was one ingredient three times and a recipe twice. A dish that has its own USDA row could be matched directly; this is the recipe-table idea in the [latency plan](../../../docs/plans/meal-analysis-latency-optimization.md).
3. **Fix unit weights for countable foods.** Omelette at 60 or 100 g and idli at 40 or 50 g are pass-1 guesses for foods that have USDA portion weights.
4. **Use the count range**, or drop it from the schema. Today an unstated count's uncertainty is not in the reported range.
5. **Add a similarity floor near 0.80 as a flag.** It would have caught coconut and idli here. What to do on a flagged match is a separate decision.

## Not covered

- Images, and locales other than `en-IN`.
- Accuracy of composite dishes. There are no sourced references for them yet.
- Clarification questions and the final response.
- Whether reasoning effort `none` is worse than the default. This run only measured `none`.
- Five repeats understate the true spread, and 13 cases are a small sample. The numbers show where the variance is, not its exact size.

## Re-running

From `backend/evals/quick/`, with the compose services running and `OPENAI_API_KEY` set or present in `backend/.env`:

```bash
./dump_snapshot.sh                 # refresh prompts and schemas from the source
python3 run.py e2e <label> 5       # live: 13 pass-1 calls and about 24 pass-2 calls per repeat
python3 run.py pass2 <label> 5     # live: about 24 pass-2 calls per repeat
python3 run.py usda <label>        # no model calls
python3 run.py report <label>      # prints the tables as Markdown
```

`run.py` copies pipeline behaviour instead of importing it. If the request shape, grams rule, USDA query or scaling changes in `internal/analysis`, update the marked copies in `run.py`.
