# Variant scores: 2026-11-30-golden-baseline (pass-2 prompt: snapshot)

Each cell: spread (max - min) / median, then median nominal kcal. Rescale guard (0.25, 4.0); cooked margin 0.08.

## E2E per case

| Item | Sum ratio (ingredients / component) | as-is | rescale | cooked | units | rescale+cooked | rescale+units | rescale+cooked+units |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana  | 1.00, 1.00, 1.00 | 2% (105) | 2% (105) | 2% (105) | 2% (105) | 2% (105) | 0% (112) | 0% (112) |
| ctrl-rice-grams  | 1.00, 1.00, 1.00 | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) |
| in-thali-unstated  | 1.00, 1.22, 1.00, 1.00, 1.00, 1.00, 1.14, 1.00, 1.00 ... | 35% (973) | 27% (939) | 35% (973) | 35% (973) | 27% (939) | 27% (939) | 27% (939) |
| in-idli-misspelled  | 1.00, 1.08, 1.00, 0.84, 1.12, 0.88, 0.95, 1.05, 1.13 | 70% (339) | 85% (331) | 70% (339) | 70% (339) | 85% (331) | 91% (301) | 91% (301) |
| in-masala-dosa-removal  | 0.72, 0.55, 0.62 | 17% (327) | 43% (523) | 17% (327) | 17% (327) | 43% (523) | 43% (523) | 43% (523) |
| in-hinglish-poha-chai  | 0.61, 1.06, 0.71, 1.00, 1.16, 1.01 | 3% (518) | 48% (723) | 3% (518) | 3% (518) | 48% (723) | 48% (723) | 48% (723) |
| in-butter-chicken-addition  | 1.21, 0.96, 1.00, 1.19, 1.05, 1.00, 1.11, 1.06, 1.00 | 6% (1399) | 8% (1321) | 6% (1398) | 6% (1399) | 8% (1319) | 8% (1321) | 8% (1319) |
| in-palak-tofu-substitution  (guarded 1) | 1.16, 1.24, 338.00 | 35% (333) | 59% (288) | 35% (333) | 35% (333) | 59% (288) | 59% (288) | 59% (288) |
| us-burger-no-bun  | 0.90, 1.10, 0.84, 1.12, 0.88, 1.07 | 15% (990) | 13% (1043) | 15% (990) | 15% (990) | 13% (1043) | 13% (1043) | 13% (1043) |
| kr-ramyun-branded  | 1.25, 1.00, 1.03, 1.00 | 354% (693) | 276% (693) | 227% (256) | 354% (693) | 165% (251) | 276% (693) | 165% (251) |
| mx-tacos-prep  | 1.01, 1.00, 0.97, 0.86, 1.02 | 16% (546) | 14% (600) | 16% (546) | 16% (546) | 14% (600) | 20% (593) | 20% (593) |
| gb-full-english-partial  | 1.08, 1.00, 1.21 | 19% (1070) | 14% (886) | 19% (1070) | 19% (1070) | 14% (886) | 14% (886) | 14% (886) |
| it-carbonara-grams  | 1.08, 1.00, 1.00 | 55% (520) | 61% (503) | 4% (505) | 55% (520) | 5% (500) | 61% (503) | 5% (500) |
| ng-jollof-plantain  | 1.18, 1.00, 1.24, 1.08, 1.15, 1.07 | 7% (720) | 5% (621) | 7% (720) | 7% (720) | 5% (621) | 5% (621) | 5% (621) |

| Variant | Median spread | Mean spread | Worst | Items over 25% |
|---|---|---|---|---|
| as-is | 17% | 45% | 354% | 5/14 |
| rescale | 20% | 47% | 276% | 7/14 |
| cooked | 16% | 33% | 227% | 4/14 |
| units | 17% | 45% | 354% | 5/14 |
| rescale+cooked | 14% | 35% | 165% | 6/14 |
| rescale+units | 23% | 48% | 276% | 7/14 |
| rescale+cooked+units | 17% | 36% | 165% | 6/14 |

Sum ratio over 78 component runs: median 1.00, min 0.55, max 338.00; within 0.9-1.1: 46/78; rescale skipped by guard: 1.

## Pass 2 on frozen components

| Item | Sum ratio (ingredients / component) | as-is | rescale | cooked | units | rescale+cooked | rescale+units | rescale+cooked+units |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana#0 Bananas, raw | 1.00, 1.00, 1.00 | 0% (107) | 0% (107) | 0% (107) | 0% (107) | 0% (107) | 0% (112) | 0% (112) |
| ctrl-rice-grams#0 Rice, white, cooked | 1.00, 1.00, 1.00 | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) | 0% (195) |
| in-thali-unstated#0 Roti, whole wheat, cooked | 1.50, 1.00, 1.21 | 23% (365) | 21% (302) | 23% (365) | 23% (365) | 21% (302) | 21% (302) | 21% (302) |
| in-thali-unstated#1 Lentil dal, cooked | 1.00, 1.00, 1.00 | 4% (171) | 4% (171) | 4% (171) | 4% (171) | 4% (171) | 4% (171) | 4% (171) |
| in-thali-unstated#2 Rice, white, cooked | 1.00, 1.00, 1.00 | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) | 0% (208) |
| in-thali-unstated#3 Okra, cooked, with spices | 1.17, 1.15, 1.11 | 6% (158) | 9% (140) | 6% (158) | 6% (158) | 9% (140) | 9% (140) | 9% (140) |
| in-thali-unstated#4 Raita, yogurt-based, with vegetables | 1.00, 0.99, 1.27 | 13% (69) | 17% (66) | 13% (69) | 13% (69) | 17% (66) | 17% (66) | 17% (66) |
| in-idli-misspelled#0 Idli, steamed | 0.94, 1.00, 0.80 | 58% (153) | 43% (192) | 58% (153) | 58% (153) | 43% (192) | 42% (162) | 42% (162) |
| in-idli-misspelled#1 Soup, sambar | 1.37, 1.23, 1.08 | 30% (148) | 18% (134) | 30% (148) | 30% (148) | 18% (134) | 18% (134) | 18% (134) |
| in-idli-misspelled#2 Chutney, coconut | 0.94, 0.97, 0.97 | 41% (92) | 44% (95) | 41% (92) | 41% (92) | 44% (95) | 44% (95) | 44% (95) |
| in-masala-dosa-removal#0 Dosa, plain, cooked | 0.77, 0.65, 0.86 | 30% (308) | 3% (406) | 30% (308) | 30% (308) | 3% (406) | 3% (406) | 3% (406) |
| in-hinglish-poha-chai#0 Poha, prepared, cooked | 0.64, 0.68, 0.57 | 17% (484) | 5% (781) | 17% (484) | 17% (484) | 5% (781) | 5% (781) | 5% (781) |
| in-hinglish-poha-chai#1 Tea, black, with milk and sugar | 1.11, 1.09, 0.99 | 11% (36) | 14% (36) | 11% (36) | 11% (36) | 14% (36) | 14% (36) | 14% (36) |
| in-butter-chicken-addition#0 Chicken, butter chicken, cooked | 1.10, 1.06, 1.14 | 13% (545) | 19% (495) | 13% (544) | 13% (545) | 19% (494) | 19% (495) | 19% (494) |
| in-butter-chicken-addition#1 Bread, naan, buttered | 0.97, 1.06, 1.05 | 8% (770) | 1% (737) | 8% (770) | 8% (770) | 1% (737) | 1% (737) | 1% (737) |
| in-butter-chicken-addition#2 Butter, salted | 1.00, 1.00, 1.00 | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) | 0% (108) |
| in-palak-tofu-substitution#0 Spinach, Indian style, cooked | 1.15, 1.03, 1.18 | 30% (293) | 25% (284) | 30% (293) | 30% (293) | 24% (284) | 25% (284) | 24% (284) |
| us-burger-no-bun#0 Cheeseburger, double patty, without bun | 0.80, 0.97, 0.83 | 16% (648) | 25% (770) | 16% (648) | 16% (648) | 25% (770) | 25% (770) | 25% (770) |
| us-burger-no-bun#1 Potatoes, french fries, fried | 1.10, 1.09, 1.13 | 13% (401) | 9% (365) | 13% (401) | 13% (401) | 9% (365) | 9% (365) | 9% (365) |
| kr-ramyun-branded#0 Noodles, instant, spicy, cooked | 0.96, 1.00, 1.00 | 345% (672) | 362% (672) | 78% (672) | 345% (672) | 84% (672) | 362% (672) | 84% (672) |
| mx-tacos-prep#0 Tacos, chicken, grilled | 0.66, 0.73, 0.70 | 13% (384) | 10% (571) | 13% (384) | 13% (384) | 10% (571) | 10% (600) | 10% (600) |
| mx-tacos-prep#1 Guacamole | 1.00, 1.03, 1.07 | 5% (56) | 2% (55) | 5% (56) | 5% (56) | 2% (55) | 2% (55) | 2% (55) |
| gb-full-english-partial#0 Full English breakfast, cooked | 1.09, 1.03, 1.30 | 25% (1080) | 10% (1004) | 25% (1080) | 25% (1080) | 10% (1004) | 10% (1004) | 10% (1004) |
| it-carbonara-grams#0 Spaghetti, carbonara, prepared | 0.84, 1.09, 0.99 | 34% (532) | 64% (501) | 34% (532) | 34% (532) | 64% (501) | 64% (501) | 64% (501) |
| ng-jollof-plantain#0 Rice, jollof, cooked | 1.17, 1.20, 1.24 | 8% (488) | 11% (417) | 8% (488) | 8% (488) | 11% (417) | 11% (417) | 11% (417) |
| ng-jollof-plantain#1 Plantains, ripe, fried | 1.00, 1.10, 1.03 | 12% (197) | 8% (192) | 12% (197) | 12% (197) | 8% (192) | 8% (192) | 8% (192) |

| Variant | Median spread | Mean spread | Worst | Items over 25% |
|---|---|---|---|---|
| as-is | 13% | 29% | 345% | 7/26 |
| rescale | 10% | 28% | 362% | 5/26 |
| cooked | 13% | 19% | 78% | 7/26 |
| units | 13% | 29% | 345% | 7/26 |
| rescale+cooked | 10% | 17% | 84% | 5/26 |
| rescale+units | 10% | 28% | 362% | 5/26 |
| rescale+cooked+units | 10% | 17% | 84% | 5/26 |

Sum ratio over 78 component runs: median 1.00, min 0.57, max 1.50; within 0.9-1.1: 47/78; rescale skipped by guard: 0.

## Rows changed by the cooked variant

| Canonical name | Pipeline row (kcal/100 g) | Cooked-aware row (kcal/100 g) |
|---|---|---|
| Ginger, cooked | Ginger root, raw (80) | Ginger root, pickled (20) |
| Noodles, instant, spicy, cooked | INSTANT NOODLES (478) | Noodles, cooked (137) |
| Noodles, ramen, instant, cooked | INSTANT NOODLES (478) | Noodles, cooked (137) |
| Pasta, dry, cooked | Pasta, dry, unenriched (371) | Pasta, cooked (157) |

