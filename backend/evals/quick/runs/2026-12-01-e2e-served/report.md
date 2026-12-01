# Golden set report: 2026-12-01-e2e-served (cases v1)

## E2E: calories per case

| Case | Tags | OK | Nominal kcal per run | Median | Spread | Components per run |
|---|---|---|---|---|---|---|
| ctrl-banana | control | 3/3 | 105, 105, 107 | 105 | 2% | 1 x3 |
| ctrl-rice-grams | control, global | 3/3 | 195, 195, 195 | 195 | 0% | 1 x3 |
| in-thali-unstated | no-survey-row, unstated-amount, spelling | 3/3 | 972, 1064, 960 | 972 | 11% | 5 x3 |
| in-idli-misspelled | survey-row, spelling | 3/3 | 459, 389, 274 | 389 | 48% | 3 x3 |
| in-masala-dosa-removal | survey-row, modifier-removal | 3/3 | 224, 227, 233 | 227 | 4% | 1 x3 |
| in-hinglish-poha-chai | no-survey-row, unstated-amount, spelling, modifier-removal | 3/3 | 483, 500, 489 | 489 | 3% | 2 x3 |
| in-butter-chicken-addition | modifier-addition, branded-restaurant | 3/3 | 1132, 1326, 1234 | 1234 | 16% | 3 x3 |
| in-palak-tofu-substitution | survey-row, modifier-substitution | 3/3 | 365, 275, 250 | 275 | 42% | 1 x3 |
| us-burger-no-bun | survey-row, modifier-removal, global | 3/3 | 990, 1316, 778 | 990 | 54% | 2 x3 |
| kr-ramyun-branded | branded-restaurant, modifier-addition, global | 3/3 | 2567, 697, 2563 | 2563 | 73% | 2 x2, 1 |
| mx-tacos-prep | modifier-preparation, spelling, global | 3/3 | 428, 593, 450 | 450 | 37% | 1 x2, 2 |
| gb-full-english-partial | unstated-amount, modifier-partial, global | 3/3 | 1010, 1366, 2059 | 1366 | 77% | 1 x3 |
| it-carbonara-grams | no-survey-row, global | 3/3 | 766, 513, 479 | 513 | 56% | 1 x3 |
| ng-jollof-plantain | no-survey-row, unstated-amount, global | 3/3 | 1075, 720, 704 | 720 | 52% | 2 x3 |

Spread = (max - min) / median. Median spread 39%, worst 77%.


## Spread by tag

| Tag | Cases | Median spread | Worst |
|---|---|---|---|
| branded-restaurant | 2 | 44% | 73% |
| control | 2 | 1% | 2% |
| global | 7 | 54% | 77% |
| modifier-addition | 2 | 44% | 73% |
| modifier-partial | 1 | 77% | 77% |
| modifier-preparation | 1 | 37% | 37% |
| modifier-removal | 3 | 4% | 54% |
| modifier-substitution | 1 | 42% | 42% |
| no-survey-row | 4 | 31% | 56% |
| spelling | 4 | 24% | 48% |
| survey-row | 4 | 45% | 54% |
| unstated-amount | 4 | 31% | 77% |

## Pass 1: expected components across repeats

| Case | Component | Found | Kind | Count / grams value | Per-unit grams | USDA per-unit | Nominal grams | Grams spread | Origin | Canonical names |
|---|---|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 3/3 | EXACT x3 | 1 x3 | 118 x2, 120 | 126 | 118 x2, 120 | 2% | USER_STATED x3 | Bananas, raw x3 |
| ctrl-rice-grams | rice | 3/3 | BULK x3 | 150 x3 | None x3 | - | 150 x3 | 0% | USER_STATED x3 | Rice, white, cooked x3 |
| in-thali-unstated | roti | 3/3 | EXACT x3 | 3 x3 | 40 x3 | 27, 40, 52 | 120 x3 | 0% | USER_STATED x3 | Roti, whole wheat, cooked x2, Bread, roti, whole wheat, cooked |
| in-thali-unstated | dal | 3/3 | BULK x3 | 180 x3 | None x3 | - | 180 x3 | 0% | MODEL_INFERRED x3 | Lentil dal, cooked x2, Lentils, dal, cooked |
| in-thali-unstated | rice | 3/3 | BULK x3 | 160 x3 | None x3 | - | 160 x3 | 0% | MODEL_INFERRED x3 | Rice, white, cooked x3 |
| in-thali-unstated | bhindi | 3/3 | BULK x3 | 120 x2, 130 | None x3 | - | 120 x2, 130 | 8% | MODEL_INFERRED x3 | Okra, cooked, with oil x3 |
| in-thali-unstated | raita | 3/3 | BULK x3 | 120 x2, 100 | None x3 | - | 120 x2, 100 | 17% | MODEL_INFERRED x3 | Raita, yogurt-based, Yogurt, plain, with cucumber, Yogurt, raita |
| in-idli-misspelled | idli | 3/3 | EXACT x3 | 2 x3 | 50 x2, 45 | 38 | 100 x2, 90 | 10% | USER_STATED x3 | Idli, rice and black gram, steamed x2, Idli, steamed |
| in-idli-misspelled | sambar | 3/3 | BULK x3 | 140 x2, 175 | None x3 | - | 140 x2, 175 | 25% | MODEL_INFERRED x3 | Sambar, South Indian style, Soup, sambar, Sambar, vegetable and lentil stew |
| in-idli-misspelled | chutney | 3/3 | BULK x3 | 30 x2, 40 | None x3 | - | 30 x2, 40 | 33% | MODEL_INFERRED x3 | Chutney, coconut x3 |
| in-masala-dosa-removal | dosa | 3/3 | EXACT x3 | 1 x3 | 150 x2, 140 | 113, 267, 523 | 150 x2, 140 | 7% | MODEL_INFERRED x3 | Dosa, plain, prepared x3 |
| in-hinglish-poha-chai | poha | 3/3 | BULK x3 | 275 x3 | None x3 | - | 275 x3 | 0% | MODEL_INFERRED x3 | Poha, cooked, Poha, prepared, cooked, Poha, prepared |
| in-hinglish-poha-chai | chai | 3/3 | BULK x3 | 200 x3 | None x3 | 240 | 200 x3 | 0% | MODEL_INFERRED x3 | Tea, prepared, with milk and sugar, Tea, brewed, with milk and sugar, Tea, black, with milk and sugar |
| in-butter-chicken-addition | butter-chicken | 3/3 | BULK x3 | 275 x3 | None x3 | - | 275 x3 | 0% | MODEL_INFERRED x3 | Chicken, butter chicken, cooked x2, Chicken, butter chicken, restaurant prepared |
| in-butter-chicken-addition | naan | 3/3 | EXACT x3 | 2 x3 | 120 x2, 110 | 44, 177 | 240 x2, 220 | 8% | USER_STATED x3 | Bread, naan, buttered, restaurant prepared, Bread, naan, buttered, Naan, butter, restaurant-prepared |
| in-butter-chicken-addition | extra-butter (optional) | 3/3 | BULK x3 | 10 x2, 20 | None x3 | - | 10 x2, 20 | 100% | MODEL_INFERRED x3 | Butter, salted x2, Butter, added |
| in-palak-tofu-substitution | palak | 3/3 | BULK x3 | 275 x2, 1 | None x3 | 200 | 275 x2, 1 | 100% | MODEL_INFERRED x2, USER_STATED | Spinach, with tofu, cooked x2, Spinach, Indian style, cooked |
| us-burger-no-bun | burger | 3/3 | EXACT x3 | 1 x3 | 260, 280, 220 | - | 260, 280, 220 | 23% | MODEL_INFERRED x3 | Cheeseburger, double patty, without bun x2, Hamburger, double patty, cheese, no bun |
| us-burger-no-bun | fries | 3/3 | BULK x3 | 150, 140, 130 | None x3 | - | 150, 140, 130 | 14% | MODEL_INFERRED x3 | Potatoes, french fried, French fries, restaurant prepared, Potatoes, french fries, deep fried |
| kr-ramyun-branded | ramyun | 3/3 | BULK x2, EXACT | 550 x2, 1 | None x2, 550 | - | 550 x3 | 0% | MODEL_INFERRED x2, USER_STATED | Noodles, instant, spicy, prepared x2, Instant noodles, ramen, prepared |
| kr-ramyun-branded | egg (optional) | 2/3 | EXACT x2 | 1 x2 | 50 x2 | 50 | 50 x2 | 0% | USER_STATED x2 | Egg, whole, raw, fresh, Egg, whole, raw, added to hot noodles, cooked |
| mx-tacos-prep | taco | 3/3 | EXACT x3 | 3 x3 | 120 x2, 140 | 105 | 360 x2, 420 | 17% | USER_STATED x3 | Tacos, chicken, grilled, with guacamole x3 |
| mx-tacos-prep | guacamole | 1/3 | BULK | 40 | None | - | 40 | - | MODEL_INFERRED | Guacamole, prepared |
| gb-full-english-partial | sausage (optional) | 0/3 |  |  |  | 35 |  | - |  |  |
| gb-full-english-partial | bacon (optional) | 0/3 |  |  |  | 8 |  | - |  |  |
| gb-full-english-partial | egg (optional) | 0/3 |  |  |  | 55 |  | - |  |  |
| gb-full-english-partial | beans (optional) | 0/3 |  |  |  | - |  | - |  |  |
| gb-full-english-partial | toast (optional) | 0/3 |  |  |  | 25 |  | - |  |  |
| it-carbonara-grams | carbonara | 3/3 | BULK x3 | 200 x3 | None x3 | - | 200 x3 | 0% | USER_STATED x3 | Spaghetti, with carbonara sauce x2, Spaghetti carbonara, prepared |
| ng-jollof-plantain | jollof | 3/3 | BULK x3 | 275, 300, 260 | None x3 | - | 275, 300, 260 | 15% | MODEL_INFERRED x3 | Rice, jollof, cooked x2, Rice, white, cooked, with tomato sauce and seasonings, jollof |
| ng-jollof-plantain | plantain | 3/3 | BULK x2, EXACT | 120 x2, 6 | None x2, 25 | - | 120 x2, 150 | 25% | MODEL_INFERRED x3 | Plantains, ripe, fried x2, Plantains, cooked, fried |

120 model calls recorded: 121,394 input and 37,042 output tokens.
