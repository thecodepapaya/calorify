# Golden set report: golden-2026-11-30-base (cases v1)

## E2E: calories per case

| Case | Tags | OK | Nominal kcal per run | Median | Spread | Components per run |
|---|---|---|---|---|---|---|
| ctrl-banana | control | 3/3 | 107, 105, 105 | 105 | 2% | 1 x3 |
| ctrl-rice-grams | control, global | 3/3 | 195, 195, 195 | 195 | 0% | 1 x3 |
| in-thali-unstated | no-survey-row, unstated-amount, spelling | 3/3 | 973, 738, 1081 | 973 | 35% | 5 x3 |
| in-idli-misspelled | survey-row, spelling | 3/3 | 264, 501, 339 | 339 | 70% | 3 x3 |
| in-masala-dosa-removal | survey-row, modifier-removal | 3/3 | 289, 345, 327 | 327 | 17% | 1 x3 |
| in-hinglish-poha-chai | no-survey-row, unstated-amount, spelling, modifier-removal | 3/3 | 511, 527, 518 | 518 | 3% | 2 x3 |
| in-butter-chicken-addition | modifier-addition, branded-restaurant | 3/3 | 1399, 1334, 1424 | 1399 | 6% | 3 x3 |
| in-palak-tofu-substitution | survey-row, modifier-substitution | 3/3 | 333, 279, 396 | 333 | 35% | 1 x3 |
| us-burger-no-bun | survey-row, modifier-removal, global | 3/3 | 1080, 990, 927 | 990 | 15% | 2 x3 |
| kr-ramyun-branded | branded-restaurant, modifier-addition, global | 3/3 | 2707, 693, 256 | 693 | 354% | 1 x2, 2 |
| mx-tacos-prep | modifier-preparation, spelling, global | 3/3 | 606, 516, 546 | 546 | 16% | 2 x2, 1 |
| gb-full-english-partial | unstated-amount, modifier-partial, global | 3/3 | 1072, 870, 1070 | 1070 | 19% | 1 x3 |
| it-carbonara-grams | no-survey-row, global | 3/3 | 520, 790, 505 | 520 | 55% | 1 x3 |
| ng-jollof-plantain | no-survey-row, unstated-amount, global | 3/3 | 688, 735, 720 | 720 | 7% | 2 x3 |

Spread = (max - min) / median. Median spread 17%, worst 354%.


## Spread by tag

| Tag | Cases | Median spread | Worst |
|---|---|---|---|
| branded-restaurant | 2 | 180% | 354% |
| control | 2 | 1% | 2% |
| global | 7 | 16% | 354% |
| modifier-addition | 2 | 180% | 354% |
| modifier-partial | 1 | 19% | 19% |
| modifier-preparation | 1 | 16% | 16% |
| modifier-removal | 3 | 15% | 17% |
| modifier-substitution | 1 | 35% | 35% |
| no-survey-row | 4 | 21% | 55% |
| spelling | 4 | 26% | 70% |
| survey-row | 4 | 26% | 70% |
| unstated-amount | 4 | 13% | 35% |

## Pass 1: expected components across repeats

| Case | Component | Found | Kind | Count / grams value | Per-unit grams | USDA per-unit | Nominal grams | Grams spread | Origin | Canonical names |
|---|---|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 3/3 | EXACT x3 | 1 x3 | 118 x2, 120 | 126 | 118 x2, 120 | 2% | USER_STATED x3 | Bananas, raw x3 |
| ctrl-rice-grams | rice | 3/3 | BULK x3 | 150 x3 | None x3 | - | 150 x3 | 0% | USER_STATED x3 | Rice, white, cooked x3 |
| in-thali-unstated | roti | 3/3 | EXACT x3 | 3 x3 | 40 x3 | 27, 40, 52 | 120 x3 | 0% | USER_STATED x3 | Roti, whole wheat, cooked x3 |
| in-thali-unstated | dal | 3/3 | BULK x3 | 180 x3 | None x3 | - | 180 x3 | 0% | MODEL_INFERRED x3 | Lentil curry, cooked x2, Lentil dal, cooked |
| in-thali-unstated | rice | 3/3 | BULK x3 | 180 x2, 160 | None x3 | - | 180 x2, 160 | 11% | MODEL_INFERRED x3 | Rice, white, cooked x3 |
| in-thali-unstated | bhindi | 3/3 | BULK x3 | 120 x2, 130 | None x3 | - | 120 x2, 130 | 8% | MODEL_INFERRED x3 | Okra, cooked, with spices, Okra, cooked, with oil, Okra, cooked |
| in-thali-unstated | raita | 3/3 | BULK x3 | 100 x3 | None x3 | - | 100 x3 | 0% | MODEL_INFERRED x3 | Raita, yogurt-based x2, Raita, yogurt-based, with vegetables |
| in-idli-misspelled | idli | 3/3 | EXACT x3 | 2 x3 | 45, 40, 50 | 38 | 90, 80, 100 | 22% | USER_STATED x3 | Idli, rice and black gram, steamed x2, Idli, steamed |
| in-idli-misspelled | sambar | 3/3 | BULK x3 | 140, 175, 150 | None x3 | - | 140, 175, 150 | 23% | MODEL_INFERRED x3 | Sambar, South Indian style x2, Soup, sambar |
| in-idli-misspelled | chutney | 3/3 | BULK x3 | 35, 40, 30 | None x3 | - | 35, 40, 30 | 29% | MODEL_INFERRED x3 | Chutney, coconut x3 |
| in-masala-dosa-removal | dosa | 3/3 | EXACT x3 | 1 x3 | 100, 150, 130 | 113, 267, 523 | 100, 150, 130 | 38% | MODEL_INFERRED x3 | Dosa, plain, cooked x2, Dosa, plain, prepared |
| in-hinglish-poha-chai | poha | 3/3 | BULK x3 | 275 x3 | None x3 | - | 275 x3 | 0% | MODEL_INFERRED x3 | Poha, prepared, cooked x2, Poha, cooked |
| in-hinglish-poha-chai | chai | 3/3 | BULK x3 | 200 x3 | None x3 | 240 | 200 x3 | 0% | MODEL_INFERRED x3 | Tea, black, with milk and sugar x2, Tea, black, prepared, with milk and sugar |
| in-butter-chicken-addition | butter-chicken | 3/3 | BULK x3 | 275 x3 | None x3 | - | 275 x3 | 0% | MODEL_INFERRED x3 | Chicken, butter chicken, cooked x3 |
| in-butter-chicken-addition | naan | 3/3 | EXACT x3 | 2 x3 | 110 x3 | 44, 177 | 220 x3 | 0% | USER_STATED x3 | Bread, naan, buttered x2, Naan, butter, cooked |
| in-butter-chicken-addition | extra-butter (optional) | 3/3 | BULK x3 | 10 x2, 15 | None x3 | - | 10 x2, 15 | 50% | MODEL_INFERRED x3 | Butter, salted x3 |
| in-palak-tofu-substitution | palak | 3/3 | BULK x3 | 275 x2, 1 | None x3 | 200 | 275 x2, 1 | 100% | USER_STATED x2, MODEL_INFERRED | Spinach, Indian style, cooked, Spinach, with tofu, cooked, Spinach, cooked, with tofu, Indian style |
| us-burger-no-bun | burger | 3/3 | EXACT x3 | 1 x3 | 250 x2, 300 | - | 250 x2, 300 | 20% | MODEL_INFERRED x3 | Cheeseburger, double patty, no bun x2, Cheeseburger, double patty, without bun |
| us-burger-no-bun | fries | 3/3 | BULK x3 | 140 x2, 150 | None x3 | - | 140 x2, 150 | 7% | MODEL_INFERRED x3 | Potatoes, french fries, fried, Potatoes, french fries, deep fried, Potatoes, french fries, deep-fried |
| kr-ramyun-branded | ramyun | 3/3 | BULK x3 | 550 x2, 600 | None x3 | - | 550 x2, 600 | 9% | MODEL_INFERRED x3 | Noodles, instant, spicy, cooked, Noodles, ramen, instant, prepared, Soup, ramen, instant, prepared |
| kr-ramyun-branded | egg (optional) | 1/3 | EXACT | 1 | 50 | 50 | 50 | - | MODEL_INFERRED | Egg, whole, raw |
| mx-tacos-prep | taco | 3/3 | EXACT x3 | 3 x3 | 110 x2, 100 | 105 | 330 x2, 300 | 9% | USER_STATED x3 | Tacos, chicken, grilled x2, Tacos, chicken, grilled, with guacamole |
| mx-tacos-prep | guacamole | 2/3 | BULK x2 | 40, 60 | None x2 | - | 40, 60 | 40% | MODEL_INFERRED x2 | Guacamole x2 |
| gb-full-english-partial | sausage (optional) | 0/3 |  |  |  | 35 |  | - |  |  |
| gb-full-english-partial | bacon (optional) | 0/3 |  |  |  | 8 |  | - |  |  |
| gb-full-english-partial | egg (optional) | 0/3 |  |  |  | 55 |  | - |  |  |
| gb-full-english-partial | beans (optional) | 0/3 |  |  |  | - |  | - |  |  |
| gb-full-english-partial | toast (optional) | 0/3 |  |  |  | 25 |  | - |  |  |
| it-carbonara-grams | carbonara | 3/3 | BULK x3 | 200 x3 | None x3 | - | 200 x3 | 0% | USER_STATED x3 | Spaghetti, carbonara, prepared, Spaghetti, carbonara, Spaghetti with cream sauce, cooked |
| ng-jollof-plantain | jollof | 3/3 | BULK x3 | 300 x3 | None x3 | - | 300 x3 | 0% | MODEL_INFERRED x3 | Rice, jollof, cooked x2, Rice, white, cooked, with tomato-based sauce, jollof |
| ng-jollof-plantain | plantain | 3/3 | BULK x2, EXACT | 100, 120, 6 | None x2, 25 | - | 100, 120, 150 | 42% | MODEL_INFERRED x3 | Plantains, ripe, fried x2, Plantains, cooked, fried |

## Pass 2 on frozen components

| Case | Component | OK | kcal per run | Spread | Ingredient count per run |
|---|---|---|---|---|---|
| ctrl-banana | Bananas, raw | 3/3 | 107, 107, 107 | 0% | 1 x3 |
| ctrl-rice-grams | Rice, white, cooked | 3/3 | 195, 195, 195 | 0% | 1 x3 |
| in-thali-unstated | Roti, whole wheat, cooked | 3/3 | 444, 359, 365 | 23% | 2 x2, 1 |
| in-thali-unstated | Lentil dal, cooked | 3/3 | 177, 171, 171 | 4% | 2 x3 |
| in-thali-unstated | Rice, white, cooked | 3/3 | 208, 208, 208 | 0% | 1 x3 |
| in-thali-unstated | Okra, cooked, with spices | 3/3 | 152, 161, 158 | 6% | 8, 5, 4 |
| in-thali-unstated | Raita, yogurt-based, with vegetables | 3/3 | 69, 65, 74 | 13% | 7 x2, 4 |
| in-idli-misspelled | Idli, steamed | 3/3 | 105, 193, 153 | 58% | 3 x2, 2 |
| in-idli-misspelled | Soup, sambar | 3/3 | 184, 140, 148 | 30% | 9 x2, 10 |
| in-idli-misspelled | Chutney, coconut | 3/3 | 98, 60, 92 | 41% | 6 x2, 5 |
| in-masala-dosa-removal | Dosa, plain, cooked | 3/3 | 308, 264, 356 | 30% | 3 x2, 4 |
| in-hinglish-poha-chai | Poha, prepared, cooked | 3/3 | 484, 534, 452 | 17% | 10 x3 |
| in-hinglish-poha-chai | Tea, black, with milk and sugar | 3/3 | 35, 39, 36 | 11% | 3 x3 |
| in-butter-chicken-addition | Chicken, butter chicken, cooked | 3/3 | 545, 551, 482 | 13% | 12 x2, 13 |
| in-butter-chicken-addition | Bread, naan, buttered | 3/3 | 722, 784, 770 | 8% | 2 x3 |
| in-butter-chicken-addition | Butter, salted | 3/3 | 108, 108, 108 | 0% | 1 x3 |
| in-palak-tofu-substitution | Spinach, Indian style, cooked | 3/3 | 288, 293, 377 | 30% | 10, 9, 8 |
| us-burger-no-bun | Cheeseburger, double patty, without bun | 3/3 | 616, 648, 717 | 16% | 2, 8, 4 |
| us-burger-no-bun | Potatoes, french fries, fried | 3/3 | 401, 383, 436 | 13% | 2 x3 |
| kr-ramyun-branded | Noodles, instant, spicy, cooked | 3/3 | 2582, 264, 672 | 345% | 3 x2, 2 |
| mx-tacos-prep | Tacos, chicken, grilled | 3/3 | 384, 419, 368 | 13% | 3 x2, 2 |
| mx-tacos-prep | Guacamole | 3/3 | 56, 56, 59 | 5% | 7, 5, 6 |
| gb-full-english-partial | Full English breakfast, cooked | 3/3 | 1034, 1080, 1303 | 25% | 9 x3 |
| it-carbonara-grams | Spaghetti, carbonara, prepared | 3/3 | 675, 532, 493 | 34% | 6, 7, 5 |
| ng-jollof-plantain | Rice, jollof, cooked | 3/3 | 488, 501, 462 | 8% | 7 x2, 10 |
| ng-jollof-plantain | Plantains, ripe, fried | 3/3 | 197, 211, 188 | 12% | 2 x3 |

198 model calls recorded: 178,323 input and 64,725 output tokens.
