# Golden Set Baseline, 2026-11-30

The first run of the [golden variance set](../cases/golden-cases.md) (v1, 14 cases) on the current pipeline. It is the reference that later hypothesis runs compare against. Variance only; no accuracy references.

Raw results and the full report: [`quick/runs/2026-11-30-golden-baseline/`](../quick/runs/2026-11-30-golden-baseline/report.md).

## Method

| Item | Value |
|---|---|
| Model, reasoning effort | `gpt-6-luna`, `none` (snapshot refreshed; unchanged since 2026-11-17) |
| Embedding model | `embeddinggemma-2`; local USDA database, non-branded rows fully embedded, branded rows partly |
| Runs | e2e: 14 cases x 3 repeats. Pass 2 alone: 26 frozen components (first ok pass-1 output per case) x 3 |
| Model calls | 198 recorded (120 e2e, 78 pass 2); 178,323 input and 64,725 output tokens. A first pass-2 attempt was cut off after a few calls by a shell pipe and rerun; its records were overwritten |
| Failures | None |

Spread is `(max - min) / median` of nominal kcal over the 3 runs.

## Summary

1. **Controls are stable**: banana 2%, stated-grams rice 0%.
2. **Median spread 17%, worst 354%.** The 2026-11-17 baseline (different, easier cases, 5 repeats) had 11% and 68%.
3. **Ramyun is the worst case by far**: 2,707, 693 and 256 kcal. Pass 2 alone on one frozen component gave 2,582, 264 and 672. Pass 2 named the noodles "cooked" (525 g) but the match was the branded dry row "INSTANT NOODLES" at 478 kcal per 100 g, giving 2,510 kcal for the noodles. In another run it listed 125 g dry noodles plus 425 g water. This is the preparation-state trap, made worse by the branded match.
4. **Idli again**: 70% end to end, 58% pass 2 alone (105 to 193 kcal for the same 2 idli). Pass 1 used 40, 45 and 50 g per idli; USDA's is 38 g.
5. **Modifiers did not stand out.** Removal cases 15 to 17%, preparation 16%, partial 19%, addition 6% (butter chicken). Substitution (palak with tofu) was 35%, mostly from pass 2 (30% alone).
6. **Hinglish and global cases were mostly stable**: poha and chai 3%, jollof 7%, butter chicken 6%. Carbonara was 55% (pass 2 alone 34%: 493 to 675 kcal for the same 200 g).
7. **Pass 1 varies in structure on some cases**: tacos had 2, 2 and 1 components (guacamole folded in once); ramyun listed the egg separately in 1 of 3 runs; the full English was always one component.

## Findings worth acting on

| Finding | Detail |
|---|---|
| Component grams do not bound pass 2 | Palak with tofu: one pass-1 run returned `BULK` value 1 (with min 200, max 350) for "1 bowl", so the component's nominal weight was 1 g; the total was still 396 kcal because pass-2 ingredient grams are independent of it. Same root cause as the baseline's 0.54 to 1.4 ratios |
| Pass-2 grams spread on single components | Roti 23% (frozen 3 x 40 g: 359 to 444 kcal), dosa 30%, sambar 30%, coconut chutney 41%, idli 58% |
| Branded matches without a preparation state | Ramyun (above) |
| `USER_STATED` on an unstated bowl | Palak: two of three runs marked "1 bowl" as `USER_STATED` with 275 g |

By tag (median spread): control 1%, unstated-amount 13%, modifier-removal 15%, global 16%, no-survey-row 21%, spelling 26%, survey-row 26%, modifier-substitution 35%, branded-restaurant and modifier-addition 180% (both driven by ramyun).

## Limits

- 3 repeats show where variance is large, not its exact size.
- Several cases test more than one thing; the per-component tables in the report separate them.
- The script copies pipeline behaviour (see the maintenance note in [`backend/TODO.md`](../../TODO.md)).
