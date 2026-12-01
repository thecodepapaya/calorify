# Evals & Benchmarks

Eval cases, dated evaluation records and standalone eval scripts for meal analysis and USDA matching in `backend`. Open work from these findings is tracked in [`backend/TODO.md`](../TODO.md) section 3; the planned harness is in the [evals plan](../../docs/plans/meal-analysis-evals.md).

## Layout

| Path | Holds |
|---|---|
| [`cases/`](cases/) | Case files: inputs and expectations |
| [`records/`](records/) | Dated evaluation records, named `YYYY-MM-DD-<topic>.md` |
| [`quick/`](quick/) | Standalone scripts that copy pipeline behaviour, eval-only prompt variants in `quick/prompts/`, and raw run output in `quick/runs/` |

## Case files

| File | Used by | Contents |
|---|---|---|
| [`golden.cases.json`](cases/golden.cases.json) (v1) | `quick/golden.py` | 14 frozen inputs for repeated variance checks: Indian and global, modifiers, misspellings, branded. No accuracy references. Described in [golden-cases.md](cases/golden-cases.md) |
| [`usda-row-labels.json`](cases/usda-row-labels.json) | `quick/jev_report.py` | Acceptable USDA rows for 70 ingredient names from the golden runs, by calories at stake; hand-labelled |
| [`golden-references.json`](cases/golden-references.json) | `quick/golden.py accuracy` | USDA Survey energy density for 15 golden components, and totals for the 5 with stated amounts. Agreement with USDA, not ground truth |
| [`baseline-2026-11-17.cases.json`](cases/baseline-2026-11-17.cases.json) | `quick/run.py` | The 13 inputs of the 2026-11-17 baseline; three single foods carry sourced calorie references |
| [`meal-analysis.cases.json`](cases/meal-analysis.cases.json) (v3) | No runner yet | 12 cases across 11 countries, with expected components and portion bounds. Uses the retired `COUNT`/`AMOUNT` kinds; v4 is planned |
| [`usda-resolver.cases.json`](cases/usda-resolver.cases.json) | `quick/run.py usda` | 115 groups of ingredient names, no gold rows yet |

## Scripts

All in `quick/`. They copy pipeline behaviour instead of calling it, so a change to the request shape, grams rule, USDA query or scaling in `internal/analysis` must be copied into `run.py` (see `backend/TODO.md`). Run `dump_snapshot.sh` after any prompt or schema change. Live model calls only on explicit request.

| Script | Does | Model calls |
|---|---|---|
| [`golden.py`](quick/golden.py) | Golden set: e2e, pass 2 on frozen components (`--from` another run), report, `score` for offline variants and `accuracy` against USDA Survey references. `--prompt` swaps in a pass-2 prompt from `quick/prompts/`. Dry run unless `--live` | About 117 to 135 per e2e run; `score` none |
| [`variants.py`](quick/variants.py) | Offline hypothesis variants used by `golden.py score` and `accuracy`: `rescale`, `cooked`, `units`, and direct Survey dish matching | None (Ollama and USDA DB only) |
| [`run.py`](quick/run.py) | 2026-11-17 baseline set: e2e, pass 2 on frozen components, USDA matching, report | About 100 per repeat |
| [`jev_eval.py`](quick/jev_eval.py) | Jev experiments on the recorded golden runs: latency, USDA row choice, grams, dish rows, portions, other decisions, direct calories. Client in [`jev.py`](quick/jev.py); analysis in [`jev_report.py`](quick/jev_report.py) | Jev only; needs a TypeSafe key |
| [`rerank_probe.py`](quick/rerank_probe.py) | Candidate recall for USDA reranking, and the pipeline's vector search against an exact scan | None (Ollama and USDA DB only) |
| [`name_probe.py`](quick/name_probe.py) | Dish-name matching against USDA rows | None (Ollama only) |
| [`dump_snapshot.sh`](quick/dump_snapshot.sh) | Writes prompts, schemas and model settings from source to `snapshot.json` | None |

Usage: [golden set](cases/golden-cases.md#running), [baseline set](records/2026-11-17-pipeline-baseline.md#re-running).

## Timeline

| Date | Record | Question | Outcome |
|---|---|---|---|
| 2026-09-02 | [Luna one call vs two passes](records/2026-09-02-luna-one-call.md) | Can one combined call replace pass 1 and pass 2? (TS backend) | No: 28/36 runs passed against 36/36, for about 1.6 s saved. Two passes kept |
| 2026-09-08 | No file (TS backend) | Lexical USDA matching (pg_trgm, full-text) | 70/113 meal names (62%) and 29/40 validation names resolved; misses came from USDA's inverted descriptions. Led to vector search, so lexical matching is not worth re-tuning |
| 2026-11-01 | No file (harness since removed) | Earlier meal and resolver harness | 20/36 meal runs passed (89.1% of hard assertions); resolver top-1 89/115 |
| 2026-11-17 | [Pipeline baseline](records/2026-11-17-pipeline-baseline.md) | How much do totals vary on the same input, and which stage causes it? | Median spread 11%, worst 68%; pass 2 is the main cause. Coconut and idli matched wrong rows |
| 2026-11-17 | [Pass-2 per-component split](records/2026-11-17-pass2-per-component-split.md) | Does one pass-2 call per component cut latency? | Five-component meal: pass 2 12.07 s to 6.97 s; with reasoning effort `none`, end to end 19.10 s to 11.03 s |
| 2026-11-30 | [Dish name probe](records/2026-11-30-name-probe.md) | Do several names per dish find the right Survey row more often than one? | No: plain name 9/10, more names 8/10 or 5/10. No similarity cutoff separates right from wrong |
| 2026-11-30 | [Golden set baseline](records/2026-11-30-golden-baseline.md) | Variance on 14 harder, global cases | Controls stable; median spread 17%, worst 354% (ramyun, cooked noodles matched a dry branded row). Modifiers did not stand out |
| 2026-12-01 | [Variance hypotheses H1 to H4](records/2026-12-01-variance-hypotheses.md) | Do rescaling, a served-state pass-2 prompt, cooked-state USDA matching or a unit-weight table cut variance? | Served prompt plus cooked matching plus rescaling: e2e mean spread 44% to 23%, worst 351% to 59%. Rescaling alone inflates dry-grain dishes; unit table has little effect. USDA row choice is now the main source |
| 2026-12-01 | [Accuracy and direct dish matching](records/2026-12-01-accuracy-and-dish-matching.md) | How close are calories to USDA Survey, and would matching pass-1 dishes straight to Survey rows beat pass 2? | Served prompt + rescale + cooked: 11/15 densities within 20%, stated totals 5% off. Dish matching is exact on a hit but stably wrong on a miss (roti to wheat cereal, −84%), and its totals inherit pass-1 unit weights; not without reviewed aliases |
| 2026-12-01 | [USDA candidate recall](records/2026-12-01-usda-candidate-recall.md) | Is the right row among the candidates a reranker would see, and does the current search return the nearest row? | Right row in the embedding top 15 for 11 of 13 wrongly matched names; whole-string trigram adds nothing. The default HNSW search misses the nearest base row for coconut and idli (shared index, `ef_search` 40) |
| 2026-12-01 | [Jev evals](records/2026-12-01-jev-evals.md) | Can Jev make the pipeline's closed decisions: USDA rows, grams, dish rows, stated amounts, branded, optional ingredients? | A round costs about 0.33 s whatever it holds. Row choice 74% acceptable against 56% for top-1. Grams are consistent but overestimate pieces. A dish-row flow cuts golden spread from 18% to 11% (median) and 41% to 21% (mean) |

## What the records show so far

Variance (the current priority):

1. **Pass 2 is the main source.** On identical frozen components it spread up to 95% (2026-11-17, idli) and 58% (2026-11-30, idli again), with roti, sambar, dosa, chutney and carbonara at 23 to 41%.
2. **Pass-2 grams are not tied to the component.** Ingredient grams summed to 0.54 to 1.4 times the component (2026-11-17), and a 1 g component still produced 396 kcal (2026-11-30). Rescaling alone inflates dishes that pass 2 lists as dry grain or batter (dosa, poha); a prompt asking for served-state ingredients that add up brings 87% of sums within ±10% and removes those cases, and rescaling is then a safe net (2026-12-01).
3. **Pass 2 keeps a dish whole or splits it, and optional ingredients come and go** (oil, sugar, onion, tomato).
4. **Pass-1 unit weights vary** for countable foods (omelette 60 or 100 g, idli 40 to 50 g against USDA's 38 g), and pass 1 sometimes changes how many components it lists (tacos 2, 2, 1).
5. **Not a major source in these samples:** stated modifications, Hinglish and non-Indian input, and single foods with stated amounts (0 to 2%).
6. **Once pass-2 sizes are fixed, USDA row choice dominates:** near-identical names land on very different rows (bacon 898 or 146 kcal/100 g, plantain raw or green fried), and optional fats come and go (2026-12-01). A fixed unit-weight table had little effect.

USDA matching:

7. **Raw versus cooked** is not filtered: cooked potatoes matched the raw row; cooked noodles matched a dry branded row (2,510 kcal for one packet). A state-aware re-pick among the top rows removes these outliers (worst e2e 351% to 89%, 2026-12-01).
8. **Wrong rows at low similarity** (coconut to ground veal, idli to black beans and rice), but right and wrong scores overlap, so a cutoff alone cannot decide (2026-11-17, 2026-11-30). Coconut to veal and idli to oysters were later traced to search misses (finding 10).
9. **More names do not help dish matching;** the plain dish name works best (2026-11-30 probe).
10. **The vector search misses some nearest rows:** the base query runs on the shared HNSW index (locally 91% branded rows) at `ef_search` 40 and filters afterwards. 27 of 428 names get a different row than from an exact scan; 4 materially better, 2 worse (2026-12-01).
11. **A reranker has the right row to choose from in most cases:** it is in the embedding top 15 for 11 of 13 wrongly matched names, usually at rank 2 to 4. Lexical recall depends on the query string (head word, generic name), not the method (2026-12-01).

Accuracy (against USDA Survey):

12. **Starches and simple foods are within 0 to 8%; the misses are systematic:** oil in vegetable sabzi (+106 to +171%), milk in chai (−52 to −65%), fat in dal (−15 to −37%), cheese or tortilla in tacos (2026-12-01).
13. **"Only ate half" is not applied reliably:** pass 1 names the meal "half" but gives the component a full plate's weight, and pass 2 lists a full breakfast; totals ranged from 679 to 2,059 kcal (2026-12-01).
14. **Direct Survey dish matching by similarity is not a replacement for pass 2:** wrong rows cannot be gated out by score or word overlap (2026-11-30 probe, 2026-12-01).

Jev as the decision step (2026-12-01):

15. **A round of Jev questions costs about 0.33 s however many questions it holds;** answers differ slightly between identical calls, so code should use expected values or medians, not the single most likely option.
16. **Jev must read the user's words, not the LLM's rewrite:** gram answers held steady across pass-1 runs with the user's text (0% median spread) and broke with the rewrite (20%, with absurd outliers).
17. **Jev picks better rows and dish rows than nearest-neighbour search,** but plain descriptions let in branded rows, data-source labels cause false "none" answers, and some names have no right row to pick.
18. **Jev's grams are consistent but biased** (idli 80 g a piece against USDA's 38 g); asking for totals and reading the median of the answer helps.

Latency:

19. **Per-component pass 2 and reasoning effort `none`** brought a five-component meal from 24.82 s to 11.03 s locally. Two passes stay (2026-09-02).

## Planned harness

No harness exists yet. The [evals plan](../../docs/plans/meal-analysis-evals.md) defines four evals (`pass1`, `pass2`, `usda`, `e2e`) through `cmd/meal_eval`, case file v4 and a `pass2-components.json` input. Its run output will go to `runs/` (not committed); the standalone scripts' output in `quick/runs/` is committed because records link to it.
