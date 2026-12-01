# Backend Go Roadmap & Feature Status

This document tracks technical debt, implemented functionality, active bug fixes, and missing features in the Go backend (`backend/`). Many open items were identified by comparing it against the retired TypeScript backend.

**Current focus (2026-11-17):** meal-analysis evals (section 3). Variance and accuracy come before latency.

**Legend:** `[x]` done, `[~]` partly done (the status line says what is left), `[ ]` not started, ~~struck through~~ removed from scope. Last checked against the code on 2026-11-17.

---

## 1. Bug Fixes & Refactoring

- [~] **Database DTO Layer**: Refactor database layer to use DTOs (Data Transfer Objects) for database interactions to prevent nil access errors in `internal/api/db.go:142` (e.g. `healthData.Height.Value`).
  - *Status: nil access is now guarded via nullable pointer scans in `internal/api/db.go`; a DTO layer itself has not been introduced.*
- [ ] **Non-empty Responses**: Fix PUT/POST requests returning empty right now instead of created/updated object (e.g. `UpsertUser`, `UpdateUserHealthData`).
  - *Status: both still return `api.Empty` (`internal/api/user.go`).*
- [x] **Remove Auth Bypasses in `internal/middleware/auth.go`**:
  - Remove `/users`, `/users/health-data`, and `/users/meals` from `publicRoutes` (lines 14–16).
  - Remove hardcoded test `userUid` injection and re-enable token validation for protected routes (line 24).
- [~] **Structured Context Logging**: Implement proper logging across all packages using `slog` with contextual fields, error objects, user UIDs, and analysis IDs instead of raw strings.
  - *Status: server packages (api, analysis, middleware) use `slog` with contextual fields; `cmd/usda` CLI still logs raw strings.*
- [ ] **Postman Collection Generator**: Add a lightweight Go script generator for Postman configuration in `cmd/gen_postman/main.go`. Defines the Postman v2.1 JSON schema, uses `protojson.Marshal` on empty instances of request messages (`api.UpdateUserRequest{}`, `api.HealthDataRequest{}`) to produce sample bodies, and outputs `calorify.postman_collection.json`.
- [ ] **Error bodies** *(new)*: a handler error is not written to the response body (`TODO` at `internal/api/api.go:162`), so clients get a status code with no message.

---

## 2. Meal Management (CRUD) & History Export

- [~] **Meal CRUD Handlers** (`internal/api/meal.go` & `internal/api/db.go`):
  - `GET /users/meals/{meal_id}`: Implement `GetMeal` to fetch a single logged meal and verify user ownership.
  - `GET /users/meals`: Implement `ListMeal` with pagination support (`page_size`, `page_token`), returning meals ordered by `created_at DESC`.
  - `POST /users/meals`: Implement `LogMeal` to persist user-confirmed or manually created meals with full macros, health scores, and metadata.
  - `PUT /users/meals/{meal_id}`: Implement `UpdateMeal` to edit an existing meal entry.
  - `DELETE /users/meals/{meal_id}`: Implement `DeleteMeal` to soft-delete or remove a logged meal.
  - *Status: all five routes are registered in `internal/api/api.go:51-55`, but the handlers in `internal/api/meal.go` still return 501 stubs.*
- [ ] **Meal History CSV Export**:
  - Implement meal history export (`GET /users/meals/export`) returning `text/csv` with `Content-Disposition: attachment; filename="calorify-meals-${userUid}.csv"`, containing timestamps, meal types, meal names, and macro values (calories, protein, carbs, fat, fiber).

---

## 3. Meal Analysis Pipeline & Clarifications

- [~] **Evals (active plan)**: Four evals that run independently (`pass1`, `pass2`, `usda`, `e2e`) with direct provider calls, through `cmd/meal_eval`. See [`docs/plans/meal-analysis-evals.md`](../docs/plans/meal-analysis-evals.md).
  - [x] First numbers, 2026-11-17: a standalone script (`evals/quick/`) ran end to end, pass 2 on frozen components, and USDA matching (13 inputs, 5 runs each). Record: [evals/records/2026-11-17-pipeline-baseline.md](evals/records/2026-11-17-pipeline-baseline.md). It copies pipeline behaviour instead of calling it, has no scorer, and has references for only three single-ingredient cases.
  - Maintenance: until the stage split lands, any change to the request shape, grams rule, USDA query or scaling in `internal/analysis` must also be made in `evals/quick/run.py`, and `evals/quick/dump_snapshot.sh` re-run after any prompt or schema change.
  - The planned harness is not built. In order:
    - Fake-client tests for `decomposeIngredients` (listed under the per-component split below).
    - Split each stage in `service.go` into a core without storage and a wrapper that stores, so evals can call the cores; make model and reasoning effort settable.
    - Case files v4, scorer, then the `usda`, `pass1`, `pass2` and `e2e` evals.
    - Sourced calorie references for composite dishes, and gold rows for `usda-resolver.cases.json`.
    - Open decisions are listed in section 12 of the plan.
- [ ] **Variance and accuracy fixes found by the baseline** *(new, 2026-11-17)*. Composite dishes had a median calorie spread of 11% and a worst case of 68%; pass 2 on identical input produced up to 95%. In order of effect:
  - Pass-2 ingredient weights do not add up to the component: 0.54 to 1.05 of an omelette, 1.2 to 1.4 of roti, dal and biryani. Either state the rule in the prompt or scale ingredients to the component after the call.
  - Pass 2 sometimes keeps a dish whole and sometimes splits it (idli: one ingredient in 3 runs, a recipe in 2, one with 40 g of sesame seeds). Dishes with their own USDA row could be matched directly; see the recipe table in the latency plan.
  - Pass-1 unit weights for countable foods vary (omelette 60 or 100 g, idli 40 or 50 g, paratha 160 or 180 g).
  - The count range of an unstated count is ignored: `PortionDTO.Grams()` multiplies per-unit grams by `value` only, so "1 to 2 slices" is reported as one slice's range.
  - Optional ingredients (oil, sugar, onion, tomato) appear in some runs and not others for the same component.
  - 77 of 414 pass-2 ingredients were `PINCH` and 40 were water: output tokens with no calories.
  - Confirmed and extended by the [golden set baseline, 2026-11-30](evals/records/2026-11-30-golden-baseline.md) (median spread 17%, worst 354%):
    - Pass-2 grams on a single frozen component still spread: idli 58%, coconut chutney 41%, carbonara 34%, sambar and dosa 30%, roti 23% (3 x 40 g gave 359 to 444 kcal).
    - The component's weight does not bound pass 2. Pass 1 returned `BULK` value 1 g (min 200, max 350) for "1 bowl palak paneer"; the total was still 396 kcal because ingredient grams are independent of it.
    - Pass 1 marked an unstated "1 bowl" as `USER_STATED` (275 g) in 2 of 3 runs.
    - Cooked weight matched to a dry branded row: ramyun noodles "cooked", 525 g, matched branded "INSTANT NOODLES" at 478 kcal per 100 g (2,510 kcal); other runs gave 264 and 672 kcal. Branded matches carry no preparation state, so this is the preparation-state trap below, through `BRANDED`.
    - Pass-1 structure varies on some inputs: tacos had 2, 2 and 1 components (guacamole folded in once); the cracked egg in ramyun was its own component in 1 of 3 runs.
    - Not a variance source in this sample: stated modifications (removal 15 to 17%, preparation 16%, partial 19%, addition 6%) and Hinglish or non-Indian input (poha 3%, jollof 7%).
  - Fixes tested in the eval scripts, [2026-12-01](evals/records/2026-12-01-variance-hypotheses.md) (e2e mean spread 44% to 23%, worst 351% to 59% combined). To port to Go, in order, re-running the comparison after each:
    - [ ] Pass-2 prompt rules 4 and 6 from [`evals/quick/prompts/pass2-served.txt`](evals/quick/prompts/pass2-served.txt): grams add up to the component, ingredients in served (cooked) state.
    - [ ] Cooked-state USDA matching: top-k query, skip raw/dry and stateless branded rows for cooked names, same-food check, 0.08 margin. May be replaced by the [USDA reranking plan](../docs/plans/usda-reranking.md); decide after its evaluation.
    - [ ] Rescale pass-2 grams to the component in `utils.go`, skipped outside a 0.25 to 4 factor, factor logged. Not without the prompt change: alone it inflates dry-grain dishes (dosa, poha).
    - [ ] Next to test: name-to-row stability (bacon 898 or 146 kcal/100 g, plantain raw or green fried, idli to oysters) and a rule for optional cooking fat. A per-unit weight table had little effect; not planned.
    - [ ] Accuracy targets from the [accuracy record](evals/records/2026-12-01-accuracy-and-dish-matching.md) (USDA Survey references): oil in vegetable sabzi (+106 to +171%), milk ratio in chai (−52 to −65%), tempering fat in dal (−15 to −37%), taco composition. Direct Survey dish matching by similarity was tested and is not a replacement for pass 2.
    - [ ] USDA vector search misses the nearest base row: the planner uses the shared HNSW index (locally 91% branded rows) at `ef_search` 40 and filters afterwards, so coconut matched ground veal and idli matched oysters ([candidate recall record](evals/records/2026-12-01-usda-candidate-recall.md)). Options, strongest first: make the planner use the partial base index (for example by dropping the shared index if nothing else needs it); an exact scan of the 13,588 base rows; separate branded and base tables (guaranteed separation, but a migration, a loader change and two schemas); a higher `ef_search` or pgvector iterative scans. An exact search is unaffected by non-matching rows, so the problem is only the approximate index. Do not narrow to Foundation rows: only about 363 exist locally, and the cooked forms ("Tomatoes, red, ripe, cooked") are in SR Legacy and Survey. Check the production query plan first (branded rows are fully embedded there).
    - [ ] USDA reranking (idea, 2026-12-01): embedding and lexical shortlist, reranked by Jev; see the [plan](../docs/plans/usda-reranking.md). Evaluated 2026-12-01 ([Jev evals](evals/records/2026-12-01-jev-evals.md)): 74% acceptable rows against 56% today. Open: how rows are shown (branded picks against false "none"), and names with no right row (instant ramen, ramen broth, back bacon).
    - [ ] Jev-centred redesign (in progress, 2026-12-01): one LLM extraction call, one Jev round for every closed decision, code for arithmetic; see the [plan](../docs/plans/jev-centred-pipeline.md). Decided: photos go LLM then Jev; calories stay with the USDA database (no direct Jev estimates). Evidence in the [Jev evals](evals/records/2026-12-01-jev-evals.md): a dish-row flow cut golden spread from 18% to 11% (median) and 41% to 21% (mean). Open: the extraction contract, the gram scale and its bias on pieces, and the dish-row policy for close substitutes.
    - [ ] "Only ate half" is not applied reliably (2026-12-01): pass 1 names the meal "half" but gives the component 375–525 g, a full plate's weight, and pass 2 lists a full breakfast from the component alone. Golden totals ranged from 679 to 2,059 kcal ([Jev evals](evals/records/2026-12-01-jev-evals.md) finding 10).
    - [ ] Median of k (untested): run pass 2 k times and take the median kcal; trades tokens for variance. Measurable offline on the 5-repeat pass-2 runs of 2026-12-01.
- [ ] **Dish catalog (idea, 2026-11-30)**: exact alias lookup of pass-1 components in a reviewed catalog, instead of similarity matching to Survey dishes. Reviewed 2026-11-30: not ready to build; cheaper pass-2 fixes to measure first. Probe evidence, review findings and decisions: [`docs/plans/dish-catalog.md`](../docs/plans/dish-catalog.md).
- [x] **Golden variance set** *(new, 2026-11-30)*: 14 frozen cases in [`evals/cases/golden.cases.json`](evals/cases/golden.cases.json), run by `evals/quick/golden.py`; see [`evals/cases/golden-cases.md`](evals/cases/golden-cases.md). Baseline: [`evals/records/2026-11-30-golden-baseline.md`](evals/records/2026-11-30-golden-baseline.md).
- [~] **Latency Optimization (secondary)**: Production average was 10.96 s (7 days to 2026-11-14). Done: `llm_call` measurement, per-component pass 2, reasoning effort `none` (local five-component meal 24.82 s to 11.03 s). Not yet re-measured in production. Remaining levers: pass-2 recipe table, output-token trim, pass-2 model split. See [`docs/plans/meal-analysis-latency-optimization.md`](../docs/plans/meal-analysis-latency-optimization.md).
  - Decision pending: keep reasoning effort `none`? One run of "4 roti, raita, kaddu sabzi and raita" counted raita twice. The 2026-11-17 baseline ran only at `none` (no failures, pass 1 found every expected component), so a comparison run at the default effort is still needed.
- [x] **Two-Pass LLM Decomposition**: Implemented Pass 1 component decomposition (`decomposeComponents`) and Pass 2 ingredient decomposition (`decomposeIngredients`) using OpenAI Structured Outputs in `internal/analysis/service.go`.
- [x] **USDA Vector Embedding & Cosine Similarity Search**: Implemented batch embedding via Ollama (`embeddinggemma-2`), pgvector cosine similarity search (`1 - (embedding <=> $1::vector)`), and macro hydration in `internal/analysis/service.go` and `internal/analysis/db.go`.
- [x] **Analysis Pipeline Execution & DB Storage**: Asynchronous background pipeline (`go s.runPipeline`) saving Pass 1 components, Pass 2 ingredients, USDA enriched macros, and final meal response in `meal_analysis` table (`internal/analysis/service.go`).
- [x] **Pass 1 & Pass 2 Decomposition Refinements**:
  - Move meal quantity decision from Pass 2 to Pass 1 (`internal/analysis/service.go`).
- [x] **Pipeline Error & Failure Tracking**: Write `"FAILED"` status to the `meal_analysis` table entry when the analysis pipeline fails or panics at any step (using `MarkAnalysisFailed` in deferred cleanup with a separate timeout context).
- [x] **Analysis Status & Polling Endpoint**:
  - Build the meal analysis polling API: registered and implemented `GET /users/meals/analysis/{analysis_id}` (`GetMealAnalysisStatus` in `internal/api/analysis.go` and `GetAnalysisStatusById` in `internal/api/db.go` excluding `image_base64`) to check asynchronous pipeline stages and retrieve progress and final results.
  - [x] **Web Client Migration**: Migrated the web demo (`web/try.html` / `web/try.js`) to use the real backend polling endpoint `GET /users/meals/analysis/{analysis_id}` and `POST /users/meals/analysis`, added CORS middleware (`backend/internal/middleware/cors.go`) with preflight `OPTIONS` handling in `internal/middleware/auth.go`, integrated anonymous Firebase authentication with auto user registration, and implemented seamless fallback to high-fidelity preset simulation when offline.
- [~] **Clarification Questions Workflow**:
  - Implement `generateClarification()`: generate atomic option or numeric questions when ingredients, preparation states, or portions have high uncertainty.
  - Implement `sendClarification()` and answer submission route (`POST /users/meals/analysis/{analysis_id}/answers`).
  - Persist questions and answers (`clarification_questions`, `clarification_response`) in `meal_analysis` and resume the pipeline from an interpretation snapshot without re-running LLM decomposition.
  - *Status: `generateClarification()` is implemented (two-tier quantity questions, components first, see [the pipeline doc](docs/meal-analysis-pipeline.md)) and persisted to `generated_clarification`; the answers route and snapshot resume are pending.*
  - Deferred design from the per-component split (not built):
    - Separate question types for component quantity: one for `BULK` portions (grams, slider or numeric input) and one for `EXACT` portions (count, possibly per-unit grams). Both currently use `QUANTITY` with Small/Medium/Large. They are split because the client UI differs, not the trigger.
    - Payload fields the client needs to render those inputs: `component_id`, `min_value`, `value`, `max_value` and `unit` ("g" or "piece") on `Clarification`.
    - Ingredient questions should carry `component_id` and `ingredient_id`; today `Clarification.Id` is only the list index.
    - A component answer must rescale the component portion and all of its ingredients.
- [~] **Pass-2 Per-Component Split: remaining validation**:
  - Fake-client tests for `decomposeIngredients` (an `httptest.Server` behind the OpenAI client): n components give n calls merged in component order; one failed call fails the analysis and records its `llm_call` row; a parse error fails; an empty ingredient list merges as empty; ids are assigned correctly.
  - [x] Live comparison run on the three baseline meals, 2026-11-17 (one run each, local): the 5-component meal's pass-2 wall time fell from 12.07 s to 6.97 s and e2e from 24.82 s to 19.10 s; the two single-component meals were unchanged (guava 2.80 s to 2.82 s, parantha 5.49 s to 5.87 s). Pass-2 output tokens for the large meal rose from 1,415 to 1,883 and prompt tokens from 1,216 to 4,388. The slowest call (aloo sabzi, 701 output tokens) sets the wall time; 6 of the meal's 15 ingredients are `PINCH` seasonings that add tokens and no calories. Full record: [evals/records/2026-11-17-pass2-per-component-split.md](evals/records/2026-11-17-pass2-per-component-split.md).
  - Error text for a failed pass-2 model call does not name the component (the `llm_call` row has `component_id`; only the portion-validation error names it).
- [ ] **LLM Nutrition Fallback (`MODEL_INFERRED`)**:
  - When USDA vector cosine similarity falls below threshold or an ingredient is not present in the USDA reference database, trigger a bounded LLM macro fallback rather than failing the entire pipeline.
  - *Status: not started; there is still no similarity threshold. Evidence from the 2026-11-17 baseline: all 9 names scoring under 0.80 were wrong or substitute matches, and no exact match scored under 0.80, so a floor near 0.80 is a usable trigger. Two wrong matches scored 0.832, so it will not catch everything.*
- [~] **Preparation State Filtering & Portion Scaling**:
  - Implement preparation state filtering (raw vs. cooked) in USDA search to avoid caloric errors (e.g. raw rice vs. cooked rice).
  - Port portion scaling algorithms (bulk, exact unit grams, pinch) to calculate ingredient-level and meal-level macros.
  - *Status: portion scaling (bulk, exact unit grams, pinch) is implemented in `PortionDTO.Grams()` with ingredient- and meal-level macros; preparation state filtering in USDA search is pending. Seen in the 2026-11-30 golden baseline: ramyun noodles described as cooked (525 g) matched the dry branded "INSTANT NOODLES" row, 2,510 kcal for the noodles. Seen in the 2026-11-17 baseline: "Potatoes, flesh and skin, cooked" matched the raw row, and one idli run named "Rice, white, raw" (370 kcal per 100 g against 130 cooked).*
- [~] **Ingredient Match & Portion Accuracy (case: "4 roti with dal" -> 664-841 kcal vs realistic ~550-660)**:
  - Diagnosis from analysis `e468e798`: (1) canonical "Wheat flour, whole grain" matched "Flour, oat, whole grain" (fdc 2261421, 386 kcal/100g, similarity 0.878) over "Wheat flour, whole-grain" (fdc 168893, 340 kcal/100g) because top-1 cosine search has no threshold or alias guard for commodity confusion (oat vs wheat); (2) pass-2 flour portion of 130-160g for 4 rotis (~36g/roti) vs typical 25-30g atta per roti; (3) meal min/max macros stack per-ingredient worst cases, widening the presented range.
  - Levers: similarity threshold or alias mapping for near-name commodity confusion, and pass-2 portion guidance for flour-based flatbreads (atta grams per roti).
  - Rows without an energy value can be matched and then count as 0 kcal. Seen 2026-11-17: "Oil, vegetable, sunflower" matched Foundation "Oil, sunflower" (fdc 1750349), losing about 44 kcal. 25 of the 43 such non-branded rows are now completed by the USDA migration from the SR Legacy record of the same food. 18 remain without energy (17 dry-bean records at 0% moisture, and pawpaw), and `searchUsda` still does not filter on `kcal_present`.
  - *Status, 2026-11-17 baseline:* the oat-flour confusion did not recur (33 of 33 whole-wheat flour names matched a whole-wheat row), no name matched a row without energy, and "4 roti with dal" gave 652 to 785 kcal. New wrong matches: "Coconut, meat, raw" matched "Veal, ground, raw" and "Coconut, meat, fresh, grated" matched "Pork, fresh, ground, cooked" (354 kcal per 100 g expected; "Nuts, coconut meat, raw" exists); idli names matched "Black beans and white rice" although a Survey row "Idli" exists; "Mustard seed" matched the condiment.
  - The correction of the 25 rows is applied locally only. Production needs `cmd/usda migrate` run against it (section 10).
- [~] **Analysis Feedback & Confirmation**:
  - Add analysis feedback endpoint (`POST /users/meals/analysis/{analysis_id}/feedback`) to record user rating signal (`UP`/`DOWN`).
  - Add meal confirmation endpoint (`POST /users/meals/analysis/{analysis_id}/confirm-log`) linking the analysis result to the logged meal.
  - *Status: feedback endpoint is live with `UpdateAnalysisFeedback` persistence; the confirm-log endpoint is pending.*
- [ ] **Progress Streaming (NDJSON / SSE)**:
  - Add real-time event streaming (`STARTED`, `PROGRESS`, `NEEDS_INPUT`, `COMPLETE`, `ERROR`) to provide progressive UI feedback during meal analysis.
- [ ] **Pipeline idempotency** *(new)*: `runPipeline` cannot be safely re-run for the same analysis id (`TODO` at `internal/analysis/service.go:64`).
- Removed from scope:
  - ~~Importing the Indian Nutrient Databank (INDB) or IFCT~~. Decided 2026-11-16: USDA stays the only source.
  - ~~Pass-2 recipe cache keyed by canonical name~~. Replaced by the fixed recipe table (L3 in the latency plan); name similarity cannot separate right from wrong matches.
  - ~~Prompt-caching fix~~. Closed: both prompts are under the provider's cache floor.
  - ~~Per-user meal memory from corrections~~. The correction and confirmation flows it needs do not exist.
  - ~~Versioned migration runner (`golang-migrate`)~~. Deliberate non-goal: application migrations re-run on every start and stay repeatable (section 11).
- [x] ~~**LangGraph StateGraph Engine**~~: *(Not Applicable)* Native Go sequential stages (`decomposeComponents` -> `decomposeIngredients` -> `enrichUsdaMacro` -> `prepareFinalResponse`) with goroutines, context cancellation, and OpenTelemetry spans replace JavaScript LangGraph.

---

## 4. Daily AI Nutrition Summaries

- [ ] **Nutritional Statistics Calculation Engine**:
  - Port 7-day rolling window statistics engine in user's timezone: daily average calories, top 3 foods consumed, macro balance score (0–100), and calorie trend (`UP`, `DOWN`, `STEADY`, `UNSPECIFIED`).
  - Enforce eligibility criteria (at least 2 meals logged yesterday or 3 in the last 4 days).
- [ ] **Daily AI Summary Generation Endpoint**:
  - Implement `POST /users/ai-summary/generate` (or `/api/v1/food/ai-summary/generate`) backed by database advisory / row locking for idempotent daily summary generation.
  - Multi-locale AI coaching prose generation (supporting requested user locale with English fallback).
  - Attempt limits (e.g. max 3 attempts per day) and cooldown timers on failed generations.
- [ ] **Database Migration**:
  - Create migration for `ai_summaries` table in `backend/migrations/calorify/`.

---

## 5. Meal Analysis Tips Service

- [ ] **Localized Meal Analysis Tips**:
  - Implement `GET /meal-analysis-tips` (or `/api/v1/food/meal-analysis-tips`) to serve localized rotating tips for analysis loading screens from JSON config (`meal_analysis_tips.json`), supporting uniform random subset sampling via optional `count` query parameter.
  - *Status: `data/meal_analysis_tips.json` exists; nothing reads it and there is no route.*

---

## 6. Notifications & FCM Device Management

- [ ] **FCM Device Token Endpoint**:
  - Register and implement `POST /users/fcm-token` handler using `api.UpdateFcmTokenRequest` proto to register/update device tokens and device types.
  - *Status: the proto exists (`protos/server/notifications.proto`); there is no route or table.*
  - Create database migration and table for storing user device tokens.
- [ ] **Async Analysis Completion Push Notifications**:
  - Dispatch Firebase Cloud Messaging (FCM) notifications to the user device when background meal analysis completes or requires clarification input.
- [ ] **Push Banner CLI Script**:
  - Port `push-banner` CLI utility to Go for publishing app banners/announcements to Firestore (`app_config/banners`).

---

## 7. Image Processing & Object Storage Architecture

- [ ] **Static WebP Validation**:
  - Add binary WebP validator (verifies RIFF/WEBP header, VP8/VP8L chunks, max dimensions <= 4096px, max pixels <= 16M, and blocks animated frames).
  - *Status: only a 500 KiB size check exists (`validateInput`); the content is not inspected and is sent to the model as `image/webp`.*
- [ ] **Object Storage Integration (Oracle Cloud / S3-compatible)**:
  - Add dedicated image upload endpoint and offload image binaries to object storage with Pre-Authenticated Requests (PAR) / signed URLs instead of storing large base64 strings in PostgreSQL.
  - *Status: images are still stored as base64 in `meal_analysis.image_base64` and served to the dashboard from there.*

---

## 8. Health, Readiness & Resilience

- [x] **Basic Database Ping Probe**: `GET /ready` pings the primary database pool (`a.DB`).
- [ ] **Liveness Probe**:
  - Add dedicated `GET /health` endpoint returning `{ "status": "ok" }`.
- [~] **Comprehensive Readiness Probe**:
  - Enhance `GET /ready` to check application DB pool (`a.DB`), USDA DB pool (`a.Analysis.UsdaDB`), and verify that the active USDA dataset version is materialized and loaded.
  - *Status: `GET /ready` pings the application database only.*
- [ ] **Rate Limiting Middleware**:
  - Implement rate limiting middleware (fixed or sliding window) per user and per IP for meal analysis requests and image uploads.
- [ ] **Circuit Breaker**:
  - Implement circuit breaker for external AI provider APIs (OpenAI, Ollama) with half-open trial probes and cooldowns to prevent cascading timeouts.
- [~] **USDA Query Concurrency Limiter**:
  - Add bounded semaphore/limiter to prevent vector search queries from exhausting USDA database connections under burst loads.
  - *Status: a per-analysis bound exists (`errgroup.SetLimit(10)` in `enrichUsdaMacro`); a global limiter for burst loads is pending.*

---

## 9. Observability, Metrics & Dashboards

- [x] **OpenTelemetry Distributed Tracing**: Implemented OTLP HTTP trace exporter in `internal/telemetry/telemetry.go` and instrumented the meal analysis pipeline with trace spans.
- [x] ~~**LangSmith Tracing Integration**~~: *(Not Applicable)* Tracing is standardized natively via OpenTelemetry rather than third-party LangSmith SDK.
- [x] **Per-call LLM metrics** *(new)*: `llm_call` records tokens (prompt, cached, completion, reasoning), duration, reasoning effort, finish reason, response model and service tier for every model call, and the dashboard shows them.
- [ ] **Prometheus Metrics Endpoint**:
  - Expose `GET /metrics` with Prometheus metrics for HTTP request counts/durations, upstream AI latency/errors, USDA search timings, and database connection pool statistics.
- [~] **Durable Analysis Session Inspector**:
  - Port `/analysis-history` operator web UI (protected by basic auth) to inspect stored sessions, pipeline stage details, image previews, and user feedback.
  - *Status: web UI (`GET /analysis-history`) and JSON endpoint (`GET /internal/analysis-history`) are live with stage timings, failure reasons, input image view and per-call `llm_call` details; both routes are public (no basic auth), and feedback display is pending.*
- [~] **Dashboards**:
  - Pretty and comprehensive dashboards for checking analytics for meal analysis, traffic volume, analytics and telemetry.
  - *Status: the analysis-history dashboard (session analytics, status mix, step durations) is live; traffic-volume and telemetry dashboards are pending.*

---

## 10. USDA Ingestion, Normalization & Evaluation Tooling

- [x] **USDA Raw Dataset Streaming Ingestion**: Implemented in `cmd/usda` (`ingest`) to stream Foundation, SR Legacy, Survey (FNDDS), and Branded foods from zip archives into `usda_foods`.
- [x] **USDA Embedding Generation CLI**: Implemented in `cmd/usda` (`embed`, `embed --force`) to generate 768-dim embeddings using Ollama (`embeddinggemma-2`).
- [x] **USDA tool rework** *(new, 2026-11-17)*: `cmd/usda` has `status`, `setup`, `migrate`, `ingest` and `embed`; every command is safe to re-run, nothing is deleted except by the confirmed `--expunge` flag on `ingest`/`setup`, and embeddings survive re-ingestion. The migration completes 25 rows published without an energy value. See [docs/usda-database.md](docs/usda-database.md).
- [ ] **Apply USDA corrections in production** *(new)*: the production image does not contain the tool, so the 25-row correction reaches production only when `cmd/usda migrate` is run against that database from a checkout.
- [ ] **18 rows still without an energy value** *(new)*: 17 dry-bean records at 0% moisture, and pawpaw. Either correct them or exclude rows with `kcal_present = false` from `searchUsda`.
- [ ] **Unused fallback table** *(new)*: `usda_resolver_fallback_foods` is created by the migration and read by no code. Decided 2026-11-17: drop it, together with `usda_dataset_version` (replaced by a per-row source-release column on `usda_foods`).
- [ ] **Survey recipe table** *(new, 2026-11-17)*: store the `inputFoods` of Survey dishes so a matched dish can be expanded into its ingredients, and later queried in reverse. Design and open points: [USDA Survey Recipes plan](../docs/plans/usda-survey-recipes.md). Next: the DDL.
- [x] ~~**USDA Batch LLM Normalization (`-normalize -populate_missing`)**~~: *(Not Applicable)* Superseded by dense vector search via EmbeddingGemma-2 & pgvector (Stage 3 architecture), avoiding cost-prohibitive offline batch LLM normalization.
- [~] **USDA Retrieval Benchmark / Eval Harness**:
  - Benchmark top-1 retrieval against labelled ingredient names.
  - *Status: planned as the `usda` eval of `cmd/meal_eval`, including gold labels for `evals/cases/usda-resolver.cases.json`; see the [Meal-Analysis Evals plan](../docs/plans/meal-analysis-evals.md). A first unlabelled pass ran on 2026-11-17 (`evals/quick/run.py usda`): 147 names produced by pass 2 were resolved and read by hand, and 44 of the 115 resolver groups resolved every term to the same row. Gold labels and the harness are not built.*
- [ ] **Local Meal Analysis CLI**:
  - Implement an interactive CLI for developer testing of image and text analysis without running the HTTP server.
  - *Status: the planned `e2e` eval runs the pipeline stages without the HTTP server or application database; a single-input mode of that command would cover this. `evals/quick/run.py` already replays the stages without the server, but from copies of the pipeline code and for a fixed case file.*

---

## 11. Database Migrations & Tooling

- [x] **Core Application Schema Migration**: `migrations/calorify/000001_create_user_profile.sql` created for `users`, `health_data`, `meals`, and `meal_analysis`.
- [x] **USDA Schema Migration**: `migrations/usda/000001_create_usda_tables.sql` created for `usda_foods` with `vector(768)` & HNSW index, `usda_dataset_version`, and fallback tables. It also completes 25 rows published without an energy value (see [docs/usda-database.md](docs/usda-database.md)).
- [x] **Migration Runner**: Application migrations run on every server start (`database.MigrateCalorify` executes every file in `migrations/calorify/`, so each statement must be repeatable). USDA migrations are applied by `cmd/usda migrate`. A versioned runner (`golang-migrate`) is a deliberate non-goal for now.
- [ ] **Pending Migrations**:
  - Migration for `ai_summaries` table.
  - Migration for `user_fcm_tokens` table.
  - Migration for clarification response/snapshot columns in `meal_analysis` (if needed for replay).
  - *Status: `generated_clarification`, `generated_clarification_at`, and `failure_reason` columns already exist in `000001_create_user_profile.sql`; the three items above remain open.*

---

## 12. API Routing & Architecture

- [x] **User Details & Health Data Endpoints**: Implemented `GET /users`, `PUT /users`, `GET /users/health-data`, and `POST /users/health-data` in `internal/api/user.go` and `internal/api/db.go`.
- [x] **Meal Analysis Intake Endpoint**: Implemented `POST /users/meals/analysis` in `internal/api/analysis.go`.
- [x] ~~**Legacy Fastify Route Patterns (`/api/v1/...`, `/api/v3/...`)**~~: *(Not Applicable)* The Go backend replaces legacy REST routes with a cleaner protobuf-based API surface defined in `protos/`.


---

## 13. Completed ad-hoc items

- [x] check failed analsyis case "4 roti, rice, daal". hunch - water was not matched in usda db. Checked: the failure was `failed to iterate usda rows: timeout` (USDA query timeout, not a water miss; water matches at similarity 0.93), addressed by the HNSW index + concurrent query work.
- [x] follows up from previous, add error column to analysis table (`failure_reason`, written by `MarkAnalysisFailed`, surfaced in the dashboard)
- [x] add i18n display name to components and ingredients and use them for display ([lc] name fields with English `canonical_name` for USDA matching)
- [x] word limits on food quantity and selection of meal type (breakfast,lunch,dinner etc) (schema max-char rules + `selectMealTypeByTimezone`)
- [x] save request meta info (locale, country code, timezone, captured timestamp as local_captured_at) in meal_analysis table, populated in analysis pipeline, and propagated to analysis-history (SELECT, proto, template)
