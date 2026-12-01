# Variant scores: 2026-12-01-e2e-snapshot (pass-2 prompt: snapshot)

Each cell: spread (max - min) / median, then median nominal kcal. Rescale guard (0.25, 4.0); cooked margin 0.08.

## E2E per case

| Item | Sum ratio (ingredients / component) | as-is | rescale | cooked | units | rescale+cooked | rescale+units | rescale+cooked+units |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana  | 1.00, 1.00, 1.00 | 2% (105) | 2% (105) | 2% (105) | 0% (112) | 2% (105) | 0% (112) | 0% (112) |
| ctrl-rice-grams  | 1.00, 1.00, 1.00 | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) |
| in-thali-unstated  | 1.00, 1.14, 1.00, 1.04, 1.00, 1.17, 1.21, 1.00, 1.00 ... | 9% (980) | 7% (953) | 9% (980) | 9% (980) | 7% (953) | 7% (953) | 7% (953) |
| in-idli-misspelled  | 0.89, 1.05, 0.94, 0.90, 1.10, 1.20, 0.78, 1.17, 1.07 | 21% (324) | 14% (333) | 21% (324) | 21% (324) | 14% (333) | 15% (316) | 15% (316) |
| in-masala-dosa-removal  | 0.59, 0.79, 0.73 | 41% (349) | 70% (480) | 41% (349) | 41% (349) | 70% (480) | 70% (480) | 70% (480) |
| in-hinglish-poha-chai  | 1.00, 1.03, 1.12, 0.25, 1.15, 1.25 | 7% (522) | 26% (495) | 7% (522) | 7% (522) | 26% (495) | 26% (495) | 26% (495) |
| in-butter-chicken-addition  | 1.09, 0.96, 1.00, 1.12, 1.00, 1.00, 1.20, 0.70, 1.00 | 12% (1299) | 8% (1323) | 12% (1299) | 12% (1299) | 8% (1323) | 8% (1323) | 8% (1323) |
| in-palak-tofu-substitution  | 1.08, 1.19, 1.07 | 36% (302) | 23% (284) | 36% (301) | 36% (302) | 23% (283) | 23% (284) | 23% (283) |
| us-burger-no-bun  | 0.90, 1.00, 0.87, 1.13, 0.88, 1.10 | 35% (1205) | 32% (1240) | 35% (1205) | 35% (1205) | 32% (1240) | 32% (1240) | 32% (1240) |
| kr-ramyun-branded  | 1.00, 1.00, 1.09, 1.00 | 351% (671) | 317% (671) | 89% (671) | 351% (671) | 78% (671) | 351% (671) | 89% (671) |
| mx-tacos-prep  | 0.75, 0.75, 0.70 | 26% (480) | 19% (639) | 26% (480) | 26% (480) | 19% (639) | 7% (538) | 7% (538) |
| gb-full-english-partial  | 1.43, 1.10, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.12 | 69% (1458) | 54% (1183) | 69% (1458) | 72% (924) | 54% (1183) | 51% (981) | 51% (981) |
| it-carbonara-grams  | 1.00, 1.00, 1.00 | 1% (492) | 1% (492) | 1% (492) | 1% (492) | 1% (492) | 1% (492) | 1% (492) |
| ng-jollof-plantain  | 1.22, 1.15, 1.31, 1.10, 1.18, 1.10 | 13% (692) | 10% (565) | 13% (692) | 13% (692) | 10% (565) | 10% (565) | 10% (565) |

| Variant | Median spread | Mean spread | Worst | Items over 25% |
|---|---|---|---|---|
| as-is | 17% | 44% | 351% | 6/14 |
| rescale | 17% | 42% | 317% | 5/14 |
| cooked | 17% | 26% | 89% | 6/14 |
| units | 17% | 44% | 351% | 6/14 |
| rescale+cooked | 17% | 25% | 78% | 5/14 |
| rescale+units | 12% | 43% | 351% | 5/14 |
| rescale+cooked+units | 12% | 24% | 89% | 5/14 |

Sum ratio over 82 component runs: median 1.00, min 0.25, max 1.43; within 0.9-1.1: 48/82; rescale skipped by guard: 0.

## Rows changed by the cooked variant

| Canonical name | Pipeline row (kcal/100 g) | Cooked-aware row (kcal/100 g) |
|---|---|---|
| Ginger, cooked | Ginger root, raw (80) | Ginger root, pickled (20) |
| Noodles, instant, ramen, prepared | INSTANT NOODLES (478) | Noodles, cooked (137) |
| Soup, ramen, instant, prepared | INSTANT NOODLE SOUP, CHICKEN (462) | Soup, chicken broth, ready-to-serve (6) |

