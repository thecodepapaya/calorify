# USDA Candidate Recall, 2026-12-01

Evidence for the [USDA reranking plan](../../../docs/plans/usda-reranking.md). A reranker can only choose among the rows it is given, so two questions come first:

1. For names the pipeline matched wrongly, is the right row among the top candidates from embedding or trigram search?
2. Does the current vector search return the nearest row at all?

Script: [`quick/rerank_probe.py`](../quick/rerank_probe.py). No model calls; Ollama (`embeddinggemma-2`) and the local USDA database. Results: [`quick/runs/2026-12-01-rerank-recall/`](../quick/runs/2026-12-01-rerank-recall/) (`results.json` for recall, `index.json` for the search check).

## Method

| Item | Value |
|---|---|
| Names | 13 from the golden runs whose match was wrong or that an eval variant broke, as the pipeline wrote them. Acceptable rows labelled by hand |
| Embedding candidates | Top 50 non-branded rows by cosine distance, with `hnsw.ef_search = 200` (wider than the pipeline's default) |
| Trigram candidates | Top 50 non-branded rows by `similarity(normalized_name, query)` with threshold 0.15 |
| Shortlist | Union of the top 15 from each, as a reranker would see it |
| Search check | Every distinct name in five golden run folders (428 names, 2,664 uses): the pipeline's pick with its query as written against an exact scan |

## Results

| Name | Pipeline matched | Embedding rank | Trigram rank | In shortlist |
|---|---|---|---|---|
| Idli, steamed | Oysters, steamed | 1 | 2 | yes |
| Idli, rice and black gram, steamed | Black beans and white rice (dish method) | 1 | over 50 | yes |
| Roti, whole wheat, cooked | Whole wheat cereal, cooked (dish method) | 18 | over 50 | no |
| Coconut, meat, raw | Veal, ground, raw | 1 | 1 | yes |
| Pork, bacon, back, cooked, pan-fried | Pork, bacon, rendered fat, cooked | 2 | 2 | yes |
| Plantains, ripe, cooked | Plantains, ripe, raw | 3 | 2 | yes |
| Plantains, ripe, fried | Plantains, green, fried | 4 | 5 | yes |
| Noodles, instant, spicy, cooked | INSTANT NOODLES (branded, dry) | 44 | over 50 | no |
| Pasta, dry, cooked | Pasta, dry, unenriched | 2 | 1 | yes |
| Milk, whole, fluid | Milk, buttermilk, fluid, whole | 2 | 2 | yes |
| Cheese, American, pasteurized process, slice | Cheese, pasteurized process, American, low fat | 2 | 6 | yes |
| Wheat flour, whole grain | Flour, oat, whole grain | 2 | 2 | yes |
| Ginger, cooked | Ginger root, raw (right; the H3 variant moved it to pickled) | 1 | 34 | yes |

Top 15: embedding 11/13, trigram 9/13, shortlist 11/13. Shortlists held 17 to 26 rows.

Search check: 27 of 428 names (152 of 2,664 uses) get a different row from the pipeline's search than from an exact scan. 21 are duplicates with the same description and kcal within a few percent. The 6 that matter:

| Name | Uses | Pipeline's search (kcal/100 g) | Exact scan (kcal/100 g) | Exact is |
|---|---|---|---|---|
| Coconut, meat, raw | 10 | Veal, ground, raw (197) | Nuts, coconut meat, raw (354) | Right |
| Coconut, meat, fresh, grated | 4 | Pork, fresh, ground, cooked (297) | Coconut, fresh (354) | Right |
| Idli, steamed | 1 | Oysters, steamed (65) | Idli (128) | Right |
| Rice, flakes, cooked | 1 | Rice noodles, cooked (107) | Rice, cooked, NFS (129) | Closer |
| Mustard seed, whole, dried | 2 | Spices, mustard seed, ground (508) | Seeds, sesame seeds, whole, dried (573) | Wrong |
| Sambar powder | 1 | Spices, curry powder (325) | Sambar, vegetable stew (86) | Wrong |

## Findings

1. **The right row is usually already in the embedding candidates.** For 11 of 13 wrongly matched names it is in the top 15, and for 9 of those in the top 4. A reranker over about 20 rows could fix most known wrong rows, provided it chooses well. Bacon, plantain, milk, cheese, pasta and flour are all rank 2 to 4 behind a plausible-looking wrong row.
2. **Some wrong rows are search misses, not embedding misses.** The planner serves the non-branded query from the shared HNSW index (`usda_foods_embedding_hnsw_idx`, every embedded row) at pgvector's default `hnsw.ef_search` of 40, then drops branded rows. Locally 91% of embedded rows are branded, so the nearest non-branded row is often never reached: coconut became ground veal or pork, and idli became oysters. Production embeds all branded rows, so the effect may be larger there; its query plan has not been checked. The partial non-branded index (`usda_foods_base_embedding_hnsw_idx`) exists but was not chosen.
3. **An exact search alone is not a fix.** It corrects 4 names and makes 2 worse, because the true nearest neighbour is sometimes wrong (mustard seed to sesame seeds). It belongs in candidate generation, not as the final pick.
4. **Whole-string trigram adds nothing here.** It found no right row that embeddings missed. The two misses need a different query string, not a different method:
   - Word similarity on the dish's head word (`'roti' <% normalized_name`) finds "Bread, chappatti or roti" at 1.00. Full text with every word ranks pasta and cereal first.
   - Full text on "ramen" finds "Soup, ramen noodles, water added". Pass 1 wrote "Noodles, instant, spicy, cooked" and the user wrote "Shin Ramyun", so neither string contains "ramen".

## Limits

- 13 names, labelled by hand. The bacon label (back bacon as Canadian or cured bacon) and the ramyun label (noodles as the prepared soup) are judgement calls.
- Local database only. Branded rows are only partly embedded here on purpose (138,560 of 455,458), so branded results and the size of the search misses differ in production.
- `normalized_name` and the trigram and full-text indexes come from the TS-era lexical matcher; the Go pipeline does not query them.
