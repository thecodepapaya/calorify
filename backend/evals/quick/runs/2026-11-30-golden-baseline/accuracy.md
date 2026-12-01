# Accuracy against USDA Survey: 2026-11-30-golden-baseline

Each cell: median over runs, then its error against the reference. Density is component kcal per 100 g of the pass-1 component weight, so it ignores portion size. `dish` uses the nearest Survey row for every component; `dish-gated` only when the row shares a non-generic word with the dish name, else rescale+cooked.

## Energy density (kcal per 100 g)

| Case | Component | Reference row | Ref | Runs | pipeline | rescale+cooked | dish | dish-gated |
|---|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | Banana, raw | 97 | 3 | 89 (-8%) | 89 (-8%) | 97 (-0%) | 97 (-0%) |
| ctrl-rice-grams | rice | Rice, white, cooked, NS as to fat | 129 | 3 | 130 (+1%) | 130 (+1%) | 130 (+1%) | 130 (+1%) |
| in-thali-unstated | roti | Bread, chappatti or roti | 299 | 3 | 299 (+0%) | 266 (-11%) | 47 (-84%) | 47 (-84%) |
| in-thali-unstated | dal | Dal | 145 | 3 | 123 (-15%) | 107 (-26%) | 111 (-23%) | 111 (-23%) |
| in-thali-unstated | rice | Rice, white, cooked, NS as to fat | 129 | 3 | 130 (+1%) | 130 (+1%) | 130 (+1%) | 130 (+1%) |
| in-thali-unstated | bhindi | Okra, fresh, cooked, fat added | 59 | 3 | 126 (+113%) | 126 (+113%) | 59 (+0%) | 59 (+0%) |
| in-idli-misspelled | idli | Idli | 128 | 3 | 119 (-7%) | 126 (-2%) | 160 (+25%) | 160 (+25%) |
| in-idli-misspelled | sambar | Sambar, vegetable stew | 86 | 3 | 113 (+31%) | 101 (+18%) | 86 (-0%) | 86 (-0%) |
| in-masala-dosa-removal | dosa | Dosa, plain (filling removed) | 210 | 3 | 252 (+20%) | 402 (+92%) | 210 (+0%) | 210 (+0%) |
| in-hinglish-poha-chai | chai | Tea, hot, with milk (input says less sugar) | 51 | 3 | 21 (-59%) | 20 (-62%) | 51 (+0%) | 51 (+0%) |
| in-butter-chicken-addition | naan | Bread, naan | 311 | 3 | 350 (+13%) | 334 (+7%) | 311 (-0%) | 311 (-0%) |
| us-burger-no-bun | fries | Potato, french fries, NFS (restaurant 289, fast food 312) | 225 | 3 | 286 (+27%) | 261 (+16%) | 198 (-12%) | 198 (-12%) |
| kr-ramyun-branded | ramyun | Soup, ramen noodles, water added | 66 | 3 | 126 (+91%) | 45 (-31%) | 137 (+108%) | 137 (+108%) |
| mx-tacos-prep | taco | Taco, corn tortilla, chicken, cheese | 211 | 3 | 156 (-26%) | 162 (-23%) | 269 (+27%) | 181 (-14%) |
| mx-tacos-prep | guacamole | Guacamole, NFS | 155 | 2 | 143 (-8%) | 142 (-8%) | 145 (-6%) | 145 (-6%) |

## Totals where the amount is stated

| Case | Component | Reference basis | Ref kcal | pipeline | rescale+cooked | dish | dish-gated |
|---|---|---|---|---|---|---|---|
| ctrl-banana | banana | 1 banana x 126 g | 122 | 105 (-14%) | 105 (-14%) | 114 (-7%) | 114 (-7%) |
| ctrl-rice-grams | rice | 150 g stated | 194 | 195 (+1%) | 195 (+1%) | 195 (+1%) | 195 (+1%) |
| in-thali-unstated | roti | 3 x 40 g (medium) | 359 | 359 (+0%) | 319 (-11%) | 56 (-84%) | 56 (-84%) |
| in-idli-misspelled | idli | 2 x 38 g | 97 | 119 (+22%) | 126 (+30%) | 128 (+32%) | 128 (+32%) |
| mx-tacos-prep | taco | 3 x 105 g | 665 | 516 (-22%) | 533 (-20%) | 807 (+21%) | 542 (-18%) |

## Summary

Errors are per-reference medians; spread is per case over all components, as in `score`.

| Method | Density: median abs error | Density: median signed | Density within 20% | Totals: median abs error | Case spread: median | mean | worst |
|---|---|---|---|---|---|---|---|
| pipeline | 15% | 1% | 9/15 | 14% | 17% | 45% | 354% |
| rescale+cooked | 16% | -2% | 9/15 | 14% | 14% | 35% | 165% |
| dish | 1% | 0% | 10/15 | 21% | 25% | 39% | 177% |
| dish-gated | 1% | -0% | 11/15 | 18% | 18% | 37% | 177% |

## Survey rows the dish method picked

| Case | Component | Reference row | Rows picked (kcal/100 g), count |
|---|---|---|---|
| ctrl-banana | banana | Banana, raw | Banana, raw (97) x3 |
| ctrl-rice-grams | rice | Rice, white, cooked, NS as to fat | Rice, white, cooked, as ingredient (130, rejected) x3 |
| in-thali-unstated | roti | Bread, chappatti or roti | Whole wheat cereal, cooked (47) x3 |
| in-thali-unstated | dal | Dal | Lentil curry (111) x3 |
| in-thali-unstated | rice | Rice, white, cooked, NS as to fat | Rice, white, cooked, as ingredient (130, rejected) x3 |
| in-thali-unstated | bhindi | Okra, fresh, cooked, fat added | Okra, fresh, cooked, fat added (59) x3 |
| in-idli-misspelled | idli | Idli | Black beans and white rice (160) x2, Oysters, steamed (65, rejected) |
| in-idli-misspelled | sambar | Sambar, vegetable stew | Sambar, vegetable stew (86) x3 |
| in-masala-dosa-removal | dosa | Dosa, plain (filling removed) | Dosa, plain (210) x3 |
| in-hinglish-poha-chai | chai | Tea, hot, with milk (input says less sugar) | Tea, hot, with milk (51) x3 |
| in-butter-chicken-addition | naan | Bread, naan | Bread, naan (311) x3 |
| us-burger-no-bun | fries | Potato, french fries, NFS (restaurant 289, fast food 312) | Potato, french fries, from fresh, fried (198) x3 |
| kr-ramyun-branded | ramyun | Soup, ramen noodles, water added | Noodles, cooked (137) x2, Soup, ramen noodles, water added (66) |
| mx-tacos-prep | taco | Taco, corn tortilla, chicken, cheese | Taquito, chicken (269, rejected) x2, Taco, corn tortilla, chicken, cheese (211) |
| mx-tacos-prep | guacamole | Guacamole, NFS | Guacamole with tomatoes (145) x2 |

