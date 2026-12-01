# Golden set report: 2026-12-01-e2e-snapshot (cases v1)

## E2E: calories per case

| Case | Tags | OK | Nominal kcal per run | Median | Spread | Components per run |
|---|---|---|---|---|---|---|
| ctrl-banana | control | 3/3 | 105, 107, 105 | 105 | 2% | 1 x3 |
| ctrl-rice-grams | control, global | 3/3 | 195, 195, 195 | 195 | 0% | 1 x3 |
| in-thali-unstated | no-survey-row, unstated-amount, spelling | 3/3 | 980, 1061, 975 | 980 | 9% | 5 x3 |
| in-idli-misspelled | survey-row, spelling | 3/3 | 324, 387, 318 | 324 | 21% | 3 x3 |
| in-masala-dosa-removal | survey-row, modifier-removal | 3/3 | 352, 209, 349 | 349 | 41% | 1 x3 |
| in-hinglish-poha-chai | no-survey-row, unstated-amount, spelling, modifier-removal | 3/3 | 496, 522, 531 | 522 | 7% | 2 x3 |
| in-butter-chicken-addition | modifier-addition, branded-restaurant | 3/3 | 1299, 1386, 1236 | 1299 | 12% | 3 x3 |
| in-palak-tofu-substitution | survey-row, modifier-substitution | 3/3 | 273, 381, 302 | 302 | 36% | 1 x3 |
| us-burger-no-bun | survey-row, modifier-removal, global | 3/3 | 907, 1325, 1205 | 1205 | 35% | 2 x3 |
| kr-ramyun-branded | branded-restaurant, modifier-addition, global | 3/3 | 352, 2707, 671 | 671 | 351% | 1 x2, 2 |
| mx-tacos-prep | modifier-preparation, spelling, global | 3/3 | 480, 551, 428 | 480 | 26% | 1 x3 |
| gb-full-english-partial | unstated-amount, modifier-partial, global | 3/3 | 1692, 679, 1458 | 1458 | 69% | 1 x2, 7 |
| it-carbonara-grams | no-survey-row, global | 3/3 | 491, 494, 492 | 492 | 1% | 1 x3 |
| ng-jollof-plantain | no-survey-row, unstated-amount, global | 3/3 | 734, 692, 646 | 692 | 13% | 2 x3 |

Spread = (max - min) / median. Median spread 17%, worst 351%.


## Spread by tag

| Tag | Cases | Median spread | Worst |
|---|---|---|---|
| branded-restaurant | 2 | 181% | 351% |
| control | 2 | 1% | 2% |
| global | 7 | 26% | 351% |
| modifier-addition | 2 | 181% | 351% |
| modifier-partial | 1 | 69% | 69% |
| modifier-preparation | 1 | 26% | 26% |
| modifier-removal | 3 | 35% | 41% |
| modifier-substitution | 1 | 36% | 36% |
| no-survey-row | 4 | 8% | 13% |
| spelling | 4 | 15% | 26% |
| survey-row | 4 | 35% | 41% |
| unstated-amount | 4 | 11% | 69% |

## Pass 1: expected components across repeats

| Case | Component | Found | Kind | Count / grams value | Per-unit grams | USDA per-unit | Nominal grams | Grams spread | Origin | Canonical names |
|---|---|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 3/3 | EXACT x3 | 1 x3 | 118 x2, 120 | 126 | 118 x2, 120 | 2% | USER_STATED x3 | Bananas, raw x3 |
| ctrl-rice-grams | rice | 3/3 | BULK x3 | 150 x3 | None x3 | - | 150 x3 | 0% | USER_STATED x3 | Rice, white, cooked x3 |
| in-thali-unstated | roti | 3/3 | EXACT x3 | 3 x3 | 40 x3 | 27, 40, 52 | 120 x3 | 0% | USER_STATED x3 | Roti, whole wheat, cooked x3 |
| in-thali-unstated | dal | 3/3 | BULK x3 | 180 x3 | None x3 | - | 180 x3 | 0% | MODEL_INFERRED x3 | Lentil dal, cooked x2, Lentils, cooked, seasoned |
| in-thali-unstated | rice | 3/3 | BULK x3 | 160 x3 | None x3 | - | 160 x3 | 0% | MODEL_INFERRED x3 | Rice, white, cooked x3 |
| in-thali-unstated | bhindi | 3/3 | BULK x3 | 130 x2, 120 | None x3 | - | 130 x2, 120 | 8% | MODEL_INFERRED x3 | Okra, cooked, spiced, Okra, cooked, with oil, Okra sabzi, cooked |
| in-thali-unstated | raita | 3/3 | BULK x3 | 120 x2, 100 | None x3 | - | 120 x2, 100 | 17% | MODEL_INFERRED x3 | Raita, yogurt-based x2, Yogurt, plain, raita |
| in-idli-misspelled | idli | 3/3 | EXACT x3 | 2 x3 | 50 x2, 45 | 38 | 100 x2, 90 | 10% | USER_STATED x3 | Idli, rice and black gram, steamed, Idli, steamed, Idli, rice and lentil, steamed |
| in-idli-misspelled | sambar | 3/3 | BULK x3 | 140 x2, 150 | None x3 | - | 140 x2, 150 | 7% | MODEL_INFERRED x3 | Sambar, South Indian style x3 |
| in-idli-misspelled | chutney | 3/3 | BULK x3 | 35, 40, 30 | None x3 | - | 35, 40, 30 | 29% | MODEL_INFERRED x3 | Chutney, coconut x3 |
| in-masala-dosa-removal | dosa | 3/3 | EXACT x3 | 1 x3 | 150 x3 | 113, 267, 523 | 150 x3 | 0% | MODEL_INFERRED x3 | Dosa, plain, prepared x3 |
| in-hinglish-poha-chai | poha | 3/3 | BULK x3 | 275 x3 | None x3 | - | 275 x3 | 0% | MODEL_INFERRED x3 | Poha, prepared, cooked x2, Poha, prepared |
| in-hinglish-poha-chai | chai | 3/3 | BULK x3 | 200 x3 | None x3 | 240 | 200 x3 | 0% | MODEL_INFERRED x3 | Tea, black, with milk and sugar x2, Tea, brewed, with milk and sugar |
| in-butter-chicken-addition | butter-chicken | 3/3 | BULK x3 | 260, 275, 300 | None x3 | - | 260, 275, 300 | 15% | MODEL_INFERRED x3 | Chicken, butter chicken, cooked x2, Chicken, butter chicken, restaurant-prepared |
| in-butter-chicken-addition | naan | 3/3 | EXACT x3 | 2 x3 | 110 x2, 120 | 44, 177 | 220 x2, 240 | 9% | USER_STATED x3 | Naan, butter, restaurant-prepared, Bread, naan, butter, baked, Naan, butter, baked |
| in-butter-chicken-addition | extra-butter (optional) | 3/3 | BULK x3 | 10 x3 | None x3 | - | 10 x3 | 0% | MODEL_INFERRED x3 | Butter, salted x2, Butter, added |
| in-palak-tofu-substitution | palak | 3/3 | BULK x3 | 275 x3 | None x3 | 200 | 275 x3 | 0% | MODEL_INFERRED x3 | Spinach, Indian style, cooked x2, Spinach, with tofu, cooked |
| us-burger-no-bun | burger | 3/3 | EXACT x3 | 1 x3 | 250 x2, 300 | - | 250 x2, 300 | 20% | MODEL_INFERRED x3 | Cheeseburger, double patty, without bun, Hamburger, double patty, with cheese, without bun, Cheeseburger, double patty, no bun |
| us-burger-no-bun | fries | 3/3 | BULK x3 | 140 x2, 150 | None x3 | - | 140 x2, 150 | 7% | MODEL_INFERRED x3 | Potatoes, french fries, deep-fried, Potatoes, french fried, restaurant style, French fries, restaurant-style |
| kr-ramyun-branded | ramyun | 3/3 | EXACT x2, BULK | 1 x2, 550 | 550 x2, None | - | 550 x3 | 0% | USER_STATED x2, MODEL_INFERRED | Noodles, ramen, instant, prepared, Noodles, instant, ramen, prepared, Noodles, instant, spicy, prepared |
| kr-ramyun-branded | egg (optional) | 1/3 | EXACT | 1 | 50 | 50 | 50 | - | MODEL_INFERRED | Egg, whole, raw, fresh |
| mx-tacos-prep | taco | 3/3 | EXACT x3 | 3 x3 | 130, 140, 120 | 105 | 390, 420, 360 | 15% | USER_STATED x3 | Tacos, chicken, grilled, with guacamole x3 |
| mx-tacos-prep | guacamole | 0/3 |  |  |  | - |  | - |  |  |
| gb-full-english-partial | sausage (optional) | 1/3 | EXACT | 1 | 40 | 35 | 40 | - | MODEL_INFERRED | Sausage, pork, cooked |
| gb-full-english-partial | bacon (optional) | 1/3 | EXACT | 1 | 25 | 8 | 25 | - | MODEL_INFERRED | Bacon, back, cooked |
| gb-full-english-partial | egg (optional) | 1/3 | EXACT | 1 | 50 | 55 | 50 | - | MODEL_INFERRED | Egg, whole, fried |
| gb-full-english-partial | beans (optional) | 1/3 | BULK | 75 | None | - | 75 | - | MODEL_INFERRED | Beans, baked, canned |
| gb-full-english-partial | toast (optional) | 1/3 | EXACT | 1 | 30 | 25 | 30 | - | MODEL_INFERRED | Bread, white, toasted |
| it-carbonara-grams | carbonara | 3/3 | BULK x3 | 200 x3 | None x3 | - | 200 x3 | 0% | USER_STATED x3 | Spaghetti, carbonara, Spaghetti carbonara, prepared, Spaghetti with carbonara sauce, cooked |
| ng-jollof-plantain | jollof | 3/3 | BULK x3 | 260, 250, 275 | None x3 | - | 260, 250, 275 | 10% | MODEL_INFERRED x3 | Jollof rice, cooked, Rice, white, cooked, with tomato sauce and seasonings, Rice, jollof, cooked |
| ng-jollof-plantain | plantain | 3/3 | BULK x2, EXACT | 120 x2, 4 | None x2, 25 | - | 120 x2, 100 | 17% | MODEL_INFERRED x3 | Plantains, ripe, fried x3 |

124 model calls recorded: 112,977 input and 36,753 output tokens.
