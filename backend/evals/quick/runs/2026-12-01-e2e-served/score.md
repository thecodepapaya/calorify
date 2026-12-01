# Variant scores: 2026-12-01-e2e-served (pass-2 prompt: pass2-served)

Each cell: spread (max - min) / median, then median nominal kcal. Rescale guard (0.25, 4.0); cooked margin 0.08.

## E2E per case

| Item | Sum ratio (ingredients / component) | as-is | rescale | cooked | units | rescale+cooked | rescale+units | rescale+cooked+units |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana  | 1.00, 1.00, 1.00 | 2% (105) | 2% (105) | 2% (105) | 0% (112) | 2% (105) | 0% (112) | 0% (112) |
| ctrl-rice-grams  | 1.00, 1.00, 1.00 | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) |
| in-thali-unstated  | 1.00, 1.00, 1.00, 1.00, 0.98, 1.00, 1.00, 1.00, 1.00 ... | 11% (972) | 11% (973) | 11% (972) | 11% (972) | 11% (973) | 11% (973) | 11% (973) |
| in-idli-misspelled  | 1.00, 1.21, 0.97, 1.00, 1.16, 0.95, 1.00, 1.10, 1.00 | 48% (389) | 43% (369) | 48% (389) | 52% (358) | 43% (369) | 48% (338) | 48% (338) |
| in-masala-dosa-removal  | 1.00, 1.00, 1.00 | 4% (227) | 4% (227) | 4% (227) | 4% (227) | 4% (227) | 4% (227) | 4% (227) |
| in-hinglish-poha-chai  | 1.04, 1.00, 1.07, 1.00, 1.05, 1.00 | 3% (489) | 1% (466) | 3% (489) | 3% (489) | 1% (466) | 1% (466) | 1% (466) |
| in-butter-chicken-addition  | 0.95, 1.00, 1.00, 1.00, 0.96, 1.00, 1.00, 0.94, 1.00 | 16% (1234) | 16% (1285) | 16% (1234) | 16% (1234) | 16% (1285) | 16% (1285) | 16% (1285) |
| in-palak-tofu-substitution  (guarded 1) | 1.07, 1.09, 265.00 | 42% (275) | 36% (254) | 41% (275) | 42% (275) | 36% (254) | 36% (254) | 36% (254) |
| us-burger-no-bun  | 0.90, 1.00, 1.00, 1.00, 1.00, 1.00 | 54% (990) | 51% (1065) | 54% (990) | 54% (990) | 51% (1065) | 51% (1065) | 51% (1065) |
| kr-ramyun-branded  | 1.00, 1.00, 0.78, 1.00, 1.00 | 73% (2563) | 65% (2563) | 66% (308) | 73% (2563) | 45% (308) | 73% (2563) | 66% (308) |
| mx-tacos-prep  | 0.60, 1.00, 0.85, 0.63 | 37% (450) | 5% (696) | 37% (450) | 37% (450) | 5% (696) | 12% (599) | 12% (599) |
| gb-full-english-partial  | 1.28, 1.14, 1.38 | 77% (1366) | 59% (1196) | 77% (1366) | 58% (917) | 59% (1196) | 43% (1007) | 43% (1007) |
| it-carbonara-grams  | 1.00, 1.00, 0.98 | 56% (513) | 55% (513) | 10% (479) | 56% (513) | 9% (492) | 55% (513) | 9% (492) |
| ng-jollof-plantain  | 1.10, 1.17, 1.19, 1.00, 1.05, 1.00 | 52% (720) | 43% (686) | 50% (742) | 52% (720) | 40% (686) | 43% (686) | 40% (686) |

| Variant | Median spread | Mean spread | Worst | Items over 25% |
|---|---|---|---|---|
| as-is | 39% | 34% | 77% | 8/14 |
| rescale | 26% | 28% | 65% | 7/14 |
| cooked | 26% | 30% | 77% | 7/14 |
| units | 39% | 33% | 73% | 8/14 |
| rescale+cooked | 13% | 23% | 59% | 6/14 |
| rescale+units | 26% | 28% | 73% | 7/14 |
| rescale+cooked+units | 14% | 24% | 66% | 6/14 |

Sum ratio over 78 component runs: median 1.00, min 0.60, max 265.00; within 0.9-1.1: 65/78; rescale skipped by guard: 1.

## Rows changed by the cooked variant

| Canonical name | Pipeline row (kcal/100 g) | Cooked-aware row (kcal/100 g) |
|---|---|---|
| Ginger, cooked | Ginger root, raw (80) | Ginger root, pickled (20) |
| Noodles, instant, cooked | INSTANT NOODLES (478) | Noodles, cooked (137) |
| Pasta, dry, cooked | Pasta, dry, unenriched (371) | Pasta, cooked (157) |
| Plantains, ripe, cooked | Plantains, ripe, raw (123) | Plantain, cooked with oil (144) |
| Soup, broth, prepared from instant ramen seasoning | RAMEN NOODLE SOUP (442) | Soup, chicken broth, ready-to-serve (6) |
| Soup, broth, prepared from seasoning mix | SEASONED SOUP BASE FOR POT (36) | Soup, beef broth or bouillon, powder, prepared with water (3) |
| Soup, broth, ramen, prepared | RAMEN NOODLE SOUP (442) | Soup, stock, chicken, home-prepared (36) |

