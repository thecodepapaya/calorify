# Evals & Benchmarks

Eval cases, dated evaluation records and standalone eval scripts for meal analysis and USDA matching in `backend`. Open work from these findings is tracked in [`backend/TODO.md`](../TODO.md) section 3; the planned harness is in the [evals plan](../../docs/plans/meal-analysis-evals.md).

## Layout

| Path | Holds |
|---|---|
| [`cases/`](cases/) | Case files: inputs and expectations |
| [`records/`](records/) | Dated evaluation records, named `YYYY-MM-DD-<topic>.md` |
| [`quick/`](quick/) | Standalone scripts that copy pipeline behaviour, and their raw run output in `quick/runs/` |

## Case files

| File | Used by | Contents |
|---|---|---|
| [`golden.cases.json`](cases/golden.cases.json) (v1) | `quick/golden.py` | 14 frozen inputs for repeated variance checks: Indian and global, modifiers, misspellings, branded. No accuracy references. Described in [golden-cases.md](cases/golden-cases.md) |
| [`baseline-2026-11-17.cases.json`](cases/baseline-2026-11-17.cases.json) | `quick/run.py` | The 13 inputs of the 2026-11-17 baseline; three single foods carry sourced calorie references |
| [`meal-analysis.cases.json`](cases/meal-analysis.cases.json) (v3) | No runner yet | 12 cases across 11 countries, with expected components and portion bounds. Uses the retired `COUNT`/`AMOUNT` kinds; v4 is planned |
| [`usda-resolver.cases.json`](cases/usda-resolver.cases.json) | `quick/run.py usda` | 115 groups of ingredient names, no gold rows yet |

## Scripts

All in `quick/`. They copy pipeline behaviour instead of calling it, so a change to the request shape, grams rule, USDA query or scaling in `internal/analysis` must be copied into `run.py` (see `backend/TODO.md`). Run `dump_snapshot.sh` after any prompt or schema change. Live model calls only on explicit request.

| Script | Does | Model calls |
|---|---|---|
| [`golden.py`](quick/golden.py) | Golden set: e2e, pass 2 on frozen components, report. Dry run unless `--live` | About 117 to 135 per e2e run |
| [`run.py`](quick/run.py) | 2026-11-17 baseline set: e2e, pass 2 on frozen components, USDA matching, report | About 100 per repeat |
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

## What the records show so far

Variance (the current priority):

1. **Pass 2 is the main source.** On identical frozen components it spread up to 95% (2026-11-17, idli) and 58% (2026-11-30, idli again), with roti, sambar, dosa, chutney and carbonara at 23 to 41%.
2. **Pass-2 grams are not tied to the component.** Ingredient grams summed to 0.54 to 1.4 times the component (2026-11-17), and a 1 g component still produced 396 kcal (2026-11-30). Rescaling to the component's weight is the first fix to test.
3. **Pass 2 keeps a dish whole or splits it, and optional ingredients come and go** (oil, sugar, onion, tomato).
4. **Pass-1 unit weights vary** for countable foods (omelette 60 or 100 g, idli 40 to 50 g against USDA's 38 g), and pass 1 sometimes changes how many components it lists (tacos 2, 2, 1).
5. **Not a major source in these samples:** stated modifications, Hinglish and non-Indian input, and single foods with stated amounts (0 to 2%).

USDA matching:

6. **Raw versus cooked** is not filtered: cooked potatoes matched the raw row; cooked noodles matched a dry branded row (2,510 kcal for one packet).
7. **Wrong rows at low similarity** (coconut to ground veal, idli to black beans and rice), but right and wrong scores overlap, so a cutoff alone cannot decide (2026-11-17, 2026-11-30).
8. **More names do not help dish matching;** the plain dish name works best (2026-11-30 probe).

Latency:

9. **Per-component pass 2 and reasoning effort `none`** brought a five-component meal from 24.82 s to 11.03 s locally. Two passes stay (2026-09-02).

## Planned harness

No harness exists yet. The [evals plan](../../docs/plans/meal-analysis-evals.md) defines four evals (`pass1`, `pass2`, `usda`, `e2e`) through `cmd/meal_eval`, case file v4 and a `pass2-components.json` input. Its run output will go to `runs/` (not committed); the standalone scripts' output in `quick/runs/` is committed because records link to it.
