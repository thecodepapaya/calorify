# Variance Hypotheses H1 to H4, 2026-12-01

Tests four fixes for calorie variance on the [golden set](../cases/golden-cases.md), without changing Go code. The reference is the [2026-11-30 golden baseline](2026-11-30-golden-baseline.md). The Go pipeline is unchanged; every variant lives in the eval scripts.

| Id | Hypothesis | How it was tested |
|---|---|---|
| H1 `rescale` | Scaling pass-2 ingredient grams so they sum to the pass-1 component grams removes pass 2's size variance | Offline on recorded runs ([`variants.py`](../quick/variants.py)) |
| H2 `served` prompt | Telling pass 2 to make grams add up, and to describe ingredients as served (cooked rice, cooked lentils, not dry grain plus water), makes it obey the sum and stops dry-weight errors | Live, with the eval-only prompt [`pass2-served.txt`](../quick/prompts/pass2-served.txt) |
| H3 `cooked` | USDA matching that will not give a "cooked" name a raw, dry or unprepared branded row removes the ramyun-type outliers | Offline: top 10 base and top 5 branded rows per name, re-picked by state |
| H4 `units` | Fixed USDA per-unit grams for countable foods (idli 38 g, roti 40 g, egg 50 g, ...) remove pass 1's unit-weight variance | Offline on recorded pass-1 components |

Raw runs, reports and variant scores: [`quick/runs/2026-12-01-*`](../quick/runs/) (`score.md` in each), plus [`score.md`](../quick/runs/2026-11-30-golden-baseline/score.md) for the baseline.

## Method

| Item | Value |
|---|---|
| Model, reasoning effort | `gpt-6-luna`, `none`; snapshot refreshed, unchanged |
| Pass 2 on frozen components | The baseline's 26 frozen components, 5 repeats each, current prompt (`p2-snapshot`) and `served` prompt (`p2-served`), both run the same day |
| E2E | 14 cases x 3 repeats with each prompt (`e2e-snapshot`, `e2e-served`) |
| Model calls | 503 recorded (130 + 129 + 124 + 120); 483,000 input and 167,000 output tokens. One `served` call failed validation (ramyun egg `EXACT` without `per_unit_grams`) |
| Scoring | Each run scored under 7 offline combinations; spread is `(max - min) / median` of nominal kcal |

Noise floor: the same 26 components with the same prompt gave a median pass-2 spread of 13% on 2026-11-30 (3 repeats) and 20% today (5 repeats). Differences of a few points in a median are noise; worst case, mean and the per-item tables are more telling.

## Results

Pass 2 on frozen components (26 items, 5 repeats):

| Prompt | Variant | Median | Mean | Worst | Items over 25% |
|---|---|---|---|---|---|
| current | as-is | 20% | 29% | 175% | 11 |
| current | rescale | 16% | 30% | 209% | 10 |
| current | rescale + cooked | 16% | 29% | 209% | 10 |
| served | as-is | 17% | 22% | 73% | 10 |
| served | rescale | 16% | 20% | 73% | 8 |
| served | rescale + cooked | 17% | 19% | 69% | 8 |

End to end (14 cases, 3 repeats):

| Prompt | Variant | Median | Mean | Worst | Cases over 25% |
|---|---|---|---|---|---|
| current | as-is | 17% | 44% | 351% | 6 |
| current | rescale + cooked + units | 12% | 24% | 89% | 5 |
| served | as-is | 39% | 34% | 77% | 8 |
| served | rescale + cooked | 13% | 23% | 59% | 6 |

Ingredient grams within ±10% of the component: 79 of 130 component runs with the current prompt, 112 of 129 with `served`.

## Findings

1. **H1 rescaling alone is not safe.** It halves some spreads (dosa 30% to 3% on the baseline, full English 25% to 10%) but makes dry-ingredient dishes worse. When pass 2 lists batter or dry grain ("Rice, white, raw 52 g" for a dosa, "Rice, flattened, dry 80 g" for poha), scaling to the plate weight multiplies the dry grain: dosa e2e 41% to 70%, poha 7% to 26%, and median poha 484 to 781 kcal. It also ties calories to pass 1's weight, so pass-1 variance now reaches the total. Use it only together with H2, as a safety net, with a guard (factor outside 0.25 to 4 is skipped; it caught the palak component at 1 g).
2. **H2 works for what it targets.** The model mostly obeys the sum (above), and the dry-weight cases collapse: poha 97% to 12%, idli 175% to 28%, dosa ingredient sums all 1.00. Mean and worst spread drop (pass 2 29% to 22%, worst 175% to 73%). The median does not move, because H2 exposes the next cause (finding 4). It also lowers some levels: dosa from 260 to 163 kcal median, idli 2 pieces about 100 kcal. No accuracy references exist for these, so check against USDA before adopting.
3. **H3 removes the ramyun-type outliers.** Worst e2e 351% to 89% on the current prompt. With `served`, ramyun is consistently wrong instead of random: every run matched branded dry "INSTANT NOODLES" (478 kcal/100 g) and "RAMEN NOODLE SOUP" (442), about 2,600 kcal for one packet; H3 brings it to about 300 to 600. Pasta "dry, cooked" also moves from the dry row (371) to cooked (157). One side effect: "Ginger, cooked" moves from raw ginger to pickled ginger. It changed only 3 to 8 names per run, all in the intended direction apart from ginger.
4. **The largest remaining source is USDA row choice for near-identical names.** "Pork, bacon, back, cooked, pan-fried" matched "Pork, bacon, rendered fat" (898 kcal/100 g) in some runs and "Canadian bacon" (146) in others, a swing of about 500 kcal on the full English. "Plantains, ripe, cooked" matched the raw row (123) and "ripe, fried" matched green fried (309). The earlier wrong rows remain: "Idli, steamed" matched "Oysters, steamed", coconut matched ground veal. Optional fats (oil in dal, butter on naan) account for most of the rest: dal 6% to 36% under `served` comes only from oil being listed or not.
5. **H4 has little effect.** On frozen components it cannot change spread (the component is fixed). End to end it helps only where the component stays whole (tacos 19% to 7% with rescale, banana 2% to 0%); idli is usually split into rice and lentils, so the table never applies. It shifts levels where pass 1's unit was far from USDA (full English 1,458 to 924 kcal through 8 g bacon slices). Not worth building before H2 and H3.

## Recommendation

Port to Go in this order, and re-run this comparison after each:

1. Pass-2 prompt rules 4 and 6 from [`pass2-served.txt`](../quick/prompts/pass2-served.txt).
2. Cooked-state USDA matching (top-k, state check, same-food check, margin 0.08), with ginger-type misses reviewed.
3. Rescaling in `utils.go` with the 0.25 to 4 guard, logging the factor.

Next hypothesis to test: name-to-row stability (finding 4), for example normalising canonical names or a reviewed table for frequent ingredients (bacon, plantain, idli, coconut), and a rule for when to list cooking fat.

## Limits

- 3 e2e repeats and 5 pass-2 repeats show direction, not exact sizes; the day-to-day difference on identical inputs was 7 points of median.
- Variance only. The level shifts in findings 1, 2 and 5 need accuracy references before any is called better.
- H3 re-picks from the top 15 rows; production returns one base and one branded row, so the Go version needs a top-k query.
