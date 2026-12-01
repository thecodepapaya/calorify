# Golden Variance Cases

A fixed set of 14 meal inputs, [`golden.cases.json`](golden.cases.json), run 3 times each to check whether a pipeline change lowers run-to-run variance. The same set is reused for every hypothesis (gram rescaling, the [dish catalog](../../../docs/plans/dish-catalog.md), prompt or model changes), so two runs are directly comparable.

Created 2026-11-30 (version 1). Author: Ashutosh Singh. Baseline: [2026-11-30 golden baseline](../records/2026-11-30-golden-baseline.md).

## Scope

- **Variance only.** No calorie reference bands; totals are compared with themselves across runs. The full eval set in the [evals plan](../../../docs/plans/meal-analysis-evals.md) remains the target for accuracy.
- **Text only.** No images, no clarifications or final response.
- **Frozen inputs.** A case changes only by a deliberate edit that bumps `version`. Results from different versions are not compared.
- **3 repeats.** Enough to show where variance is large, not its exact size.
- **Cost.** About 14 pass-1 and 25 to 31 pass-2 calls per repeat (depending on how many optional items pass 1 lists): 117 to 135 model calls per e2e run. Every live run needs an explicit request.

## Cases

Per-unit weights are USDA Survey portion weights, with the row id in the case file. They help read results; they are not pass/fail checks.

| # | Id | Locale | Input | What it tests | USDA per-unit weight |
|---|---|---|---|---|---|
| 1 | `ctrl-banana` | en-IN | 1 banana | Control: one food, stated count | 126 g (2709224) |
| 2 | `ctrl-rice-grams` | en-US | 150 g cooked white rice | Control: stated grams | |
| 3 | `in-thali-unstated` | en-IN | 3 roti, dal, chawal, bhindi sabzi and raita | Five components, unstated amounts, a Hindi word; bhindi sabzi and raita have no Survey row | Roti 27, 40, 52 g (2707713) |
| 4 | `in-idli-misspelled` | en-IN | 2 idlis with sambhar n coconut chutny | Misspellings; all three dishes have Survey rows | Idli 38 g (2708346) |
| 5 | `in-masala-dosa-removal` | en-IN | masala dosa but I didn't eat the potato filling | Removal from a dish with its own row | 113, 267, 523 g (2709129) |
| 6 | `in-hinglish-poha-chai` | en-IN | subah ek plate poha aur ek cup chai, kam cheeni | Hinglish; "less sugar"; poha has no Survey row | Tea with milk, 1 cup 240 g (2710506) |
| 7 | `in-butter-chicken-addition` | en-IN | butter chicken with 2 butter naan from a restaurant, extra butter on top | "Butter" as dish name and ingredient; addition; restaurant | Naan 44 g piece, 177 g whole (2707613) |
| 8 | `in-palak-tofu-substitution` | en-IN | 1 bowl palak paneer but made with tofu instead of paneer | Substitution; "bowl" is not a USDA unit | 1 cup 200 g (2709631) |
| 9 | `us-burger-no-bun` | en-US | double cheeseburger no bun, with a side of fries | Removal; six Survey double-cheeseburger variants | |
| 10 | `kr-ramyun-branded` | en-KR | 1 packet Shin Ramyun with an egg cracked in | Branded product with no local branded row; addition | Egg 50 g (2707154) |
| 11 | `mx-tacos-prep` | es-MX | 3 tacos de pollo, a la plancha no fritos, con guacamole | Spanish; preparation change; stated count | 105 g (2708519) |
| 12 | `gb-full-english-partial` | en-GB | full english breakfast, only ate half | One name implying many components; partial amount | Sausage 35 g, bacon slice 8 g, fried egg 55 g, toast 25 g |
| 13 | `it-carbonara-grams` | it-IT | 200 g spaghetti carbonara | Stated grams on a composite with no Survey row | |
| 14 | `ng-jollof-plantain` | en-NG | jollof rice with fried plantain | African dish with no Survey row; unstated amounts | |

Coverage:

| Tag | Cases |
|---|---|
| `control` | 1, 2 |
| `survey-row` | 4, 5, 8, 9 |
| `no-survey-row` | 3, 6, 13, 14 |
| `unstated-amount` | 3, 6, 12, 14 |
| `modifier-addition` | 7, 10 |
| `modifier-removal` | 5, 6, 9 |
| `modifier-substitution` | 8 |
| `modifier-preparation` | 11 |
| `modifier-partial` | 12 |
| `spelling` (misspelled, Hinglish, Spanish) | 3, 4, 6, 11 |
| `branded-restaurant` | 7, 10 |
| `global` (outside India) | 2, 9, 10, 11, 12, 13, 14 |

Several cases test more than one thing. When one varies, read its components to see which factor caused it.

## Format

The [`quick/run.py`](../quick/run.py) case format, extended:

- `context` per case: locale, country, time zone, capture time. Overrides the top-level `context`.
- `tags`: from the coverage table.
- `expect[].perUnitGrams`: `grams` (one or more USDA portion weights) and `source`.
- `expect[].optional`: the item may appear as its own component or inside another (extra butter, the cracked egg, the parts of a full English). Optional entries are not counted when checking the number of components.

Each field maps to the v4 format in section 6.1 of the evals plan, so the set can be converted when `cmd/meal_eval` exists.

## Running

[`quick/golden.py`](../quick/golden.py) runs the set. It reuses `quick/run.py`'s copies of pipeline behaviour, sends each case's own context to pass 1 and pass 2, and reports tags, USDA per-unit weights and optional entries. `run.py` and the 2026-11-17 baseline are unchanged. From `backend/evals/quick/`:

```bash
python3 golden.py e2e golden-<label>            # dry run: prints the call estimate (about 117)
python3 golden.py e2e golden-<label> 3 --live   # live
python3 golden.py pass2 golden-<label> 3 --live # live: pass 2 again on the first ok pass-1 output of each case
python3 golden.py report golden-<label>
```

`pass2` freezes the first successful pass-1 output of each case, so its spread is pass 2 and USDA matching only. To test a hypothesis, run the set once on the current code as the baseline, change the code, run again under a new label, and compare the two reports.

Hypotheses can also be tested without changing Go code:

```bash
python3 golden.py pass2 <label> 5 --from <frozen-label> --live          # same frozen components as another run
python3 golden.py pass2 <label> 5 --from <frozen-label> --prompt pass2-served --live  # eval-only prompt in quick/prompts/
python3 golden.py score <label> [<label> ...]                           # offline variants, no model calls
python3 golden.py accuracy <label> [<label> ...]                        # e2e runs against USDA Survey references
```

`score` recomputes calories from recorded runs under the variants in [`quick/variants.py`](../quick/variants.py): `rescale` (ingredient grams scaled to the component), `cooked` (USDA match respects cooked state) and `units` (USDA per-unit grams for countable foods), alone and combined. Runs recorded from 2026-12-01 keep each ingredient's raw portion, so `units` also applies to pass-2 ingredients. `accuracy` compares e2e runs with [`golden-references.json`](golden-references.json) for the pipeline, `rescale+cooked`, and direct Survey dish matching (with and without a word-overlap gate). Like `run.py`, it copies pipeline behaviour, so the maintenance rule in [`backend/TODO.md`](../../TODO.md) applies.
