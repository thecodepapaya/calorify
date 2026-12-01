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

```text
text  ──► LLM: what is in the meal (names, generic names, stated amounts)
photo ──► LLM with vision: what is in the meal, and what it looks like (count, container, how full)
      ──► embedding and lexical candidate search                        ~0.1 s
      ──► one Jev round: dish or USDA row, grams, fat, preparation,     ~0.3 to 0.6 s
          stated or not, branded, optional ingredients
      ──► code: grams x kcal per 100 g, ranges, clarification triggers
dishes without a confident match ──► pass 2, with Jev's rows and grams rescaled to the component
display text ──► separate call, alongside
```

- **Decided (2026-12-01): photos keep an LLM call first, then Jev, in sequence.** Jev's image support is not production-ready.
- **Decided (2026-12-01): calories stay with the USDA database.** Jev never estimates calories directly. Its direct estimates were the most consistent option tested (2% spread), but consistently wrong is not acceptable (idli +90%, tacos −37%).
- **For a matched dish, the wait is the extraction call plus about 0.4 s,** against about 7 s today. The extraction call becomes nearly all of the wait, so its output length is the main lever left.
- **In the simulation on recorded runs, this shape cut golden spread a lot.** Median fell from 18% to 11% and mean from 41% to 21%. Jev found a dish row for 69% of components (Jev evals, finding 9).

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
