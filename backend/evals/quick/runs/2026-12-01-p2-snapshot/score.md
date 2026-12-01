# Variant scores: 2026-12-01-p2-snapshot (pass-2 prompt: snapshot)

Each cell: spread (max - min) / median, then median nominal kcal. Rescale guard (0.25, 4.0); cooked margin 0.08.

## Pass 2 on frozen components

| Item | Sum ratio (ingredients / component) | as-is | rescale | cooked | units | rescale+cooked | rescale+units | rescale+cooked+units |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana#0 Bananas, raw | 1.00, 1.00, 1.00, 1.00, 1.00 | 0% (107) | 0% (107) | 0% (107) | 0% (112) | 0% (107) | 0% (112) | 0% (112) |
| ctrl-rice-grams#0 Rice, white, cooked | 1.00, 1.00, 1.00, 1.00, 1.00 | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) |
| in-thali-unstated#0 Roti, whole wheat, cooked | 1.00, 1.00, 1.00, 1.00, 1.38 | 29% (359) | 48% (359) | 29% (359) | 29% (359) | 48% (359) | 48% (359) | 48% (359) |
| in-thali-unstated#1 Lentil dal, cooked | 1.00, 1.00, 1.25, 1.00, 1.00 | 6% (177) | 26% (177) | 6% (177) | 6% (177) | 26% (177) | 26% (177) | 26% (177) |
| in-thali-unstated#2 Rice, white, cooked | 1.00, 1.00, 1.00, 1.00, 1.00 | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) |
| in-thali-unstated#3 Okra, cooked, with spices | 1.10, 0.99, 1.05, 1.04, 0.99 | 7% (152) | 12% (148) | 7% (152) | 7% (152) | 12% (148) | 12% (148) | 12% (148) |
| in-thali-unstated#4 Raita, yogurt-based, with vegetables | 0.98, 1.10, 1.00, 0.99, 0.98 | 12% (65) | 9% (65) | 12% (65) | 12% (65) | 9% (65) | 9% (65) | 9% (65) |
| in-idli-misspelled#0 Idli, steamed | 0.89, 1.00, 1.06, 0.83, 0.91 | 175% (101) | 209% (111) | 175% (101) | 175% (101) | 209% (111) | 209% (94) | 209% (94) |
| in-idli-misspelled#1 Soup, sambar | 1.06, 0.95, 1.14, 1.14, 1.09 | 32% (146) | 26% (129) | 32% (146) | 32% (146) | 26% (129) | 26% (129) | 26% (129) |
| in-idli-misspelled#2 Chutney, coconut | 0.83, 0.91, 1.00, 0.91, 0.91 | 28% (54) | 22% (59) | 28% (54) | 28% (54) | 22% (59) | 22% (59) | 22% (59) |
| in-masala-dosa-removal#0 Dosa, plain, cooked | 0.77, 0.64, 0.71, 0.91, 0.62 | 37% (260) | 44% (402) | 37% (260) | 37% (260) | 44% (402) | 44% (402) | 44% (402) |
| in-hinglish-poha-chai#0 Poha, prepared, cooked | 0.65, 0.83, 1.12, 0.65, 0.62 | 97% (502) | 38% (778) | 97% (502) | 97% (502) | 38% (778) | 38% (778) | 38% (778) |
| in-hinglish-poha-chai#1 Tea, black, with milk and sugar | 1.16, 1.04, 1.11, 1.15, 1.11 | 35% (37) | 30% (33) | 35% (37) | 35% (37) | 30% (33) | 30% (33) | 30% (33) |
| in-butter-chicken-addition#0 Chicken, butter chicken, cooked | 1.16, 1.20, 1.10, 1.13, 1.21 | 20% (539) | 10% (477) | 21% (539) | 20% (539) | 10% (477) | 10% (477) | 10% (477) |
| in-butter-chicken-addition#1 Bread, naan, buttered | 1.00, 0.97, 1.06, 1.06, 0.97 | 14% (722) | 8% (737) | 14% (722) | 14% (722) | 8% (737) | 8% (737) | 8% (737) |
| in-butter-chicken-addition#2 Butter, salted | 1.00, 1.00, 1.00, 1.00, 1.00 | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) |
| in-palak-tofu-substitution#0 Spinach, Indian style, cooked | 1.13, 1.04, 1.16, 1.16, 1.14 | 30% (311) | 42% (275) | 30% (311) | 30% (311) | 43% (275) | 42% (275) | 43% (275) |
| us-burger-no-bun#0 Cheeseburger, double patty, without bun | 0.90, 0.80, 0.81, 0.78, 0.80 | 21% (680) | 21% (785) | 21% (680) | 21% (680) | 21% (785) | 21% (785) | 21% (785) |
| us-burger-no-bun#1 Potatoes, french fries, fried | 1.09, 1.10, 1.10, 1.09, 1.10 | 4% (401) | 3% (365) | 4% (401) | 4% (401) | 3% (365) | 3% (365) | 3% (365) |
| kr-ramyun-branded#0 Noodles, instant, spicy, cooked | 0.98, 1.08, 1.12, 1.08, 0.96 | 98% (2348) | 101% (2087) | 84% (729) | 98% (2348) | 84% (647) | 101% (2087) | 85% (647) |
| mx-tacos-prep#0 Tacos, chicken, grilled | 0.92, 0.89, 0.80, 0.82, 0.96 | 19% (490) | 5% (559) | 19% (490) | 19% (490) | 5% (559) | 5% (587) | 5% (587) |
| mx-tacos-prep#1 Guacamole | 1.00, 1.05, 1.00, 0.98, 1.05 | 5% (56) | 9% (55) | 5% (56) | 5% (56) | 9% (55) | 9% (55) | 9% (55) |
| gb-full-english-partial#0 Full English breakfast, cooked | 1.25, 1.32, 1.23, 1.24, 1.24 | 26% (1423) | 19% (1139) | 26% (1423) | 29% (954) | 19% (1139) | 15% (954) | 15% (954) |
| it-carbonara-grams#0 Spaghetti, carbonara, prepared | 1.11, 1.04, 1.00, 0.89, 1.05 | 41% (534) | 65% (497) | 41% (534) | 41% (534) | 65% (497) | 65% (497) | 65% (497) |
| ng-jollof-plantain#0 Rice, jollof, cooked | 1.17, 1.20, 1.25, 1.26, 1.33 | 13% (479) | 14% (379) | 13% (479) | 13% (479) | 14% (379) | 14% (379) | 14% (379) |
| ng-jollof-plantain#1 Plantains, ripe, fried | 1.15, 1.08, 1.10, 1.05, 1.12 | 17% (211) | 14% (192) | 17% (211) | 17% (211) | 14% (192) | 14% (192) | 14% (192) |

| Variant | Median spread | Mean spread | Worst | Items over 25% |
|---|---|---|---|---|
| as-is | 20% | 29% | 175% | 11/26 |
| rescale | 16% | 30% | 209% | 10/26 |
| cooked | 20% | 29% | 175% | 11/26 |
| units | 20% | 30% | 175% | 11/26 |
| rescale+cooked | 16% | 29% | 209% | 10/26 |
| rescale+units | 14% | 30% | 209% | 10/26 |
| rescale+cooked+units | 14% | 29% | 209% | 10/26 |

Sum ratio over 130 component runs: median 1.00, min 0.62, max 1.38; within 0.9-1.1: 79/130; rescale skipped by guard: 0.

## Rows changed by the cooked variant

| Canonical name | Pipeline row (kcal/100 g) | Cooked-aware row (kcal/100 g) |
|---|---|---|
| Ginger, cooked | Ginger root, raw (80) | Ginger root, pickled (20) |
| Noodles, instant, spicy, cooked | INSTANT NOODLES (478) | Noodles, cooked (137) |
| Soup, broth, instant noodle seasoning, prepared | CHICKEN NOODLE READY TO SERVE SOUP (41) | Soup, stock, chicken, home-prepared (36) |

