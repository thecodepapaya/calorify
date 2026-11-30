# Dish Name Probe, 2026-11-30

Does searching USDA with several names per dish (a plain dish name plus alternatives, as pass 1 might write them) find the right Survey row more often than one name? Evidence for the [dish catalog plan](../../../docs/plans/dish-catalog.md).

Script: [`quick/name_probe.py`](../quick/name_probe.py). No OpenAI calls; Ollama (`embeddinggemma-2`) and the local USDA database. 12 dishes, 3 to 4 names each, written by hand, not by pass 1. Non-branded rows were fully embedded. Results: [`quick/runs/2026-11-30-name-probe/results.json`](../quick/runs/2026-11-30-name-probe/results.json).

## Results


| Rule, 10 dishes with a Survey row | Right |
|---|---|
| Plain dish name only | 9 (miss: omelette, an L3 M2 variant) |
| Highest score across all names | 8 |
| Most names agreeing | 5 |

- Descriptive alternatives find US look-alikes or raw ingredients: "Steamed white rice cake" to "Rice cake" (392 kcal per 100 g against idli's 128), "Savory semolina porridge" to raw semolina.
- Embedding "description; alternative name" lifts the right row but not past the wrong one (idli 0.692 to 0.765 against "Rice cake" at 0.814).
- Dishes with no Survey row scored up to 0.830; right matches from 0.782. No cutoff separates them.
- Survey alternative names are not clean names: about 1,693 of 9,647 are scope notes ("NS as to fat added"), and some are single ingredients ("cheese" on 81 dishes, "dried beans" on Idli).
- A word-overlap accept rule (dish name shares a word with the row) accepted 8 right rows, rejected both no-row dishes, rejected rajma chawal (safe), and accepted the omelette variant. Weak: biryani passed on "chicken", not "biryani". This was a one-off check run in the session, not part of `name_probe.py` or its results file.

## Limits

- Names were written by hand; pass 1's real names drift more (roti under 5 canonical names in 5 runs), which this probe does not measure.
- 12 dishes, 10 with a Survey row.
