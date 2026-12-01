# USDA Reranking Plan

Idea (2026-12-01), not started. Replace the pipeline's top-1 embedding match with a shortlist from embedding and lexical search, reranked by a decision model (Jev) that picks the closest row.

Related: [meal-analysis pipeline](../../backend/docs/meal-analysis-pipeline.md) (current matching and design history), [dish catalog](dish-catalog.md) (exact alias lookup for dishes), [candidate recall record](../../backend/evals/records/2026-12-01-usda-candidate-recall.md), [variance hypotheses](../../backend/evals/records/2026-12-01-variance-hypotheses.md), [accuracy record](../../backend/evals/records/2026-12-01-accuracy-and-dish-matching.md).

## 1. Why

Variance comes first: inconsistent calories erode trust more than inaccurate ones, and a consistent error is easier to diagnose and fix (design history in the [pipeline doc](../../backend/docs/meal-analysis-pipeline.md#design-history)).

After the 2026-12-01 fixes to pass 2 (served-state prompt, rescaling), USDA row choice is the largest remaining source of variance:

| Pipeline name | Rows it lands on (kcal/100 g) |
|---|---|
| Pork, bacon, back, cooked | Rendered fat (898) in some runs, Canadian bacon (146) in others |
| Plantains, ripe, cooked / fried | Raw (123), or green fried (309) |
| Idli, steamed | Oysters, steamed (65) |
| Coconut, meat, raw | Ground veal (197) |
| Milk, whole, fluid | Buttermilk |
| Wheat flour, whole grain | Oat flour |
| Noodles, instant, cooked | Branded dry instant noodles (478) |

What has been tried:

- **Similarity cutoffs** cannot separate right rows from wrong ones; their scores overlap (2026-11-17, 2026-11-30).
- **The word-list cooked filter** (H3) fixed ramyun and pasta, but sent "Ginger, cooked" to pickled ginger. It is a keyword heuristic.

## 2. Evidence

From the [candidate recall record](../../backend/evals/records/2026-12-01-usda-candidate-recall.md):

- **The right row is usually in the candidates.** For 11 of 13 wrongly matched names it is in the embedding top 15, and for 9 of those in the top 4. The rows are there; the top-1 pick is what fails.
- **Some wrong rows are search misses.** The non-branded query runs on the shared HNSW index at `ef_search` 40 and filters branded rows afterwards. Coconut and idli lose their nearest row this way. The candidate search must be wide or exact.
- **Lexical recall depends on the query string.** Whole-string trigram added nothing. Head-word similarity finds roti, and full-text search finds ramen soup only if "ramen" is in the query.
- **Two misses are out of reach of any search over the current strings:** roti from "Roti, whole wheat, cooked" (embedding rank 18), and instant noodles (rank 44).

## 3. Proposal

```mermaid
flowchart LR
  I["Ingredient: name, canonical_name, type, component context"] --> E["Embedding top K, wide or exact search"]
  I --> L["Lexical top K: head-word similarity or full text"]
  E --> U["Shortlist: union, plus 'none of these'"]
  L --> U
  U --> J["Jev Choice: probability per row"]
  J --> C{"Confidence at or above threshold?"}
  C -->|yes| R["Use the picked row; cache the decision"]
  C -->|no| F["Fallback: decision 5"]
```

Code still does all the arithmetic; Jev only chooses a row. Its answer is a probability for each candidate, and code turns that into a pick the same way every time. A wrong pick is then fixed by a threshold, a cache entry or a candidate rule, not by re-prompting.

## 4. Jev in brief

Jev is TypeSafe AI's "System One" model ([introduction](https://docs.typesafe.ai/introduction), [System One](https://docs.typesafe.ai/concepts/system-one), [models](https://docs.typesafe.ai/models)). It writes no text. A request (`POST /v1/systemone`) carries a `state` (text, JSON or images) and a map of named questions. Jev answers each question in parallel and in isolation; one question cannot see another's answer.

| Question type | Returns |
|---|---|
| [Choice](https://docs.typesafe.ai/primitives/choice) | One of up to 255 options, with a probability for each and a confidence |
| [Score](https://docs.typesafe.ai/primitives/score) | A probability for each of 2 to 10 levels, and their weighted mean |
| [Noul](https://docs.typesafe.ai/primitives/noul) | The probability that a yes/no statement is true |
| [Box](https://docs.typesafe.ai/primitives/box) | An image region (Jev 1.14) |

- **Cost and limits:** $0.042 per million input tokens; output is free. Default context is 64k tokens per request and 32k per question. Latency is not published. Tests on 2026-12-01 measured about 13 ms of model time plus the network round trip: 331 ms per request on a reused connection, 513 ms on a new one, and 368 ms for 200 questions in one request. Questions in one request run in parallel, so the cost is per round of questions, not per question.
- **Not suited for:** writing text, code, or explanations of its reasoning. The docs advise splitting questions that need extended reasoning or weigh several factors.
- **Images:** [image support](https://docs.typesafe.ai/images) and Box are switched off by default; the docs call them not yet ready for production.
- **Repeat stability:** the docs make no statement that the same input gives the same answer. Measured: identical requests differ by up to 0.04 to 0.05 in probability. Calibration is claimed across groups of predictions, not for each answer. The `jev-latest` alias moves when a new release ships, so a pinned version such as `jev-1.14.0` is needed.

History here: in 2026-09 the first LangGraph plan had a `jev|openai` provider switch for the meal model. It was cut ("skip the jev part"), and the notes from then record that Jev cannot generate text. That rules it out as the main model, not as a decision step beside it.

## 5. Open decisions

1. **Candidate sources and K.** Embedding search: the partial non-branded index (dropping the shared index so the planner cannot choose it), separate branded and non-branded tables, a higher `ef_search`, pgvector iterative scans, or an exact scan of the 13,588 non-branded rows. Not a Foundation-only search: too few rows, and most cooked forms are in SR Legacy and Survey. Lexical search: head-word word similarity, full text, or neither. K for each, and whether both pools (base and branded) always go in. With both pools in the shortlist, the row pick decides branded vs base, and `ingredient_type` could leave pass 2. That saves about 5 output tokens per ingredient, so it does not help latency. A separate branded question is reliable only with the user's text (100% on 859 pairs).
2. **Query strings.** `canonical_name` only, or also the display name and the pass-1 component name. The ramyun row needs "ramen", which only a generic name supplies.
3. **What the state holds.** The ingredient alone, so the same name always gets the same row and decisions can be cached. Or the ingredient with its component and meal context: better on ambiguous names (UK back bacon), but the same name can map differently and caching gets weaker. The country is a middle option. It has few values, so caching by name and country still gives one row per name per country. It helps with regional meanings (UK back bacon and chips; Indian curd and atta), and with steering users outside the US away from US branded rows. Tested 2026-12-01: country with description rows 71% (name only: 74%); country with data source and kcal had the best stake-weighted accuracy (56%).
4. **Option text.** The row description only, or also data type and kcal/100 g. kcal could help reject rendered fat for bacon, and could also bias the pick.
5. **Low confidence or "none of these".** Fall back to today's embedding top-1, mark the ingredient as unresolved (no calories), or ask the user through the clarification flow.
6. **Caching.** The decision key (name and type, or including context), and clearing it when the pinned Jev version changes.
7. **Releases.** Pin a version. Treat a version change like a prompt change: re-run the golden set before switching.
8. **Failure path.** On a timeout or outage, fall back to today's behaviour.
9. **Overlap with other work.** Whether this replaces the cooked word-list filter (H3) in the port list, and whether the dish catalog's exact alias lookup runs before it.
10. **Latency.** One more round per meal (all ingredients as parallel questions), about 0.3 s as measured. Latency is secondary, but the budget should be set.

## 6. Evaluation

| Step | What | Model calls |
|---|---|---|
| 0 (done) | Candidate recall on 13 names; pipeline search against exact scan on 428 names | None |
| 1 (done) | Right rows labelled for 70 names, chosen by calories at stake: [`usda-row-labels.json`](../../backend/evals/cases/usda-row-labels.json) | None |
| 2 (done) | Every recorded name as a Choice, 3 repeats, `jev-1.14.0`, across 10 setups | Jev only; about $0.40 for all Jev experiments |
| 3 (done) | Golden spread and density accuracy with each setup's rows, against today's matching and H3 | None |

Success means:

- most known wrong rows corrected;
- no regression on names that match well today;
- the same pick on repeat calls;
- golden spread at or below the H3 variant's.

### Results (2026-12-01)

Full results: [Jev evals record](../../backend/evals/records/2026-12-01-jev-evals.md).

- **Accuracy.** Jev picked an acceptable row for 74% of labelled names (name only, description rows), against 56% for today's top-1 embedding match. Picks were the same across repeats 92% of the time.
- **Context.** Adding the meal text lowered accuracy to 59%. The name alone, which can be cached, did best (decision 3).
- **Row text** (decision 4): neither setting is right yet.
  - With descriptions only, Jev picks branded rows for generic foods 21% of the time, such as "WATER" at 42 kcal per 100 g.
  - Showing the data source, or dropping branded rows for BASE names, removes that, but raises "none" answers on names that have a right row to 17–37%.
- **"None of these"** (decision 5): the yes/no gate did no better than the option. Some names have no right row in any shortlist (instant ramen, ramen broth, UK back bacon, cooked flattened rice), so they need better candidates or a fallback, not a better picker.
- **Branded vs generic** is reliable only with the user's text: 100% on 859 name-in-meal pairs.
- **Downstream.** On the served-prompt runs with rescaling, the golden spread was 14% median, 18% mean and 47% worst, against 23% mean and 59% worst for the H3 cooked filter. Density error was 12% against 14%.

## 7. Other decisions Jev could take later

Not in scope; listed because the same mechanism applies. Evidence is from the [2026-12-01 records](../../backend/evals/README.md#timeline).

| Problem (evidence) | Jev question | Fit |
|---|---|---|
| Optional ingredients appear in some runs only (dal spread rose from 6% to 36% under the served prompt, from oil alone; butter assumed or not) | Noul for each optional ingredient; use expected grams (probability x typical grams) | Strong |
| Fat and milk levels behind the accuracy misses (okra +106 to +171%, dal −15 to −37%, chai −52 to −65%) | Score over none, light, medium and heavy, with reviewed grams per level | Strong for consistency; accuracy depends on the grams table |
| Counts and sizes of countable foods (idli 40, 45 or 50 g; "some roti") | Choice over counts or size buckets with USDA unit weights; the probabilities give the min–max range | Strong for text |
| "1 bowl" marked as stated by the user (2 of 3 palak runs) | Noul: did the user state the amount? | Strong |
| When to ask a clarification | Ask only when the top answer's probability is low and the calorie swing is large | Strong |
| Matching against a large dish catalog | Choice over a retrieved shortlist (up to 255), family then variant in a second request | Strong once a catalog exists ([dish catalog](dish-catalog.md) section 8) |

It cannot:

- **List components (pass 1's job).** Component-count variance stays with the LLM.
- **Estimate exact grams.** It can only choose among up to 10 levels or a set of buckets.
- **Handle image cases** (kadhi seen as yellow rice, counting rotis) until its image support is ready. Decided 2026-12-01: for photos, an LLM call recognises the food first and Jev decides after, in sequence.
- **Choose an option it was not given.** A "none of these" option and a fallback are required.
