# USDA Raw Data Guide

What the four USDA FoodData Central files in `backend/raw_data/` contain, how their records link to each other, and what the ingestion in `backend/cmd/usda/main.go` keeps. The folder is git-ignored; download the archives from FoodData Central. Loading them is covered in the [USDA Database Tool](usda-database.md).

Figures were computed from these files on 2026-11-16; the Survey field details in sections 3 to 7 were rechecked across the whole Survey file on 2026-11-30. Branded figures come from a sample of the first 858 records, because that file is 3.3 GB unzipped.

Every list entry, attribute, portion, nutrient row and recipe line also has an `id`. It is a row id with no meaning outside the file; the food's own key is `fdcId`.

## 1. The four files

| File | Dataset | Version | Foods | What it is |
|---|---|---|---|---|
| `FoodData_Central_foundation_food_json_2026-04-30.zip` | Foundation | 2026-04 | 363 | Lab-analysed basic foods with measured ranges |
| `FoodData_Central_sr_legacy_food_json_2018-04.zip` | SR Legacy | 2018-04 (final) | 7,793 | The older standard reference: basic and processed foods |
| `FoodData_Central_survey_food_json_2024-10-31.zip` | Survey (FNDDS) | 2021-2023 cycle | 5,432 | Dishes as eaten, each with a recipe and portions |
| `FoodData_Central_branded_food_json_2026-04-30.zip` | Branded | 2026-04 | 455,458 rows in the local DB | Packaged products from label data |

Each zip holds one JSON file: an object with a single key whose value is the list of foods. Some list entries are `null` and must be skipped.

## 2. Fields every food has

| Field | Meaning |
|---|---|
| `fdcId` | Unique id across all four files. This is the key in `usda_foods` |
| `description` | The food's name, in USDA's inverted style ("Egg, whole, raw, fresh") |
| `dataType` | `Foundation`, `SR Legacy`, `Survey (FNDDS)` or `Branded` |
| `foodNutrients` | List of nutrient amounts, per 100 g of the food |
| `foodPortions` | List of household units with gram weights (not in Branded) |
| `foodAttributes` | Extra facts; only Survey and Branded fill it |
| `publicationDate` | When the record was published |

## 3. How records link

```text
Branded ── gtinUpc (barcode) ──> the physical product          (no link to other files)

Survey dish ── inputFoods[].ingredientCode ──┬─ 4-5 digits ──> SR Legacy / Foundation food, by ndbNumber
   │                                         └─ 8 digits ────> another Survey dish, by foodCode
   ├─ foodPortions[].modifier ── portion code (same codes as inputFoods[].portionCode)
   └─ wweiaFoodCategory ── one of 172 categories

Foundation food ── inputFoods[].inputFood ──> the lab samples it was averaged from (not a recipe)
```

| Key | Lives in | Points to |
|---|---|---|
| `fdcId` | every food | nothing else; it is the record's own id |
| `ndbNumber` | SR Legacy, Foundation | the older USDA number; Survey recipes use it to name ingredients |
| `foodCode` | Survey | the 8-digit survey code, stored as a string; nested recipe ingredients use it (as a number) |
| `ingredientCode` | Survey `inputFoods` | an `ndbNumber` or a `foodCode` |
| `gtinUpc` | Branded | the product barcode |

Of 18,584 Survey ingredient lines, 76% resolve to an SR Legacy or Foundation food, 23% to another Survey dish, and 217 to nothing. The unresolved ones are fortification entries such as "Vitamin D as ingredient".

Example: the Survey omelet's ingredient code `1123` is the `ndbNumber` of SR Legacy "Egg, whole, raw, fresh" (`fdcId` 171287).

The first digit of a `foodCode` is the FNDDS food group. The file does not say so, but the categories match it: 1 milk and dairy, 2 meat, poultry and fish, 3 eggs, 4 legumes, nuts and seeds, 5 grain products, 6 fruits, 7 vegetables, 8 fats and oils, 9 sugars, sweets and beverages. Dal is `41305050`. The grouping is loose: peanut butter and jelly sandwiches are in group 4.

Survey dishes also carry `startDate` and `endDate` (the survey period, 2021 to 2023) and `foodClass` ("Survey").

## 4. Nutrients

Each entry in `foodNutrients` names a nutrient and gives its amount per 100 g:

```json
{"type": "FoodNutrient", "id": 34268954,
 "nutrient": {"id": 1003, "number": "203", "name": "Protein", "rank": 600, "unitName": "g"},
 "amount": 8.6}
```

| Field | Meaning |
|---|---|
| `amount` | Amount per 100 g of the food |
| `nutrient.id` | The nutrient's id; key on this (table below) |
| `nutrient.number` | The older USDA nutrient number for the same nutrient ("203" is protein); do not key on it |
| `nutrient.rank` | Sort order on USDA's website |
| `type`, outer `id` | Always "FoodNutrient", and a row id |

| | Foundation | SR Legacy | Survey | Branded |
|---|---|---|---|---|
| Distinct nutrients | 228 | 149 | 65 | about 14 per product |
| Typical count per food | 27 | 85 | 65 | 14 |
| Extra fields per row | `min`, `max`, `median`, `dataPoints`, derivation | `dataPoints`, derivation, some `min`/`max` | none | none |

Nutrient ids used most:

| Id | Nutrient | Unit |
|---|---|---|
| 1008 | Energy | kcal |
| 1003 | Protein | g |
| 1004 | Total lipid (fat) | g |
| 1005 | Carbohydrate, by difference | g |
| 1079 | Fiber, total dietary | g |
| 2000 | Total Sugars | g |
| 1258 | Fatty acids, total saturated | g |
| 1093 | Sodium, Na | mg |
| 1253 | Cholesterol | mg |

Points to know:

- **Foundation energy is split across ids.** Only 95 of 363 Foundation foods have id 1008. 226 have id 2047 and 199 have id 2048, the two Atwater-factor energy values. Ingestion accepts any nutrient whose name contains "energy" with unit kcal, so the last one listed wins.
- **Foundation gives measured ranges.** About 80% of its nutrient rows carry `min`, `max` and `median` from lab samples.
- **Fibre is missing for some foods:** 185 of 363 Foundation foods and 7,231 of 7,793 SR Legacy foods have it.
- **Survey values describe the finished dish**, computed from its recipe. 5,431 dishes have the same 65 nutrients; one has none. The dish total does not need to be summed from the ingredients.
- **Branded also has `labelNutrients`**, the per-serving values printed on the pack.

## 5. Portions

A portion is a household unit with its weight in grams. Each file names the unit in a different field.

### Survey: `portionDescription`

```json
{"portionDescription": "1 egg",                  "gramWeight": 55,  "modifier": "60710", "sequenceNumber": 1}
{"portionDescription": "1 cup",                  "gramWeight": 135, "modifier": "10205", "sequenceNumber": 2}
{"portionDescription": "Quantity not specified", "gramWeight": 110, "modifier": "90000", "sequenceNumber": 3}
```

- `gramWeight` is the weight of that serving and is the useful number. One portion in the file has `gramWeight` 0.
- `modifier` is a numeric **portion code**. There are 1,134 distinct codes, and each always has the same `portionDescription`, so the code and the text are interchangeable. `inputFoods[].portionCode` uses the same codes.
- The first digit groups the codes. This is inferred from the data, not documented in the file:

  | First digit | Codes | Unit | Examples |
  |---|---|---|---|
  | 1 | 45 | cup | `10205` "1 cup", "1 cup, NFS", "1 cup, canned" |
  | 2 | 4 | spoon | `21000` "1 tablespoon", "1 teaspoon" |
  | 3 | 4 | fluid ounce | `30000` "1 fl oz", "1 fl oz (with ice)" |
  | 4 | 16 | weight ounce | "1 oz", "1 oz, boneless, cooked" |
  | 5 | 7 | cubic or surface inch | `51000` "1 cubic inch" |
  | 6 | 1,054 | named and counted units | `60919` "1 large", `61238` "1 medium", `62015` "1 small", `61667` "1 piece", "1 6 oz container" |
  | 8 | 1 | | "1 crab" |
  | 9 | 3 | default serving | `90000` "Quantity not specified", plus "if appetizer" and "if main course in meal" variants |

- "Quantity not specified" (`90000`) is the default serving when no amount is given: what someone ate when they did not say how much. 5,363 dishes have one; for dal it is 240 g.
- `measureUnit` is present on all 22,194 Survey portions but is always "undetermined" (id 9999).
- `sequenceNumber` is display order.

### SR Legacy: `modifier`

```json
{"amount": 1.0, "modifier": "medium",      "gramWeight": 44.0}
{"amount": 1.0, "modifier": "extra large", "gramWeight": 56.0}
{"amount": 1.0, "modifier": "cup (4.86 large eggs)", "gramWeight": 243.0}
```

`amount` is how many of the unit the weight covers. `measureUnit` is "undetermined" here too.

### Foundation: `measureUnit`

```json
{"amount": 2.0, "measureUnit": {"name": "tablespoon", "abbreviation": "tbsp"}, "gramWeight": 33.9}
{"amount": 1.0, "measureUnit": {"name": "RACC"}, "gramWeight": 30.0}
```

`RACC` is the US labelling reference amount, not a household unit.

### Branded: one label serving

```json
"servingSize": 28, "servingSizeUnit": "g", "householdServingFullText": "0.25 cup"
```

There is no `foodPortions` list. `servingSizeUnit` is `g` or `ml`. The household text is free-form ("1 PIECE", "2 WAFFLES", "1.07 ONZ").

### Coverage

| | Foundation | SR Legacy | Survey |
|---|---|---|---|
| Foods with any portion | 285 of 363 | 7,533 of 7,793 | all 5,432 |
| Foods with a count-style unit (piece, slice, egg, large) | 47 | 3,165 | 3,531 |
| Foods with a volume unit (cup, tbsp, fl oz) | 35 | 3,305 | 4,278 |
| Average portions per food | 1.1 | 1.9 | 4.1 |
| Most common units | RACC | oz, cup, tbsp | cup, fl oz, piece, slice |

The units and default sizes are American: cups, ounces, US egg grades. Gram weights are usable anywhere, but defaults reflect US habits. A commercial roti is 68 g in SR Legacy; Survey lists a medium roti at 40 g and a serving of dal at 240 g.

## 6. Recipes (Survey only)

Every Survey dish except one has `inputFoods`: the ingredients it was computed from.

```json
{"ingredientDescription": "Eggs, Grade A, Large, egg whole", "ingredientCode": 1123, "ingredientWeight": 100, "amount": 100, "unit": "GM", "portionCode": "0",     "retentionCode": 101, "sequenceNumber": 1}
{"ingredientDescription": "Butter, stick, salted",           "ingredientCode": 1001, "ingredientWeight": 7,   "amount": 7,   "unit": "GM", "portionCode": "0",     "retentionCode": 0,   "sequenceNumber": 3}
{"ingredientDescription": "Milk, NFS",                       "ingredientCode": 11100000, "ingredientWeight": 183, "amount": 0.75, "unit": "C", "portionCode": "10205", "retentionCode": 2152, "sequenceNumber": 15}
```

| Field | Meaning |
|---|---|
| `ingredientWeight` | Grams of this ingredient, before cooking. Use this field. Weights are relative: divide by the recipe total for the share |
| `ingredientCode` | Link to the ingredient's own record (section 3) |
| `ingredientDescription`, `foodDescription` | The ingredient's name. The two are identical on all 18,584 lines |
| `amount`, `unit` | The original measure. Units: `GM` grams, `C` cup, `TS` teaspoon, `TB` tablespoon, `LB` pound, `FO` fluid ounce, `WO` weight ounce, `PT` pint, `QT` quart. `CP` also appears; its meaning is not confirmed |
| `portionCode`, `portionDescription` | The portion used to turn `amount` into grams, with the same codes as `foodPortions[].modifier`. `"0"` with `"NONE"` (14,483 lines) means the amount was already in grams. Example: milk with `amount` 8, `unit` `FO`, `portionCode` `10205` ("1 cup") and `ingredientWeight` 244 |
| `retentionCode` | Names a nutrient-loss factor for cooking. `0` means none was applied (15,579 lines); it is set on the other 3,005. The factor table is not in these files, so codes such as 101, 301 and 2154 cannot be decoded from this data |
| `sequenceNumber` | Order in the recipe. **The array is not in this order** in 3,151 of the 3,829 dishes with more than one ingredient; sort by this field |

Some weights carry float noise, such as `0.8000000000000000444…` for 0.8 g of salt. Read them as ordinary floats.

Example, the Survey dish "Dal" (`fdcId` 2707427): lentils, cooked (`ingredientCode` 16070, 96 g, sequence 1), butter oil (1003, 4 g, sequence 2, listed first in the array) and salt (2047, 0.8 g). The lines add up to 100.8 g, so the shares are about 95%, 4% and 1%. Its moisture change is 0% because the lentils in the recipe are already cooked.

Recipe sizes: 1,602 dishes have one ingredient, 2,846 have two to five, and 983 have six or more.

Related facts on the dish:

- **Moisture change** is a `foodAttributes` entry of type "Adjustments", such as "Moisture change: 0%". It records water lost or gained in cooking, is free text that must be parsed, and is non-zero for 976 dishes. (This guide said 816 before 2026-11-30; a recount over every "Adjustments" entry gives 976, matching the [recipe plan](../../docs/plans/usda-survey-recipes.md).)
- **Nested recipes:** an 8-digit `ingredientCode` is another Survey dish with its own recipe, so a full expansion needs a second lookup.
- **Recipes are US approximations.** The chicken biryani recipe includes baked potatoes, basil and jalapeño.

Foundation foods also have `inputFoods`, but those list the lab samples behind the record, not ingredients. SR Legacy has none.

## 7. Names and categories

| Data | Where | Detail |
|---|---|---|
| Alternative names | Survey `foodAttributes`, type "Additional Description" | 9,647 entries, ordered by `rank`. Some are real names ("daal", "poori", "Masala Dosa"); many are fragments ("with or without fat", "other poultry") |
| Category | Survey `wweiaFoodCategory` | 172 categories, such as "Eggs and omelets". **`wweiaFoodCategoryCode` is not the category number**: on all 5,432 dishes it equals the `id` of the dish's "WWEIA Category description" attribute row. The real number is the value of the "WWEIA Category number" attribute (type "Attribute"); dal is 2802 |
| Category | Foundation and SR Legacy `foodCategory` | Broad groups, such as "Dairy and Egg Products" |
| Category | Branded `brandedFoodCategory` | Retail groups, such as "Cereal" |
| Scientific name | Foundation (23), SR Legacy (738) | `scientificName` |

Survey `foodAttributes` rows have three types, named by `foodAttributeType.name`: "Additional Description" (alternative names), "Adjustments" (moisture change) and "Attribute" (the WWEIA category as name/value pairs).

## 8. Branded-only fields

| Field | Meaning |
|---|---|
| `brandOwner` | Company name |
| `gtinUpc` | Barcode |
| `ingredients` | The label's ingredient list as one text string |
| `servingSize`, `servingSizeUnit`, `householdServingFullText` | The label serving (section 5) |
| `labelNutrients` | Per-serving values as printed |
| `marketCountry` | "United States" for every sampled record |
| `dataSource`, `modifiedDate`, `availableDate`, `foodUpdateLog` | Provenance and change history |

## 9. Foundation and SR Legacy extras

- `nutrientConversionFactors`: the calorie factors per gram of protein, fat and carbohydrate used for that food, and the nitrogen-to-protein factor.
- `isHistoricalReference`, `foodClass`: bookkeeping flags.

## 10. What ingestion keeps

`cmd/usda/main.go` reads four fields per food: `fdcId`, `description`, `dataType` and `foodNutrients`.

| Kept in `usda_foods` | Dropped |
|---|---|
| `fdc_id`, `description`, `data_type` | All portions and default servings |
| A normalised name | Survey recipes and moisture changes |
| kcal, protein, carbs, fat, fibre per 100 g, each with a "present" flag | Alternative names and categories |
| A quality score and flags | Every other nutrient, and Foundation's measured ranges |
| An embedding of the description | `ndbNumber` and `foodCode`, so recipe links cannot be followed |
| | All Branded label fields, including barcode and serving size |

`data_type` is stored as `foundation_food`, `sr_legacy_food`, `survey_food` or `branded_food`.

## 11. Caveats

- A portion importer needs three parsers, one per file (section 5).
- Portion text is free-form: `1 medium chappatti or roti (7")`, `1 cup, cooked, diced`.
- The same food can appear in more than one file with different values. Raw egg is in Foundation and SR Legacy; omelet is in SR Legacy and Survey.
- SR Legacy stopped updating in 2018.
- Indian dishes are thinly covered. Roti, paratha, puri, naan, idli, dosa, dal, sambar, biryani, samosa and palak paneer exist; raita and most sabzi dishes do not.

## 12. Other things in `backend/raw_data/`

- `Indian-Nutrient-Databank-INDB-/`: a cloned Indian recipe database. It is not used (decision of 2026-11-16).
- `pass1.json`, `pass2.json`: not covered by this guide.
