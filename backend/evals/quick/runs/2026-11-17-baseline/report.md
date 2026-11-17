## E2E: calories per case

| Case | Input | OK | Nominal kcal per run | Median | Spread | Mean reported range | Reference | In band |
|---|---|---|---|---|---|---|---|---|
| bread-2-omelettes | bread with 2 omlettes | 5/5 | 289, 572, 385, 467, 415 | 415 | 68% | 53% | - | - |
| 4-roti-dal | 4 roti with dal | 5/5 | 652, 698, 708, 693, 785 | 698 | 19% | 54% | - | - |
| 2-boiled-eggs | 2 boiled eggs | 5/5 | 155, 155, 155, 155, 155 | 155 | 0% | 25% | 136-174 | 5/5 |
| 1-guava | 1 guava | 5/5 | 102, 102, 102, 102, 102 | 102 | 0% | 67% | - | - |
| 2-aloo-paratha-curd | 2 aloo paratha with curd | 5/5 | 602, 587, 605, 630, 573 | 602 | 9% | 57% | - | - |
| thali-5 | 6 roti, daal, rice, aloo sabzi and raita | 5/5 | 1481, 1463, 1444, 1329, 1319 | 1444 | 11% | 62% | - | - |
| dal-rice | dal rice | 5/5 | 497, 471, 454, 509, 488 | 488 | 11% | 56% | - | - |
| roti-sabzi | roti and sabzi | 5/5 | 422, 484, 467, 411, 420 | 422 | 17% | 67% | - | - |
| banana-milkshake | banana milkshake | 5/5 | 231, 248, 257, 253, 193 | 248 | 26% | 69% | - | - |
| 3-idli-sambar-chutney | 3 idli with sambar and coconut chutney | 5/5 | 437, 592, 393, 426, 375 | 426 | 51% | 72% | - | - |
| chicken-biryani-plate | 1 plate chicken biryani | 5/5 | 819, 836, 773, 855, 662 | 819 | 24% | 60% | - | - |
| 150g-rice | 150 g cooked white rice | 5/5 | 195, 195, 195, 195, 195 | 195 | 0% | 0% | 185-205 | 5/5 |
| 1-banana | 1 banana | 5/5 | 105, 105, 105, 107, 105 | 105 | 2% | 31% | 90-121 | 5/5 |

Spread = (max - min) / median. Median spread 11%, worst 68%.


## Pass 1: components across repeats

| Case | Component | Found | Kind | Count / grams value | Per-unit grams | Nominal grams | Grams spread | Origin | Canonical names |
|---|---|---|---|---|---|---|---|---|---|
| bread-2-omelettes | omelette | 5/5 | EXACT x5 | 2 x5 | 100 x4, 60 | 200 x4, 120 | 40% | USER_STATED x5 | Egg omelet x2, Egg, omelet, cooked x2, Egg, omelet |
| bread-2-omelettes | bread | 5/5 | EXACT x5 | 2 x3, 1 x2 | 30 x5 | 60 x3, 30 x2 | 50% | MODEL_INFERRED x5 | Bread, white, toasted x2, Bread, white, commercially prepared, toasted x2, Bread, wheat, toasted |
| 4-roti-dal | roti | 5/5 | EXACT x5 | 4 x5 | 40 x5 | 160 x5 | 0% | USER_STATED x5 | Bread, Indian flatbread, roti, cooked x2, Bread, chapati or roti, whole wheat, cooked, Roti, whole wheat, cooked, Bread, whole wheat, roti, cooked |
| 4-roti-dal | dal | 5/5 | BULK x5 | 180 x2, 200 x2, 225 | None x5 | 180 x2, 200 x2, 225 | 22% | MODEL_INFERRED x5 | Lentils, dal, cooked x2, Lentil dal, cooked x2, Lentil soup, cooked |
| 2-boiled-eggs | egg | 5/5 | EXACT x5 | 2 x5 | 50 x5 | 100 x5 | 0% | USER_STATED x5 | Egg, whole, cooked, hard-boiled x5 |
| 1-guava | guava | 5/5 | EXACT x5 | 1 x5 | 150 x5 | 150 x5 | 0% | USER_STATED x5 | Guava, raw x3, Guavas, raw, Guavas, common, raw |
| 2-aloo-paratha-curd | paratha | 5/5 | EXACT x5 | 2 x5 | 160 x3, 180 x2 | 320 x3, 360 x2 | 12% | USER_STATED x5 | Paratha, potato stuffed, pan-fried x3, Paratha, potato-stuffed, pan-fried, Bread, paratha, potato stuffed, cooked |
| 2-aloo-paratha-curd | curd | 5/5 | BULK x5 | 100 x5 | None x5 | 100 x5 | 0% | MODEL_INFERRED x5 | Yogurt, plain, whole milk x5 |
| thali-5 | roti | 5/5 | EXACT x5 | 6 x5 | 40 x5 | 240 x5 | 0% | USER_STATED x5 | Bread, roti, whole wheat, cooked x2, Bread, Indian flatbread, roti, cooked, Bread, wheat, roti, cooked, Roti, whole wheat, cooked |
| thali-5 | dal | 5/5 | BULK x5 | 180 x5 | None x5 | 180 x5 | 0% | MODEL_INFERRED x5 | Lentils, cooked, seasoned, Lentil dish, Indian style, cooked, Lentil stew, cooked, Lentils, dal, cooked, Lentil curry, cooked |
| thali-5 | rice | 5/5 | BULK x5 | 180 x2, 160 x2, 170 | None x5 | 180 x2, 160 x2, 170 | 12% | MODEL_INFERRED x5 | Rice, white, cooked x5 |
| thali-5 | sabzi | 5/5 | BULK x5 | 150 x4, 140 | None x5 | 150 x4, 140 | 7% | MODEL_INFERRED x5 | Potatoes, Indian potato curry, cooked, Potatoes, Indian style, cooked, spiced, Potatoes, Indian-style spiced, cooked, Potatoes, aloo sabzi, cooked, Potatoes, curry, cooked |
| thali-5 | raita | 5/5 | BULK x5 | 120 x4, 100 | None x5 | 120 x4, 100 | 17% | MODEL_INFERRED x5 | Yogurt, raita x2, Yogurt, plain, with cucumber, Indian raita, Raita, yogurt-based, Yogurt, plain, whole milk |
| dal-rice | dal | 5/5 | BULK x5 | 200 x3, 180, 225 | None x5 | 200 x3, 180, 225 | 22% | MODEL_INFERRED x5 | Lentils, cooked x5 |
| dal-rice | rice | 5/5 | BULK x5 | 200 x3, 225 x2 | None x5 | 200 x3, 225 x2 | 12% | MODEL_INFERRED x5 | Rice, white, cooked x5 |
| roti-sabzi | roti | 5/5 | EXACT x5 | 2 x5 | 40 x5 | 80 x5 | 0% | MODEL_INFERRED x5 | Roti, whole wheat, cooked x2, Bread, roti, whole wheat, cooked, Bread, Indian flatbread, roti, cooked, Bread, Indian flatbread, roti |
| roti-sabzi | sabzi | 5/5 | BULK x5 | 175 x5 | None x5 | 175 x5 | 0% | MODEL_INFERRED x5 | Vegetable curry, Indian style, cooked x4, Vegetables, mixed, cooked |
| banana-milkshake | milkshake | 5/5 | BULK x5 | 300 x2, 275 x2, 250 | None x5 | 300 x2, 275 x2, 250 | 18% | MODEL_INFERRED x5 | Milkshake, banana x4, Milkshake, banana, prepared |
| 3-idli-sambar-chutney | idli | 5/5 | EXACT x5 | 3 x5 | 40 x3, 50 x2 | 120 x3, 150 x2 | 25% | USER_STATED x5 | Idli, rice and black gram, steamed x3, Idli, steamed, Idli, plain, steamed |
| 3-idli-sambar-chutney | sambar | 5/5 | BULK x5 | 180 x3, 175 x2 | None x5 | 180 x3, 175 x2 | 3% | MODEL_INFERRED x5 | Sambar, South Indian style x3, Sambar, South Indian lentil and vegetable stew, Sambar |
| 3-idli-sambar-chutney | chutney | 5/5 | BULK x5 | 35 x3, 40 x2 | None x5 | 35 x3, 40 x2 | 14% | MODEL_INFERRED x5 | Chutney, coconut x3, Chutney, coconut, prepared, Chutney, coconut, South Indian style |
| chicken-biryani-plate | biryani | 5/5 | BULK x5 | 400 x4, 450 | None x5 | 400 x4, 450 | 12% | MODEL_INFERRED x5 | Biryani, chicken, cooked x2, Chicken biryani, cooked, Chicken biryani, prepared, Chicken biryani |
| 150g-rice | rice | 5/5 | BULK x5 | 150 x5 | None x5 | 150 x5 | 0% | USER_STATED x5 | Rice, white, cooked x5 |
| 1-banana | banana | 5/5 | EXACT x5 | 1 x5 | 118 x4, 120 | 118 x4, 120 | 2% | USER_STATED x5 | Bananas, raw x5 |

## Pass 2 on frozen components

Each row is one frozen pass-1 component, run repeatedly. Spread here is caused by pass 2 and USDA matching only.

| Component (frozen grams) | OK | Kcal per run | Kcal spread | Ingredient grams / component grams | Ingredient keys (presence; grams; distinct names; distinct rows) |
|---|---|---|---|---|---|
| bread-2-omelettes#0 Bread, wheat, toasted (30 g) | 5/5 | 94, 94, 94, 94, 84 | 11% | 1.00, 1.00, 1.00, 1.00, 1.00 | bread 5/5; 30-30 g; 2n; 2r |
| bread-2-omelettes#1 Egg omelet (200 g) | 5/5 | 205, 302, 396, 302, 302 | 63% | 0.54, 0.80, 1.05, 0.80, 0.80 | egg 5/5; 100-200 g; 2n; 2r<br>oil 5/5; 7-10 g; 4n; 4r |
| 4-roti-dal#0 Bread, chapati or roti, whole wheat, cooked (160 g) | 5/5 | 498, 465, 465, 531, 465 | 14% | 1.31, 1.25, 1.22, 1.28, 1.22 | wheat flour 4/5; 140-150 g; 1n; 1r<br>wheat 1/5; 160-160 g; 1n; 1r<br>water 5/5; 45-60 g; 2n; 2r |
| 4-roti-dal#1 Lentils, dal, cooked (180 g) | 5/5 | 188, 171, 165, 177, 177 | 13% | 1.22, 1.29, 1.00, 1.14, 1.00 | lentils 5/5; 145-165 g; 2n; 1r<br>onions 1/5; 10-10 g; 1n; 1r<br>tomatoes 1/5; 12-12 g; 1n; 1r<br>water 5/5; 25-65 g; 2n; 2r<br>spices 2/5; 0-0 g; 2n; 2r<br>salt 1/5; 0-0 g; 1n; 1r |
| 2-boiled-eggs#0 Egg, whole, cooked, hard-boiled (100 g) | 5/5 | 155, 155, 155, 155, 155 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | egg 5/5; 100-100 g; 1n; 1r |
| 1-guava#0 Guava, raw (150 g) | 5/5 | 102, 102, 102, 102, 102 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | guavas 3/5; 150-150 g; 2n; 1r<br>guava 2/5; 150-150 g; 1n; 1r |
| 2-aloo-paratha-curd#0 Paratha, potato stuffed, pan-fried (320 g) | 5/5 | 479, 458, 484, 480, 477 | 5% | 0.69, 0.62, 0.65, 0.66, 0.65 | wheat flour 5/5; 75-85 g; 1n; 1r<br>oil 5/5; 10-14 g; 4n; 3r<br>potatoes 5/5; 100-125 g; 3n; 2r<br>coriander leaves 2/5; 5-8 g; 1n; 1r<br>salt 5/5; 0-0 g; 1n; 1r<br>spices 7/5; 0-0 g; 3n; 3r<br>chili powder 1/5; 0-0 g; 1n; 1r<br>chili peppers 1/5; 0-0 g; 1n; 1r |
| 2-aloo-paratha-curd#1 Yogurt, plain, whole milk (100 g) | 5/5 | 78, 78, 78, 78, 78 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | yogurt 5/5; 100-100 g; 1n; 1r |
| thali-5#0 Bread, Indian flatbread, roti, cooked (240 g) | 5/5 | 747, 747, 797, 747, 797 | 7% | 1.22, 1.40, 1.38, 1.19, 1.19 | wheat flour 5/5; 225-240 g; 1n; 1r<br>water 5/5; 45-112 g; 2n; 2r<br>salt 1/5; 0-0 g; 1n; 1r |
| thali-5#1 Lentils, cooked, seasoned (180 g) | 5/5 | 222, 216, 209, 219, 217 | 6% | 1.24, 1.31, 1.19, 1.27, 1.06 | lentils 5/5; 145-155 g; 1n; 1r<br>oil 5/5; 4-5 g; 1n; 1r<br>onions 5/5; 12-18 g; 1n; 1r<br>tomatoes 5/5; 12-18 g; 2n; 1r<br>garlic 2/5; 0-2 g; 1n; 1r<br>water 4/5; 35-55 g; 2n; 2r<br>spices 5/5; 0-0 g; 2n; 2r<br>salt 2/5; 0-0 g; 1n; 1r |
| thali-5#2 Rice, white, cooked (180 g) | 5/5 | 234, 234, 234, 234, 234 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | rice 5/5; 180-180 g; 1n; 1r |
| thali-5#3 Potatoes, Indian potato curry, cooked (140 g) | 5/5 | 181, 195, 186, 178, 231 | 28% | 1.20, 1.24, 1.25, 1.11, 1.13 | potatoes 5/5; 120-140 g; 4n; 4r<br>oil 4/5; 8-9 g; 3n; 3r<br>vegetable oil 1/5; 8-8 g; 1n; 1r<br>onions 5/5; 12-20 g; 1n; 1r<br>tomatoes 5/5; 10-12 g; 2n; 1r<br>spices 9/5; 0-0 g; 5n; 4r<br>salt 3/5; 0-0 g; 1n; 1r |
| thali-5#4 Yogurt, plain, with cucumber, Indian raita (120 g) | 5/5 | 82, 81, 78, 82, 81 | 5% | 1.06, 1.00, 1.00, 1.00, 1.00 | yogurt 5/5; 95-103 g; 1n; 1r<br>cucumber 5/5; 18-25 g; 2n; 2r<br>salt 4/5; 0-0 g; 1n; 1r<br>spices 4/5; 0-0 g; 1n; 1r |
| dal-rice#0 Rice, white, cooked (225 g) | 5/5 | 292, 292, 292, 292, 292 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | rice 5/5; 225-225 g; 1n; 1r |
| dal-rice#1 Lentils, cooked (180 g) | 5/5 | 182, 182, 177, 205, 221 | 24% | 1.22, 1.19, 1.19, 1.00, 1.31 | lentils 5/5; 150-180 g; 1n; 1r<br>oil 1/5; 5-5 g; 1n; 1r<br>onions 1/5; 10-10 g; 1n; 1r<br>tomatoes 1/5; 10-10 g; 1n; 1r<br>water 5/5; 0-60 g; 1n; 1r<br>spices 2/5; 0-0 g; 1n; 1r<br>salt 1/5; 0-0 g; 1n; 1r |
| roti-sabzi#0 Bread, roti, whole wheat, cooked (80 g) | 5/5 | 266, 266, 266, 223, 266 | 16% | 1.38, 1.27, 1.23, 1.00, 1.35 | wheat flour 4/5; 80-80 g; 1n; 1r<br>bread 1/5; 80-80 g; 1n; 1r<br>water 4/5; 18-30 g; 3n; 3r |
| roti-sabzi#1 Vegetable curry, Indian style, cooked (175 g) | 5/5 | 242, 173, 256, 254, 250 | 33% | 1.11, 0.96, 1.13, 1.14, 1.25 | vegetables 4/5; 140-165 g; 1n; 1r<br>oil 5/5; 8-10 g; 3n; 3r<br>onions 5/5; 18-25 g; 2n; 2r<br>potatoes 1/5; 55-55 g; 1n; 1r<br>tomatoes 5/5; 18-25 g; 2n; 2r<br>peas 1/5; 20-20 g; 1n; 1r<br>cauliflower 1/5; 35-35 g; 1n; 1r<br>garlic 1/5; 3-3 g; 1n; 1r<br>ginger 1/5; 2-2 g; 1n; 1r<br>spices 5/5; 0-0 g; 2n; 2r<br>salt 1/5; 0-0 g; 1n; 1r |
| banana-milkshake#0 Milkshake, banana (300 g) | 5/5 | 214, 280, 293, 275, 269 | 29% | 1.00, 1.17, 1.22, 1.15, 1.12 | milk 5/5; 190-220 g; 2n; 2r<br>bananas 5/5; 110-135 g; 1n; 1r<br>sugar 4/5; 10-10 g; 1n; 1r |
| 3-idli-sambar-chutney#0 Idli, rice and black gram, steamed (120 g) | 5/5 | 192, 192, 192, 346, 164 | 95% | 1.00, 1.00, 1.00, 1.08, 1.05 | rice and black gram 2/5; 120-120 g; 1n; 1r<br>rice 2/5; 90-90 g; 1n; 1r<br>seeds 1/5; 40-40 g; 1n; 1r<br>idli 1/5; 120-120 g; 1n; 1r<br>beans 1/5; 36-36 g; 1n; 1r |
| 3-idli-sambar-chutney#1 Sambar, South Indian style (180 g) | 5/5 | 219, 136, 193, 162, 150 | 51% | 1.19, 0.98, 1.09, 1.12, 1.29 | lentils 5/5; 42-70 g; 2n; 1r<br>oil 5/5; 3-5 g; 4n; 3r<br>vegetables 3/5; 30-55 g; 1n; 1r<br>tomatoes 5/5; 20-28 g; 1n; 1r<br>spices 3/5; 5-5 g; 1n; 1r<br>onions 5/5; 12-20 g; 1n; 1r<br>tamarinds 3/5; 3-6 g; 1n; 1r<br>sambar powder 2/5; 3-4 g; 1n; 1r<br>tamarind 2/5; 4-5 g; 1n; 1r<br>drumstick pods 2/5; 18-20 g; 1n; 1r<br>pumpkin 2/5; 12-12 g; 1n; 1r<br>mustard seed 2/5; 0-1 g; 2n; 2r<br>water 5/5; 45-87 g; 3n; 2r<br>salt 4/5; 0-0 g; 1n; 1r<br>mustard seeds 1/5; 0-0 g; 1n; 1r<br>chillies 1/5; 0-0 g; 1n; 1r<br>curry leaves 3/5; 0-1 g; 1n; 1r |
| 3-idli-sambar-chutney#2 Chutney, coconut (35 g) | 5/5 | 67, 52, 46, 54, 49 | 40% | 1.11, 1.00, 0.97, 0.97, 1.00 | coconut 5/5; 22-27 g; 1n; 1r<br>oil 4/5; 0-2 g; 1n; 1r<br>chili pepper 3/5; 2-2 g; 1n; 1r<br>spices 1/5; 1-1 g; 1n; 1r<br>ginger 2/5; 1-1 g; 1n; 1r<br>pepper 1/5; 2-2 g; 1n; 1r<br>water 5/5; 5-10 g; 2n; 2r<br>salt 5/5; 0-0 g; 1n; 1r<br>yogurt 1/5; 0-0 g; 1n; 1r<br>peppers 1/5; 1-1 g; 1n; 1r<br>mustard oil 1/5; 0-0 g; 1n; 1r |
| chicken-biryani-plate#0 Chicken biryani, cooked (400 g) | 5/5 | 814, 784, 836, 842, 808 | 7% | 1.27, 1.24, 1.27, 1.24, 1.22 | rice 5/5; 285-305 g; 1n; 1r<br>chicken 5/5; 95-120 g; 2n; 2r<br>oil 5/5; 12-17 g; 4n; 4r<br>ghee 4/5; 5-5 g; 1n; 1r<br>onions 5/5; 25-35 g; 2n; 2r<br>yogurt 5/5; 18-25 g; 1n; 1r<br>spices 5/5; 0-8 g; 2n; 1r<br>tomatoes 2/5; 12-15 g; 1n; 1r<br>garlic 2/5; 5-5 g; 1n; 1r<br>ginger 2/5; 5-5 g; 1n; 1r<br>herbs 6/5; 4-5 g; 4n; 3r<br>mint 3/5; 2-4 g; 1n; 1r<br>coriander leaves 1/5; 4-4 g; 1n; 1r<br>salt 4/5; 0-0 g; 1n; 1r<br>water 2/5; 20-25 g; 1n; 1r |
| 150g-rice#0 Rice, white, cooked (150 g) | 5/5 | 195, 195, 195, 195, 195 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | rice 5/5; 150-150 g; 1n; 1r |
| 1-banana#0 Bananas, raw (118 g) | 5/5 | 105, 105, 105, 105, 105 | 0% | 1.00, 1.00, 1.00, 1.00, 1.00 | bananas 5/5; 118-118 g; 1n; 1r |

Median kcal spread 9%, worst 95%.

## USDA: every ingredient name the runs produced

| Canonical name from pass 2 | Type | Uses | Matched row | Data type | Similarity | kcal/100 g |
|---|---|---|---|---|---|---|
| Bananas, raw | BASE | 20 | 173944 Bananas, raw | sr_legacy_food | 0.919 | 89 |
| Beans, urad dal, mature seeds, cooked | BASE | 1 | 175239 Beans, black turtle, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.829 | 130 |
| Bread, Indian flatbread, roti, cooked | BASE | 1 | 2707713 Bread, chappatti or roti | survey_food | 0.831 | 299 |
| Bread, chapati or roti, whole wheat, cooked | BASE | 1 | 2707713 Bread, chappatti or roti | survey_food | 0.864 | 299 |
| Bread, roti, whole wheat, cooked | BASE | 2 | 2707710 Bread, whole wheat, toasted | survey_food | 0.841 | 279 |
| Bread, wheat, roti, cooked | BASE | 1 | 172687 Bread, wheat, toasted | sr_legacy_food | 0.837 | 313 |
| Bread, wheat, toasted | BASE | 4 | 172687 Bread, wheat, toasted | sr_legacy_food | 0.929 | 313 |
| Bread, white, commercially prepared, toasted | BASE | 2 | 174925 Bread, white, commercially prepared, toasted | sr_legacy_food | 0.937 | 290 |
| Bread, white, toasted | BASE | 2 | 2707599 Bread, white, toasted | survey_food | 0.927 | 293 |
| Bread, whole-wheat, toasted | BASE | 2 | 2707710 Bread, whole wheat, toasted | survey_food | 0.932 | 279 |
| Carrots, cooked | BASE | 1 | 2710793 Carrots, cooked, as ingredient | survey_food | 0.898 | 50 |
| Cauliflower, cooked | BASE | 1 | 2710801 Cauliflower, cooked, as ingredient | survey_food | 0.885 | 26 |
| Cauliflower, raw | BASE | 3 | 2709777 Cauliflower, raw | survey_food | 0.923 | 25 |
| Chicken, breast, meat and skin, cooked | BASE | 1 | 171075 Chicken, broilers or fryers, breast, meat and skin, cooked, roasted | sr_legacy_food | 0.877 | 197 |
| Chicken, broilers or fryers, meat and skin, cooked, roasted | BASE | 1 | 171450 Chicken, broilers or fryers, meat and skin, cooked, roasted | sr_legacy_food | 0.928 | 239 |
| Chicken, meat and skin, cooked | BASE | 7 | 173635 Chicken, roasting, meat and skin, cooked, roasted | sr_legacy_food | 0.871 | 223 |
| Chicken, thigh, meat and skin, cooked | BASE | 1 | 173625 Chicken, broilers or fryers, thigh, meat and skin, cooked, roasted | sr_legacy_food | 0.879 | 232 |
| Chili pepper, green, raw | BASE | 7 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.900 | 40 |
| Chili pepper, hot, green, raw | BASE | 1 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.916 | 40 |
| Chili peppers, red, dried | BASE | 1 | 168570 Peppers, hot chile, sun-dried | sr_legacy_food | 0.856 | 324 |
| Chili powder | BASE | 3 | 171319 Spices, chili powder | sr_legacy_food | 0.867 | 282 |
| Chillies, green, raw | BASE | 1 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.877 | 40 |
| Chillies, red, dried | BASE | 1 | 168570 Peppers, hot chile, sun-dried | sr_legacy_food | 0.836 | 324 |
| Cilantro, leaves | BASE | 1 | 2709782 Cilantro, raw | survey_food | 0.870 | 23 |
| Coconut, meat, fresh, grated | BASE | 2 | 167903 Pork, fresh, ground, cooked | sr_legacy_food | 0.777 | 297 |
| Coconut, meat, raw | BASE | 8 | 175290 Veal, ground, raw | sr_legacy_food | 0.779 | 197 |
| Coriander leaves, fresh | BASE | 1 | 169997 Coriander (cilantro) leaves, raw | sr_legacy_food | 0.835 | 23 |
| Coriander leaves, raw | BASE | 4 | 169997 Coriander (cilantro) leaves, raw | sr_legacy_food | 0.883 | 23 |
| Cucumber, peeled, raw | BASE | 2 | 169225 Cucumber, peeled, raw | sr_legacy_food | 0.927 | 10 |
| Cucumber, with peel, raw | BASE | 8 | 168409 Cucumber, with peel, raw | sr_legacy_food | 0.922 | 15 |
| Cumin seed | BASE | 1 | 170923 Spices, cumin seed | sr_legacy_food | 0.832 | 375 |
| Curry leaves, raw | BASE | 6 | 169272 Pumpkin leaves, raw | sr_legacy_food | 0.832 | 19 |
| Drumstick, cooked | BASE | 1 | 170484 Drumstick pods, cooked, boiled, drained, without salt | sr_legacy_food | 0.840 | 36 |
| Drumstick pods, cooked | BASE | 2 | 170484 Drumstick pods, cooked, boiled, drained, without salt | sr_legacy_food | 0.887 | 36 |
| Drumsticks, cooked | BASE | 1 | 168532 Drumstick pods, cooked, boiled, drained, with salt | sr_legacy_food | 0.823 | 36 |
| Egg, whole, cooked | BASE | 2 | 172187 Egg, whole, cooked, scrambled | sr_legacy_food | 0.898 | 149 |
| Egg, whole, cooked, hard-boiled | BASE | 10 | 173424 Egg, whole, cooked, hard-boiled | sr_legacy_food | 0.932 | 155 |
| Egg, whole, cooked, omelet | BASE | 3 | 172185 Egg, whole, cooked, omelet | sr_legacy_food | 0.917 | 154 |
| Egg, whole, raw, fresh | BASE | 5 | 171287 Egg, whole, raw, fresh | sr_legacy_food | 0.914 | 143 |
| Garlic, cooked | BASE | 1 | 2709932 Garlic, cooked | survey_food | 0.931 | 142 |
| Garlic, raw | BASE | 6 | 2709786 Garlic, raw | survey_food | 0.918 | 143 |
| Ghee | BASE | 8 | 2710168 Ghee, clarified butter | survey_food | 0.878 | 876 |
| Ginger, raw | BASE | 6 | 169231 Ginger root, raw | sr_legacy_food | 0.916 | 80 |
| Ginger root, raw | BASE | 1 | 169231 Ginger root, raw | sr_legacy_food | 0.926 | 80 |
| Guava, raw | BASE | 5 | 2709238 Guava, raw | survey_food | 0.908 | 68 |
| Guavas, common, raw | BASE | 3 | 173044 Guavas, common, raw | sr_legacy_food | 0.938 | 68 |
| Guavas, raw | BASE | 2 | 173044 Guavas, common, raw | sr_legacy_food | 0.902 | 68 |
| Herbs, cilantro, raw | BASE | 3 | 2709782 Cilantro, raw | survey_food | 0.881 | 23 |
| Herbs, coriander leaves, raw | BASE | 4 | 2709782 Cilantro, raw | survey_food | 0.862 | 23 |
| Herbs, mint, fresh | BASE | 4 | 173475 Spearmint, fresh | sr_legacy_food | 0.859 | 44 |
| Herbs, mint, raw | BASE | 1 | 2709796 Parsley, raw | survey_food | 0.800 | 36 |
| Idli, rice and black gram, steamed | BASE | 2 | 2708994 Black beans and white rice | survey_food | 0.736 | 160 |
| Lemon juice, raw | BASE | 1 | 167747 Lemon juice, raw | sr_legacy_food | 0.922 | 22 |
| Lentils, cooked | BASE | 24 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.870 | 114 |
| Lentils, mature seeds, black gram, cooked | BASE | 1 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.858 | 114 |
| Lentils, mature seeds, cooked | BASE | 15 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.900 | 114 |
| Lentils, pigeon peas, mature seeds, cooked | BASE | 1 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.865 | 114 |
| Lentils, urad, cooked | BASE | 1 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.832 | 114 |
| Lentils, urad, mature seeds, cooked | BASE | 1 | 175254 Lentils, mature seeds, cooked, boiled, with salt | sr_legacy_food | 0.865 | 114 |
| Milk, whole, 3.25% milkfat | BASE | 2 | 172217 Milk, whole, 3.25% milkfat, without added vitamin A and vitamin D | sr_legacy_food | 0.893 | 61 |
| Milk, whole, 3.25% milkfat, with added vitamin D | BASE | 8 | 171265 Milk, whole, 3.25% milkfat, with added vitamin D | sr_legacy_food | 0.913 | 61 |
| Mint, fresh | BASE | 5 | 173475 Spearmint, fresh | sr_legacy_food | 0.897 | 44 |
| Mung beans, mature seeds, raw | BASE | 1 | 174256 Mung beans, mature seeds, raw | sr_legacy_food | 0.925 | 347 |
| Mustard oil | BASE | 1 | 172337 Oil, mustard | sr_legacy_food | 0.897 | 884 |
| Mustard seed | BASE | 1 | 2710085 Mustard | survey_food | 0.832 | 69 |
| Mustard seed, ground | BASE | 1 | 170929 Spices, mustard seed, ground | sr_legacy_food | 0.853 | 508 |
| Mustard seed, whole | BASE | 3 | 170929 Spices, mustard seed, ground | sr_legacy_food | 0.804 | 508 |
| Mustard seeds, whole | BASE | 2 | 170929 Spices, mustard seed, ground | sr_legacy_food | 0.808 | 508 |
| Oil, canola | BASE | 2 | 748278 Oil, canola | foundation_food | 0.937 | 884 |
| Oil, coconut | BASE | 9 | 171412 Oil, coconut | sr_legacy_food | 0.923 | 892 |
| Oil, cooking | BASE | 1 | 171413 Oil, olive, salad or cooking | sr_legacy_food | 0.858 | 884 |
| Oil, sesame, for cooking | BASE | 1 | 171016 Oil, sesame, salad or cooking | sr_legacy_food | 0.900 | 884 |
| Oil, sesame, industrial, cooking | BASE | 1 | 2710190 Sesame oil | survey_food | 0.861 | 884 |
| Oil, sesame, industrial, for salads and cooking | BASE | 1 | 171016 Oil, sesame, salad or cooking | sr_legacy_food | 0.881 | 884 |
| Oil, sesame, industrial, fully hydrogenated | BASE | 1 | 171441 Oil, industrial, cottonseed, fully hydrogenated | sr_legacy_food | 0.889 | 884 |
| Oil, sesame, industrial, refined | BASE | 1 | 2710190 Sesame oil | survey_food | 0.853 | 884 |
| Oil, sesame, salad or cooking | BASE | 3 | 171016 Oil, sesame, salad or cooking | sr_legacy_food | 0.933 | 884 |
| Oil, sunflower | BASE | 1 | 1750349 Oil, sunflower | foundation_food | 0.933 | 884 |
| Oil, sunflower, | BASE | 1 | 1750349 Oil, sunflower | foundation_food | 0.929 | 884 |
| Oil, vegetable | BASE | 22 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.857 | 884 |
| Oil, vegetable, (partially hydrogenated), cooking | BASE | 1 | 171012 Oil, soybean, salad or cooking, (partially hydrogenated) | sr_legacy_food | 0.874 | 884 |
| Oil, vegetable, canola | BASE | 2 | 748278 Oil, canola | foundation_food | 0.902 | 884 |
| Oil, vegetable, cooking | BASE | 16 | 171413 Oil, olive, salad or cooking | sr_legacy_food | 0.843 | 884 |
| Oil, vegetable, soybean | BASE | 3 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.922 | 884 |
| Oil, vegetable, sunflower | BASE | 4 | 1750349 Oil, sunflower | foundation_food | 0.883 | 884 |
| Oil, vegetable, sunflower, refined | BASE | 1 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.887 | 884 |
| Oil, vegetable, used for cooking | BASE | 3 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.838 | 884 |
| Oil, vegetable, used for frying | BASE | 2 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.831 | 884 |
| Onions, cooked | BASE | 25 | 2710796 Onions, cooked, as ingredient | survey_food | 0.903 | 47 |
| Onions, raw | BASE | 22 | 2709795 Onions, raw | survey_food | 0.925 | 38 |
| Onions, sautéed | BASE | 4 | 170004 Onions, yellow, sauteed | sr_legacy_food | 0.898 | 123 |
| Peas, green, cooked | BASE | 1 | 2709958 Green peas, cooked, from restaurant | survey_food | 0.873 | 119 |
| Peas, green, raw | BASE | 2 | 170419 Peas, green, raw | sr_legacy_food | 0.930 | 81 |
| Pepper, hot chile, green, raw | BASE | 1 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.911 | 40 |
| Pepper, hot chili, green, raw | BASE | 1 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.923 | 40 |
| Peppers, hot chili, green, raw | BASE | 1 | 170497 Peppers, hot chili, green, raw | sr_legacy_food | 0.937 | 40 |
| Potatoes, boiled | BASE | 1 | 2709386 Potato, boiled, ready-to-heat | survey_food | 0.880 | 126 |
| Potatoes, cooked | BASE | 4 | 2710790 Potato, cooked, as ingredient | survey_food | 0.861 | 81 |
| Potatoes, flesh and skin, boiled | BASE | 5 | 170114 Potatoes, boiled, cooked in skin, flesh, with salt | sr_legacy_food | 0.874 | 87 |
| Potatoes, flesh and skin, cooked | BASE | 5 | 170026 Potatoes, flesh and skin, raw | sr_legacy_food | 0.876 | 77 |
| Potatoes, flesh and skin, cooked, boiled | BASE | 3 | 170114 Potatoes, boiled, cooked in skin, flesh, with salt | sr_legacy_food | 0.876 | 87 |
| Potatoes, flesh and skin, cooked, mashed | BASE | 1 | 170026 Potatoes, flesh and skin, raw | sr_legacy_food | 0.848 | 77 |
| Potatoes, flesh and skin, raw | BASE | 4 | 170026 Potatoes, flesh and skin, raw | sr_legacy_food | 0.930 | 77 |
| Potatoes, peeled, boiled | BASE | 1 | 170519 Potatoes, boiled, cooked in skin, skin, with salt | sr_legacy_food | 0.868 | 78 |
| Pumpkin, cooked | BASE | 4 | 2709692 Pumpkin, cooked | survey_food | 0.932 | 52 |
| Rice, white, cooked | BASE | 35 | 2710788 Rice, white, cooked, as ingredient | survey_food | 0.906 | 130 |
| Rice, white, long-grain, cooked | BASE | 10 | 169759 Rice, white, long-grain, parboiled, unenriched, cooked | sr_legacy_food | 0.895 | 123 |
| Rice, white, raw | BASE | 1 | 2512381 Rice, white, long grain, unenriched, raw | foundation_food | 0.886 | 370 |
| Rice and black gram, fermented batter, steamed | BASE | 2 | 2708994 Black beans and white rice | survey_food | 0.763 | 160 |
| Salt, table | BASE | 54 | 173468 Salt, table | sr_legacy_food | 0.912 | 0 |
| Sambar powder | BASE | 2 | 170924 Spices, curry powder | sr_legacy_food | 0.780 | 325 |
| Seed, mustard, whole | BASE | 1 | 170929 Spices, mustard seed, ground | sr_legacy_food | 0.823 | 508 |
| Seeds, mustard, whole | BASE | 1 | 170929 Spices, mustard seed, ground | sr_legacy_food | 0.830 | 508 |
| Seeds, sesame, whole, dried | BASE | 1 | 170150 Seeds, sesame seeds, whole, dried | sr_legacy_food | 0.913 | 573 |
| Spices, Indian curry powder | BASE | 1 | 170924 Spices, curry powder | sr_legacy_food | 0.896 | 325 |
| Spices, Indian style, mixed | BASE | 1 | 170924 Spices, curry powder | sr_legacy_food | 0.790 | 325 |
| Spices, Indian, mixed | BASE | 1 | 172231 Spices, turmeric, ground | sr_legacy_food | 0.805 | 312 |
| Spices, biryani masala | BASE | 7 | 170924 Spices, curry powder | sr_legacy_food | 0.784 | 325 |
| Spices, biryani spice mixture | BASE | 1 | 172231 Spices, turmeric, ground | sr_legacy_food | 0.774 | 312 |
| Spices, chili powder | BASE | 6 | 171319 Spices, chili powder | sr_legacy_food | 0.912 | 282 |
| Spices, coriander seed | BASE | 3 | 170922 Spices, coriander seed | sr_legacy_food | 0.915 | 298 |
| Spices, cumin seed | BASE | 17 | 170923 Spices, cumin seed | sr_legacy_food | 0.910 | 375 |
| Spices, curry powder | BASE | 24 | 170924 Spices, curry powder | sr_legacy_food | 0.912 | 325 |
| Spices, mixed | BASE | 1 | 171315 Spices, allspice, ground | sr_legacy_food | 0.816 | 263 |
| Spices, mixed, ground | BASE | 1 | 171315 Spices, allspice, ground | sr_legacy_food | 0.872 | 263 |
| Spices, sambar powder | BASE | 6 | 170924 Spices, curry powder | sr_legacy_food | 0.836 | 325 |
| Spices, turmeric, ground | BASE | 6 | 172231 Spices, turmeric, ground | sr_legacy_food | 0.924 | 312 |
| Spices, whole and ground | BASE | 1 | 171315 Spices, allspice, ground | sr_legacy_food | 0.873 | 263 |
| Sugar, granulated | BASE | 8 | 169655 Sugars, granulated | sr_legacy_food | 0.923 | 387 |
| Tamarind, pulp | BASE | 1 | 2709269 Tamarind | survey_food | 0.849 | 239 |
| Tamarind, raw | BASE | 3 | 167763 Tamarinds, raw | sr_legacy_food | 0.895 | 239 |
| Tamarinds, raw | BASE | 5 | 167763 Tamarinds, raw | sr_legacy_food | 0.920 | 239 |
| Tomatoes, cooked | BASE | 19 | 2709721 Tomatoes, fresh, cooked | survey_food | 0.905 | 50 |
| Tomatoes, raw | BASE | 11 | 2709719 Tomatoes, raw | survey_food | 0.910 | 20 |
| Tomatoes, red, ripe, cooked | BASE | 2 | 170050 Tomatoes, red, ripe, cooked | sr_legacy_food | 0.932 | 18 |
| Tomatoes, red, ripe, raw | BASE | 11 | 2709719 Tomatoes, raw | survey_food | 0.888 | 20 |
| Vegetable oil | BASE | 2 | 172370 Oil, vegetable, soybean, refined | sr_legacy_food | 0.855 | 884 |
| Vegetables, mixed, cooked | BASE | 12 | 2710012 Classic mixed vegetables, cooked, from restaurant | survey_food | 0.861 | 100 |
| Water | BASE | 27 | 2710707 Water, tap | survey_food | 0.852 | 0 |
| Water, bottled, generic | BASE | 2 | 174158 Water, bottled, generic | sr_legacy_food | 0.923 | 0 |
| Water, municipal | BASE | 5 | 175103 Beverages, water, tap, municipal | sr_legacy_food | 0.862 | 0 |
| Water, tap | BASE | 10 | 2710707 Water, tap | survey_food | 0.932 | 0 |
| Water, tap, drinking | BASE | 35 | 173647 Beverages, water, tap, drinking | sr_legacy_food | 0.912 | 0 |
| Wheat, whole grain, flour | BASE | 2 | 168944 Wheat flour, whole-grain, soft wheat | sr_legacy_food | 0.879 | 332 |
| Wheat flour, whole-grain | BASE | 33 | 168944 Wheat flour, whole-grain, soft wheat | sr_legacy_food | 0.879 | 332 |
| Yogurt, plain, whole milk | BASE | 30 | 2705418 Yogurt, whole milk, plain | survey_food | 0.925 | 78 |
| Yogurt, whole milk, plain | BASE | 1 | 2705418 Yogurt, whole milk, plain | survey_food | 0.926 | 78 |

147 distinct names, 60 ingredient keys (text before the first comma). 21 keys resolve to more than one row:

| Ingredient key | Names | Rows | kcal/100 g range |
|---|---|---|---|
| mustard seed | 3 | 2 | 69-508 |
| chillies | 2 | 2 | 40-324 |
| rice | 3 | 3 | 123-370 |
| spices | 14 | 6 | 263-375 |
| coconut | 2 | 2 | 197-297 |
| onions | 3 | 3 | 38-123 |
| seeds | 2 | 2 | 508-573 |
| potatoes | 8 | 5 | 77-126 |
| chicken | 4 | 4 | 197-239 |
| peas | 2 | 2 | 81-119 |
| bread | 8 | 5 | 279-313 |
| tomatoes | 4 | 3 | 18-50 |
| herbs | 4 | 3 | 23-44 |
| egg | 4 | 4 | 143-155 |
| oil | 20 | 9 | 884-892 |
| cucumber | 2 | 2 | 10-15 |
| cauliflower | 2 | 2 | 25-26 |
| garlic | 2 | 2 | 142-143 |
| milk | 2 | 2 | 61-61 |
| tamarind | 2 | 2 | 239-239 |
| water | 5 | 4 | 0-0 |

Names matched to a row with no energy value: 0

Resolver name groups (usda-resolver.cases.json): 44/115 groups resolve every term to the same row.
Groups with at least one term on a row with no energy value: 0.

## Timing and tokens

| Stage | Calls | Median ms | p90 ms | Median prompt tokens | Median completion tokens | Reasoning tokens (max) | Finish reasons |
|---|---|---|---|---|---|---|---|
| pass1 | 65 | 2794 | 4198 | 959 | 216 | 0 | stop x65 |
| pass2 | 240 | 2474 | 5481 | 883 | 159 | 0 | stop x240 |

E2E wall time (run 6 at a time, so indicative only): median 5.5 s, max 14.4 s.
