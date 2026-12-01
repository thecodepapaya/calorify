# Accuracy against USDA Survey: 2026-12-01-e2e-snapshot

Each cell: median over runs, then its error against the reference. Density is component kcal per 100 g of the pass-1 component weight, so it ignores portion size. `dish` uses the nearest Survey row for every component; `dish-gated` only when the row shares a non-generic word with the dish name, else rescale+cooked.

## Energy density (kcal per 100 g)

| Case | Component | Reference row | Ref | Runs | pipeline | rescale+cooked | dish | dish-gated |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | Banana, raw | 97 | 3 | 89 (-8%) | 89 (-8%) | 97 (-0%) | 97 (-0%) |
| ctrl-rice-grams | rice | Rice, white, cooked, NS as to fat | 129 | 3 | 130 (+1%) | 130 (+1%) | 130 (+1%) | 130 (+1%) |
| in-thali-unstated | roti | Bread, chappatti or roti | 299 | 3 | 299 (+0%) | 289 (-3%) | 47 (-84%) | 47 (-84%) |
| in-thali-unstated | dal | Dal | 145 | 3 | 98 (-32%) | 98 (-32%) | 111 (-23%) | 111 (-23%) |
| in-thali-unstated | rice | Rice, white, cooked, NS as to fat | 129 | 3 | 130 (+1%) | 130 (+1%) | 130 (+1%) | 130 (+1%) |
| in-thali-unstated | bhindi | Okra, fresh, cooked, fat added | 59 | 3 | 122 (+106%) | 122 (+106%) | 59 (+0%) | 59 (+0%) |
| in-idli-misspelled | idli | Idli | 128 | 3 | 111 (-13%) | 126 (-2%) | 150 (+17%) | 150 (+17%) |
| in-idli-misspelled | sambar | Sambar, vegetable stew | 86 | 3 | 95 (+10%) | 88 (+2%) | 86 (-0%) | 86 (-0%) |
| in-masala-dosa-removal | dosa | Dosa, plain (filling removed) | 210 | 3 | 233 (+11%) | 320 (+52%) | 210 (+0%) | 210 (+0%) |
| in-hinglish-poha-chai | chai | Tea, hot, with milk (input says less sugar) | 51 | 3 | 22 (-56%) | 24 (-52%) | 51 (+0%) | 51 (+0%) |
| in-butter-chicken-addition | naan | Bread, naan | 311 | 3 | 304 (-2%) | 330 (+6%) | 311 (-0%) | 311 (-0%) |
| us-burger-no-bun | fries | Potato, french fries, NFS (restaurant 289, fast food 312) | 225 | 3 | 378 (+68%) | 343 (+53%) | 289 (+29%) | 289 (+29%) |
| kr-ramyun-branded | ramyun | Soup, ramen noodles, water added | 66 | 3 | 122 (+85%) | 122 (+85%) | 137 (+108%) | 137 (+108%) |
| mx-tacos-prep | taco | Taco, corn tortilla, chicken, cheese | 211 | 3 | 123 (-42%) | 171 (-19%) | 211 (+0%) | 211 (+0%) |
| mx-tacos-prep | guacamole | Guacamole, NFS | 155 | 0 | - | - | - | - |

## Totals where the amount is stated

| Case | Component | Reference basis | Ref kcal | pipeline | rescale+cooked | dish | dish-gated |
|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 1 banana x 126 g | 122 | 105 (-14%) | 105 (-14%) | 114 (-7%) | 114 (-7%) |
| ctrl-rice-grams | rice | 150 g stated | 194 | 195 (+1%) | 195 (+1%) | 195 (+1%) | 195 (+1%) |
| in-thali-unstated | roti | 3 x 40 g (medium) | 359 | 359 (+0%) | 347 (-3%) | 56 (-84%) | 56 (-84%) |
| in-idli-misspelled | idli | 2 x 38 g | 97 | 100 (+3%) | 126 (+30%) | 144 (+48%) | 144 (+48%) |
| mx-tacos-prep | taco | 3 x 105 g | 665 | 480 (-28%) | 639 (-4%) | 823 (+24%) | 823 (+24%) |

## Summary

Errors are per-reference medians; spread is per case over all components, as in `score`.

| Method | Density: median abs error | Density: median signed | Density within 20% | Totals: median abs error | Case spread: median | mean | worst |
|---|---|---|---|---|---|---|---|
| pipeline | 12% | 0% | 8/14 | 3% | 17% | 44% | 351% |
| rescale+cooked | 14% | 1% | 8/14 | 4% | 17% | 25% | 78% |
| dish | 1% | 0% | 10/14 | 24% | 11% | 27% | 127% |
| dish-gated | 1% | 0% | 10/14 | 24% | 9% | 29% | 173% |

## Survey rows the dish method picked

| Case | Component | Reference row | Rows picked (kcal/100 g), count |
|---|---|---|---|
| ctrl-banana | banana | Banana, raw | Banana, raw (97) x3 |
| ctrl-rice-grams | rice | Rice, white, cooked, NS as to fat | Rice, white, cooked, as ingredient (130, rejected) x3 |
| in-thali-unstated | roti | Bread, chappatti or roti | Whole wheat cereal, cooked (47) x3 |
| in-thali-unstated | dal | Dal | Lentil curry (111) x2, Lentils, from canned (166) |
| in-thali-unstated | rice | Rice, white, cooked, NS as to fat | Rice, white, cooked, as ingredient (130, rejected) x3 |
| in-thali-unstated | bhindi | Okra, fresh, cooked, fat added | Okra, fresh, cooked, fat added (59) x3 |
| in-idli-misspelled | idli | Idli | Black beans and white rice (160), Oysters, steamed (65, rejected), Rice, white, with lentils, fat added (150) |
| in-idli-misspelled | sambar | Sambar, vegetable stew | Sambar, vegetable stew (86) x3 |
| in-masala-dosa-removal | dosa | Dosa, plain (filling removed) | Dosa, plain (210) x3 |
| in-hinglish-poha-chai | chai | Tea, hot, with milk (input says less sugar) | Tea, hot, with milk (51) x3 |
| in-butter-chicken-addition | naan | Bread, naan | Bread, naan (311) x3 |
| us-burger-no-bun | fries | Potato, french fries, NFS (restaurant 289, fast food 312) | Potato, french fries, restaurant (289) x2, Potato, french fries, from fresh, fried (198) |
| kr-ramyun-branded | ramyun | Soup, ramen noodles, water added | Noodles, cooked (137) x3 |
| mx-tacos-prep | taco | Taco, corn tortilla, chicken, cheese | Taco, corn tortilla, chicken, cheese (211) x3 |
| mx-tacos-prep | guacamole | Guacamole, NFS |  |

