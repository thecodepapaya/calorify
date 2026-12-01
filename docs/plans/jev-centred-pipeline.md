# Jev-Centred Pipeline Plan

In progress (2026-12-01). Redesign meal analysis so that one LLM call extracts what is in the meal, Jev (TypeSafe's decision model) makes every closed decision in one round, and code does the arithmetic. The aim is lower latency without giving up variance-first.

Related:

- [Meal-analysis pipeline](../../backend/docs/meal-analysis-pipeline.md): current behaviour and design history.
- [USDA reranking](usda-reranking.md): Jev summary and row choice.
- [Jev evals record](../../backend/evals/records/2026-12-01-jev-evals.md): the evidence.
- [Dish catalog](dish-catalog.md)
- [Latency plan](meal-analysis-latency-optimization.md)

## 1. Why

Variance comes first ([design history](../../backend/docs/meal-analysis-pipeline.md#design-history)). Latency is the reason for this redesign. Where the time goes today, measured on the local golden runs (6 cases at a time, so indicative):

| Stage | Wall time | Output tokens |
|---|---|---|
| Pass 1 | 2.7 s | about 160 |
| Pass 2 (calls in parallel; the slowest sets the time) | 4.3 s | about 230 per call |
| USDA lookup | about 0.1 s | - |
| Whole meal | about 7 s | - |

Most of that time is spent generating output tokens that Jev or code could replace:

- **Portion numbers** (count, grams, min, max, grams per piece) are 30% of pass 1's output and 62% of pass 2's.
- **Display text** (meal name, quantity, tip, health reason) is 23% of pass 1's output and does not affect calories.

## 2. Principles

1. **Jev saves time only where it removes LLM output, or a whole LLM call, from the path the user waits on.** A Jev call added in sequence costs a round trip.
2. **Count rounds, not questions.** All questions in a request run in parallel. A round costs about 0.33 s on a reused connection and 0.51 s on a new one; model time is about 13 ms (your test). 200 questions cost about the same as one.
3. **Put every decision that does not depend on another into the same round,** and keep chains of rounds short.
4. **Give Jev the user's own words.** The LLM's rewrite carries its run-to-run variance into Jev's answers (Jev evals, finding 3).
5. **Code reads expected values, medians or probabilities, never the single most likely option.** Identical Jev calls differ slightly.
6. **Code does all arithmetic.**

## 3. What the LLM outputs today, by kind

| Kind | Fields | Jev? |
|---|---|---|
| Closed choices | meal type, health score, preparation method, portion kind, user-stated or inferred, branded or base, the USDA row | Directly |
| Numbers the model makes up | counts, grams per unit, min and max, ingredient grams | As a Choice over a gram scale or over USDA portions (section 5) |
| What is in the meal | component names, generic names for search | No; stays with the LLM |
| Ingredient lists for dishes without a match | pass 2 | No; skipped only when a dish is matched |
| Display text | meal name, quantity, tip, health reason | No, but it can leave the path the user waits on (a parallel call, or a later update) |

## 4. Target shape

High-level design of the whole system after the redesign: [jev-centred-pipeline.excalidraw](jev-centred-pipeline.excalidraw). Open it with the Excalidraw VS Code extension or at excalidraw.com. Lanes show who does what (LLM, code, Jev, data). Each box carries a worked example, "2 idlis with coconut chutney and a cup of sambar": idli and sambar match Survey dish rows, and coconut chutney has no right row, so it takes the fallback. The same example is written out in [Worked example](#worked-example) below. Today's pipeline is in the [pipeline doc](../../backend/docs/meal-analysis-pipeline.md#pipeline-overview).

| Part | Handles | Never handles |
|---|---|---|
| LLM | What is in the meal, generic names for search, stated amounts, what a photo shows, ingredient lists for unmatched dishes, display text | Calories, row choice, unstated portion numbers |
| Jev | Every closed choice: dish or USDA row, grams over a fixed scale, stated or not, branded, fat level, optional ingredients, portion eaten, meal type, health score | Open text, calories, images (not production-ready) |
| Code | Candidate search, confidence gates, medians and ranges, all arithmetic, clarification triggers | Judgement calls |
| USDA database | Calories and macros per 100 g | - |

The wait is extraction plus one Jev round for a matched dish. An unmatched dish adds pass 2 and a second Jev round. Open choices in this shape are marked in section 6: the quantity method (decision 2), the dish-row policy (3), display text (6) and partial eating (7).

- **Decided (2026-12-01): photos keep an LLM call first, then Jev, in sequence.** Jev's image support is not production-ready.
- **Decided (2026-12-01): calories stay with the USDA database.** Jev never estimates calories directly. Its direct estimates were the most consistent option tested (2% spread), but consistently wrong is not acceptable (idli +90%, tacos −37%).
- **For a matched dish, the wait is the extraction call plus about 0.4 s,** against about 7 s today. The extraction call becomes nearly all of the wait, so its output length is the main lever left.
- **In the simulation on recorded runs, this shape cut golden spread a lot.** Median fell from 18% to 11% and mean from 41% to 21%. Jev found a dish row for 69% of components (Jev evals, finding 9).

### Worked example

The diagram's steps as text, for "2 idlis with coconut chutney and a cup of sambar" (country IN, 08:30). The kcal come from local USDA rows. The idli piece weight (38 g) is the USDA Survey portion. Two inputs are illustrative: Jev's probabilities and the 240 g for a cup of sambar.

| Step | Who | Example |
|---|---|---|
| Input | App | The text, with country, locale and time; or a photo of the plate |
| 1. Extraction | LLM | idli, count 2 (stated); coconut chutney, amount not given; sambar, "a cup" (stated). No guessed numbers. For a photo it describes the plate: "2 idlis on a steel plate, small bowl of white chutney, katori of sambar ¾ full" |
| Display text | LLM, in parallel | Name "South Indian breakfast", quantity, and a tip. Off the path the user waits on |
| 2. Candidate search | Code (Ollama embeddings, pgvector, lexical) | Shortlists from the dish, base and branded pools. Coconut chutney's shortlist holds only the fruit "Chutney" row (246 kcal per 100 g) and raw coconut, plus "None of these" |
| 3. Jev round 1 | Jev, one request | Rows: idli to Idli 0.91, sambar to "Sambar, vegetable stew" 0.88, coconut chutney to "None of these" 0.72. Chutney grams: median 40 g (p10 20 g, p90 75 g). Sambar "a cup": 240 g. Stated: yes 0.99. Branded: no 0.98. Fat level: medium. Meal type: breakfast 0.94 |
| 4. Confident dish row? | Code | Idli and sambar use their dish rows. Coconut chutney has none, so it takes the fallback |
| 5. Pass 2 (fallback only) | LLM | Coconut chutney: grated coconut 25 g, roasted chana dal 8 g, green chilli 2 g, a pinch of salt |
| 6. Jev round 2 | Jev | One row per ingredient: coconut to "Nuts, coconut meat, raw" 0.86; chana dal to "Chickpeas, mature seeds" 0.64; chilli to "Peppers, hot chili, green" 0.93 |
| 7. Arithmetic | Code | Idli: 2 × 38 g × 1.28 = 97 kcal. Sambar: 240 g × 0.86 = 206 kcal. Chutney: 35 g of ingredients gives 120 kcal; rescaled to Jev's 40 g that is 137 kcal, range 69–257. Meal about 440 kcal |
| 8. Ask a question? | Code | The chutney range is wide on a calorie-dense item, so ask "How much chutney?" (1 tbsp, 2 tbsp, small bowl). At most 2 questions |
| Output | Postgres, app | The result and question go to `meal_analysis` and `llm_call`; the app polls for the result |

Without step 4's gate, the coconut chutney would get the fruit chutney row: 246 kcal per 100 g, with no coconut in it. Jev evals finding 8 records that harmful miss.

## 5. Quantities with Jev

Proposal (2026-12-01): Jev estimates grams as a Choice over a gram scale, fine at low weights and coarser at high ones. Guidance from the discussion and the evals:

- **Grams as served:** cooked, with its water. The USDA row must be in the same state, or the raw-vs-cooked error returns.
- **Only for amounts the user did not state.** "200 g" or "2 idlis" come from extraction.
- **For countable foods, keep the count separate from the weight per piece.** Asking Jev for the total and dividing by the count gave 7% error on 8 items. Asking per piece gave 32%, with idli at 80 g against USDA's 38 g.
- **One fixed scale for every question,** with a steady ratio between steps, including below 10 g where cooking fats sit. The 31-step scale and your list performed about the same; the 10-level Score was worst.
- **Read the median of the answer, or the expected value.** The median did better against references (21% against 34%) because answers carry long tails.
- **Take the range from the 10th and 90th percentiles.** A wide range on a high-calorie item is the trigger for a clarification question.
- **The alternative is a second round over the picked row's USDA portions** (count x portion in one Choice). It costs about 0.3 s more. It gave the lowest median spread (6%) in the simulation.

## 6. Open decisions

1. **Extraction contract.** What the LLM outputs per item, for text and for photos: names, generic names, stated amounts. Does it also estimate counts and sizes the user did not state, or leave every estimate to Jev? For photos it must describe what it sees, because Jev cannot look.
2. **Quantity method.** Options:
   - Jev grams (scale, median or expected value, totals for countable foods).
   - USDA portions in a second round.
   - Pass 1's grams, which were more accurate on pieces but less consistent.

   Separately: how to correct Jev's bias on piece weights.
3. **Dish-row policy.** Whether a close substitute counts as a match for a dish with no Survey row (jollof to tomato rice, raita to a yogurt dip), and how to catch harmful picks (coconut chutney to fruit chutney).
4. **Row choice settings.** State, row text and "none" handling: [USDA reranking](usda-reranking.md) decisions 3 to 5.
5. **Fallback for dishes without a match.** Pass 2 with Jev's rows and rescaling. Optionally the median of 3 pass-2 runs, which cut spread from about 20% to 5–7% at three times the pass-2 tokens.
6. **Display text.** A separate call alongside, or a later update the app polls for.
7. **Partial eating.** "Only ate half" is not applied reliably today. Where does it go in the new shape: a Jev fraction question, or extraction?
8. **Latency budget,** and the round trip from the production server to TypeSafe. The 0.33 s was measured from a development machine.
9. **Extraction model.** A smaller, cheaper model would shorten the extraction call, but output length is the bigger lever, and a small model may add variance. Compare a slimmed prompt on two or three small models against the golden set for time, spread and cost. Prices change, so check them when deciding.

## 7. Next steps

1. Decide the extraction contract (decision 1).
2. Measure a slimmer extraction call with the eval scripts, on the current model and two or three small ones (decision 9). This needs approval for live model calls.
3. Measure the round trip to Jev from the production server.
