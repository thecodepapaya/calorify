# Golden set report: 2026-12-01-p2-snapshot (cases v1)

## E2E: calories per case

| Case | Tags | OK | Nominal kcal per run | Median | Spread | Components per run |
|---|---|---|---|---|---|---|
| ctrl-banana | control | 0/0 |  | - | - |  |
| ctrl-rice-grams | control, global | 0/0 |  | - | - |  |
| in-thali-unstated | no-survey-row, unstated-amount, spelling | 0/0 |  | - | - |  |
| in-idli-misspelled | survey-row, spelling | 0/0 |  | - | - |  |
| in-masala-dosa-removal | survey-row, modifier-removal | 0/0 |  | - | - |  |
| in-hinglish-poha-chai | no-survey-row, unstated-amount, spelling, modifier-removal | 0/0 |  | - | - |  |
| in-butter-chicken-addition | modifier-addition, branded-restaurant | 0/0 |  | - | - |  |
| in-palak-tofu-substitution | survey-row, modifier-substitution | 0/0 |  | - | - |  |
| us-burger-no-bun | survey-row, modifier-removal, global | 0/0 |  | - | - |  |
| kr-ramyun-branded | branded-restaurant, modifier-addition, global | 0/0 |  | - | - |  |
| mx-tacos-prep | modifier-preparation, spelling, global | 0/0 |  | - | - |  |
| gb-full-english-partial | unstated-amount, modifier-partial, global | 0/0 |  | - | - |  |
| it-carbonara-grams | no-survey-row, global | 0/0 |  | - | - |  |
| ng-jollof-plantain | no-survey-row, unstated-amount, global | 0/0 |  | - | - |  |

## Spread by tag

| Tag | Cases | Median spread | Worst |
|---|---|---|---|
| branded-restaurant | 2 | - | - |
| control | 2 | - | - |
| global | 7 | - | - |
| modifier-addition | 2 | - | - |
| modifier-partial | 1 | - | - |
| modifier-preparation | 1 | - | - |
| modifier-removal | 3 | - | - |
| modifier-substitution | 1 | - | - |
| no-survey-row | 4 | - | - |
| spelling | 4 | - | - |
| survey-row | 4 | - | - |
| unstated-amount | 4 | - | - |

## Pass 1: expected components across repeats

| Case | Component | Found | Kind | Count / grams value | Per-unit grams | USDA per-unit | Nominal grams | Grams spread | Origin | Canonical names |
|---|---|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 0/0 |  |  |  | 126 |  | - |  |  |
| ctrl-rice-grams | rice | 0/0 |  |  |  | - |  | - |  |  |
| in-thali-unstated | roti | 0/0 |  |  |  | 27, 40, 52 |  | - |  |  |
| in-thali-unstated | dal | 0/0 |  |  |  | - |  | - |  |  |
| in-thali-unstated | rice | 0/0 |  |  |  | - |  | - |  |  |
| in-thali-unstated | bhindi | 0/0 |  |  |  | - |  | - |  |  |
| in-thali-unstated | raita | 0/0 |  |  |  | - |  | - |  |  |
| in-idli-misspelled | idli | 0/0 |  |  |  | 38 |  | - |  |  |
| in-idli-misspelled | sambar | 0/0 |  |  |  | - |  | - |  |  |
| in-idli-misspelled | chutney | 0/0 |  |  |  | - |  | - |  |  |
| in-masala-dosa-removal | dosa | 0/0 |  |  |  | 113, 267, 523 |  | - |  |  |
| in-hinglish-poha-chai | poha | 0/0 |  |  |  | - |  | - |  |  |
| in-hinglish-poha-chai | chai | 0/0 |  |  |  | 240 |  | - |  |  |
| in-butter-chicken-addition | butter-chicken | 0/0 |  |  |  | - |  | - |  |  |
| in-butter-chicken-addition | naan | 0/0 |  |  |  | 44, 177 |  | - |  |  |
| in-butter-chicken-addition | extra-butter (optional) | 0/0 |  |  |  | - |  | - |  |  |
| in-palak-tofu-substitution | palak | 0/0 |  |  |  | 200 |  | - |  |  |
| us-burger-no-bun | burger | 0/0 |  |  |  | - |  | - |  |  |
| us-burger-no-bun | fries | 0/0 |  |  |  | - |  | - |  |  |
| kr-ramyun-branded | ramyun | 0/0 |  |  |  | - |  | - |  |  |
| kr-ramyun-branded | egg (optional) | 0/0 |  |  |  | 50 |  | - |  |  |
| mx-tacos-prep | taco | 0/0 |  |  |  | 105 |  | - |  |  |
| mx-tacos-prep | guacamole | 0/0 |  |  |  | - |  | - |  |  |
| gb-full-english-partial | sausage (optional) | 0/0 |  |  |  | 35 |  | - |  |  |
| gb-full-english-partial | bacon (optional) | 0/0 |  |  |  | 8 |  | - |  |  |
| gb-full-english-partial | egg (optional) | 0/0 |  |  |  | 55 |  | - |  |  |
| gb-full-english-partial | beans (optional) | 0/0 |  |  |  | - |  | - |  |  |
| gb-full-english-partial | toast (optional) | 0/0 |  |  |  | 25 |  | - |  |  |
| it-carbonara-grams | carbonara | 0/0 |  |  |  | - |  | - |  |  |
| ng-jollof-plantain | jollof | 0/0 |  |  |  | - |  | - |  |  |
| ng-jollof-plantain | plantain | 0/0 |  |  |  | - |  | - |  |  |

## Pass 2 on frozen components

| Case | Component | OK | kcal per run | Spread | Ingredient count per run |
|---|---|---|---|---|---|
| ctrl-banana | Bananas, raw | 5/5 | 107, 107, 107, 107, 107 | 0% | 1 x5 |
| ctrl-rice-grams | Rice, white, cooked | 5/5 | 195, 195, 195, 195, 195 | 0% | 1 x5 |
| in-thali-unstated | Roti, whole wheat, cooked | 5/5 | 359, 359, 359, 463, 398 | 29% | 1 x4, 2 |
| in-thali-unstated | Lentil dal, cooked | 5/5 | 177, 188, 177, 177, 177 | 6% | 2 x4, 6 |
| in-thali-unstated | Rice, white, cooked | 5/5 | 208, 208, 208, 208, 208 | 0% | 1 x5 |
| in-thali-unstated | Okra, cooked, with spices | 5/5 | 150, 152, 155, 154, 145 | 7% | 4 x4, 7 |
| in-thali-unstated | Raita, yogurt-based, with vegetables | 5/5 | 65, 70, 65, 69, 62 | 12% | 4 x4, 5 |
| in-idli-misspelled | Idli, steamed | 5/5 | 98, 97, 101, 274, 103 | 175% | 3 x4, 2 |
| in-idli-misspelled | Soup, sambar | 5/5 | 153, 106, 147, 146, 141 | 32% | 8 x3, 7 x2 |
| in-idli-misspelled | Chutney, coconut | 5/5 | 49, 52, 61, 54, 64 | 28% | 6 x4, 8 |
| in-masala-dosa-removal | Dosa, plain, cooked | 5/5 | 308, 260, 285, 211, 253 | 37% | 3 x4, 4 |
| in-hinglish-poha-chai | Poha, prepared, cooked | 5/5 | 485, 465, 952, 503, 502 | 97% | 12 x2, 10 x2, 13 |
| in-hinglish-poha-chai | Tea, black, with milk and sugar | 5/5 | 37, 38, 35, 36, 48 | 35% | 3 x5 |
| in-butter-chicken-addition | Chicken, butter chicken, cooked | 5/5 | 558, 532, 490, 539, 599 | 20% | 11 x3, 10, 12 |
| in-butter-chicken-addition | Bread, naan, buttered | 5/5 | 684, 722, 784, 784, 722 | 14% | 2 x4, 1 |
| in-butter-chicken-addition | Butter, salted | 5/5 | 108, 108, 108, 108, 108 | 0% | 1 x5 |
| in-palak-tofu-substitution | Spinach, Indian style, cooked | 5/5 | 311, 379, 307, 287, 325 | 30% | 9 x4, 8 |
| us-burger-no-bun | Cheeseburger, double patty, without bun | 5/5 | 697, 680, 634, 566, 708 | 21% | 2 x2, 6, 3, 5 |
| us-burger-no-bun | Potatoes, french fries, fried | 5/5 | 383, 401, 401, 383, 401 | 4% | 2 x4, 3 |
| kr-ramyun-branded | Noodles, instant, spicy, cooked | 5/5 | 756, 649, 2348, 2940, 2582 | 98% | 4 x2, 2 x2, 3 |
| mx-tacos-prep | Tacos, chicken, grilled | 5/5 | 502, 490, 453, 457, 548 | 19% | 3 x4, 4 |
| mx-tacos-prep | Guacamole | 5/5 | 58, 56, 55, 58, 56 | 5% | 7 x3, 5 x2 |
| gb-full-english-partial | Full English breakfast, cooked | 5/5 | 1423, 1544, 1180, 1252, 1430 | 26% | 10 x2, 9 x2, 8 |
| it-carbonara-grams | Spaghetti, carbonara, prepared | 5/5 | 534, 511, 494, 714, 535 | 41% | 6 x4, 7 |
| ng-jollof-plantain | Rice, jollof, cooked | 5/5 | 441, 501, 476, 479, 485 | 13% | 11 x2, 7, 9, 10 |
| ng-jollof-plantain | Plantains, ripe, fried | 5/5 | 217, 194, 211, 205, 229 | 17% | 2 x5 |

130 model calls recorded: 114,820 input and 44,834 output tokens.
