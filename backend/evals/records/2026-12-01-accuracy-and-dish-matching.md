# Accuracy and Direct Dish Matching, 2026-12-01

Two questions on the [golden set](../cases/golden-cases.md), answered offline from recorded e2e runs (no model calls):

1. How close are the pipeline's calories to USDA Survey (FNDDS) values?
2. Would matching each pass-1 component straight to a Survey dish row (skipping pass 2) do better than pass 2?

Before this, direct dish matching had only been probed for match rate on hand-written names ([name probe](2026-11-30-name-probe.md)), never scored for calories or variance.

## Method

| Item | Value |
|---|---|
| Runs scored | `2026-11-30-golden-baseline`, `2026-12-01-e2e-snapshot` (current prompt), `2026-12-01-e2e-served` (served prompt); 3 repeats each. Results in `accuracy.md` in each [run folder](../quick/runs/) |
| References | [`golden-references.json`](../cases/golden-references.json): 15 components with a USDA Survey row, from 11 cases. Energy density (kcal per 100 g) for all; total kcal for the 5 with a stated amount or a count with a USDA unit weight |
| Density | Component kcal / pass-1 component grams x 100. Independent of portion size, so it measures composition and matching |
| Methods | `pipeline` (as recorded); `rescale+cooked` (H1 + H3 from the [hypotheses record](2026-12-01-variance-hypotheses.md)); `dish` (nearest Survey row by embedding for every component, kcal = row density x pass-1 grams); `dish-gated` (Survey row only when it shares a non-generic word with the dish name, else `rescale+cooked`) |
| Command | `python3 golden.py accuracy <label>` |

References measure agreement with USDA Survey, not true calories. Survey and SR Legacy disagree on banana by 8% (97 against 89 kcal per 100 g), which is about the floor for this comparison. Poha, raita, butter chicken, coconut chutney, jollof, carbonara and Shin Ramyun have no usable row and are not scored.

## Results

Recommended pipeline (`served` prompt with rescale and cooked matching) against the current pipeline and dish matching:

| Run, method | Density: median abs error | Density within 20% | Stated totals: median abs error | Case spread: median, worst |
|---|---|---|---|---|
| current prompt, pipeline (today's behaviour) | 12% | 8/14 | 3% | 17%, 351% |
| served prompt, rescale+cooked | 15% | 11/15 | 5% | 13%, 59% |
| served prompt, dish | 1% | 11/15 | 14% | 11%, 100% |
| current prompt, dish-gated | 1% | 10/14 | 24% | 9%, 173% |

The dish method's 1% is close to circular. When it finds the right row, that row *is* the reference, so its error is 0 by construction. What matters is how often it finds the wrong row, and how wrong that row is.

## Findings

1. **Direct dish matching is exact when it hits and badly wrong when it misses, and the miss is the same every run.** In most runs it picked the reference row, or a close variant, for banana, rice, okra, sambar, dosa, chai, naan, tacos and guacamole. Misses, with their density error:

   | Dish | Wrong row picked | Density error |
   |---|---|---|
   | Roti | "Whole wheat cereal, cooked" | 47 kcal/100 g, −84% |
   | Idli | "Black beans and white rice", or "Oysters, steamed" | +25% |
   | Dal | "Lentil curry" | −23% |
   | Ramyun | "Noodles, cooked" | Wrong row |
   | Fries | Fried from fresh (198), not restaurant (289) | Varies |

   The word-overlap gate rejected only the oysters. It accepted the wheat cereal for roti because both share "wheat". This repeats the name probe: similarity cannot tell right rows from wrong ones. Dish rows are worth using only through reviewed aliases (the [dish catalog plan](../../../docs/plans/dish-catalog.md)), not nearest-neighbour search.
2. **Dish matching moves variance to pass 1's grams, and the totals get worse.** Case spread is similar to the recommended pipeline (median 11% against 13%), but errors on stated totals grow (14 to 24% against 3 to 5%). The calories now depend entirely on pass 1's unit weights: idli 2 x 45 to 50 g against USDA 38 g (+32 to 48%), tacos 3 x 120 to 130 g against 105 g (+14 to 24%).
3. **The pipeline is accurate on simple foods and starches.** Rice, roti, naan and banana are within 0 to 8% on density. Idli is within 0 to 2% once pass 2 lists it in served form or the total is rescaled.
4. **Its density misses are systematic, not random,** so they repeat across runs and prompts:

   | Dish | Density error | Cause |
   |---|---|---|
   | Okra sabzi | +106 to +171% (122 to 160 kcal/100 g against 59) | Too much oil for the vegetable weight |
   | Chai | −52 to −65% | 165 g brewed tea and 35 g milk; Indian chai has more milk |
   | Dal | −15 to −37% | Plain cooked lentils with no tempering fat; USDA "Dal" is 145 kcal/100 g |
   | Tacos | −18 to −49% | Pass 2 leaves out cheese or under-weights tortillas |
   | Dosa | −28% with the served prompt; +52 to +92% with the current prompt and rescaling | The dry-rice-batter problem from the hypotheses record |
   | Sambar | +2 to +38% | No cause identified |

   Rescaling with the cooked filter fixes the size errors (tacos total −32% to +5%) but not these composition errors.
5. **The served prompt does not improve accuracy on its own.** Without rescaling and cooked matching, its density error is no better than the current prompt's (15% against 12%). Its ramyun component goes to 452 kcal per 100 g (+585%) through the dry branded rows. Accuracy improves only with all three changes together.

## What this means for the port order

The [hypotheses record](2026-12-01-variance-hypotheses.md) order stands: served prompt, cooked matching, rescaling. Direct dish matching by similarity should not replace pass 2. It is worth revisiting only with a reviewed alias table, which also needs reviewed unit weights (finding 2). The systematic misses in finding 4 are the next accuracy targets: fat in vegetable dishes and dal, milk ratio in chai, and taco composition.

## Limits

- 15 reference components, 5 with stated totals, 3 repeats per run; a single wrong row moves the medians.
- References are USDA Survey's US recipes; Indian home cooking differs (chai milk ratio, oil in sabzi). A gap here is a gap against USDA, not necessarily an error.
- Dish matching here uses pass-1 names as recorded; the real pass 1 could be prompted to name dishes for Survey lookup, which this does not test.
