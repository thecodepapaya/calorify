# Golden set report: 2026-12-01-p2-served (cases v1)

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
| in-thali-unstated | Roti, whole wheat, cooked | 5/5 | 359, 359, 359, 359, 359 | 0% | 1 x5 |
| in-thali-unstated | Lentil dal, cooked | 5/5 | 160, 215, 184, 154, 168 | 36% | 2 x2, 6, 7, 5 |
| in-thali-unstated | Rice, white, cooked | 5/5 | 208, 208, 208, 208, 208 | 0% | 1 x5 |
| in-thali-unstated | Okra, cooked, with spices | 5/5 | 167, 176, 170, 184, 149 | 21% | 4 x2, 6 x2, 8 |
| in-thali-unstated | Raita, yogurt-based, with vegetables | 5/5 | 68, 65, 62, 63, 65 | 9% | 6 x3, 7 x2 |
| in-idli-misspelled | Idli, steamed | 5/5 | 100, 111, 83, 111, 91 | 28% | 3 x3, 2 x2 |
| in-idli-misspelled | Soup, sambar | 5/5 | 135, 110, 152, 140, 123 | 31% | 12 x2, 8 x2, 9 |
| in-idli-misspelled | Chutney, coconut | 5/5 | 70, 86, 68, 91, 61 | 43% | 7 x3, 8, 6 |
| in-masala-dosa-removal | Dosa, plain, cooked | 5/5 | 148, 183, 135, 163, 164 | 29% | 4 x3, 3 x2 |
| in-hinglish-poha-chai | Poha, prepared, cooked | 5/5 | 419, 419, 436, 460, 473 | 12% | 12 x2, 8, 7, 10 |
| in-hinglish-poha-chai | Tea, black, with milk and sugar | 5/5 | 36, 53, 32, 32, 48 | 58% | 3 x3, 4 x2 |
| in-butter-chicken-addition | Chicken, butter chicken, cooked | 5/5 | 525, 454, 505, 450, 441 | 19% | 14 x2, 9, 8, 12 |
| in-butter-chicken-addition | Bread, naan, buttered | 5/5 | 694, 694, 765, 694, 699 | 10% | 2 x5 |
| in-butter-chicken-addition | Butter, salted | 5/5 | 108, 108, 108, 108, 108 | 0% | 1 x5 |
| in-palak-tofu-substitution | Spinach, Indian style, cooked | 5/5 | 256, 220, 282, 267, 275 | 23% | 11 x2, 9, 7, 8 |
| us-burger-no-bun | Cheeseburger, double patty, without bun | 5/5 | 723, 616, 722, 631, 698 | 15% | 6 x2, 4, 10, 8 |
| us-burger-no-bun | Potatoes, french fries, fried | 5/5 | 277, 277, 277, 277, 277 | 0% | 1 x5 |
| kr-ramyun-branded | Noodles, instant, spicy, cooked | 4/5 | 2844, 2695, 2704, 2721 | 5% | 3 x3, 4 |
| mx-tacos-prep | Tacos, chicken, grilled | 5/5 | 404, 434, 426, 420, 420 | 7% | 6 x3, 3 x2 |
| mx-tacos-prep | Guacamole | 5/5 | 50, 53, 53, 54, 53 | 8% | 7 x5 |
| gb-full-english-partial | Full English breakfast, cooked | 5/5 | 1585, 983, 1464, 1757, 971 | 54% | 10 x3, 9, 8 |
| it-carbonara-grams | Spaghetti, carbonara, prepared | 5/5 | 519, 761, 463, 498, 479 | 60% | 5 x2, 6, 7, 4 |
| ng-jollof-plantain | Rice, jollof, cooked | 5/5 | 402, 333, 402, 441, 423 | 27% | 8, 6, 11, 5, 10 |
| ng-jollof-plantain | Plantains, ripe, fried | 5/5 | 275, 424, 275, 230, 222 | 73% | 2 x4, 3 |
- FAILED kr-ramyun-branded#0: portion_validation: Egg, boiled: EXACT portion requires per_unit_grams

129 model calls recorded: 133,668 input and 48,567 output tokens.
