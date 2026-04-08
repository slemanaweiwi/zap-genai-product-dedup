# GenAI Exploration Task - Product Deduplication

This project solves the assignment:

- unify duplicate products with inconsistent multilingual naming
- ensure the lowest valid price is shown to the customer

## Problem and Approach

Product catalogs often contain the same item written in different ways, for example:

- `Samsung S23`
- `Samsung Galaxy S23`
- `סמסונג גלקסי S23`

The solution is a precision-first hybrid pipeline:

1. **Normalize text** (Hebrew tokens to English, cleanup, standardization).
2. **Extract attributes** (brand, model number, storage, variant tier such as `ultra`/`pro`/`fe`).
3. **Generate candidates** using blocking + fuzzy similarity (RapidFuzz).
4. **Verify pairs** with deterministic guardrails; optional AI confirmation for accepted pairs.
5. **Cluster duplicates** with Union-Find.
6. **Aggregate prices** and select `min_price` per cluster.

## Flow

```mermaid
flowchart TD
    inputCsv["Input CSV"] --> normalizeStep["Normalize names"]
    normalizeStep --> attrsStep["Extract attributes"]
    attrsStep --> candidatesStep["Generate candidate pairs"]
    candidatesStep --> rulesStep["Rule verification"]
    rulesStep -->| "pass" | aiCheck["Optional AI check"]
    rulesStep -->| "fail" | rejectStep["Reject pair"]
    aiCheck -->| "same product" | clusterStep["Union-Find clustering"]
    aiCheck -->| "different product" | rejectStep
    clusterStep --> aggregateStep["Compute min price per cluster"]
    aggregateStep --> outputCsv["output/deduped_products.csv"]
```

## Why this is safe for e-commerce

- Precision-first logic reduces false merges.
- Different variants stay separate (`128GB` vs `256GB`, `S23` vs `S23 Ultra`, `S23` vs `S23 FE`).
- Lowest price is computed only inside validated clusters.

## Project Structure

- `src/normalize.py` - normalization and attribute extraction
- `src/match_candidates.py` - candidate generation
- `src/verify_pairs.py` - rule checks + optional AI verification
- `src/cluster.py` - union-find clustering
- `src/aggregate.py` - canonical name + min price aggregation
- `src/main.py` - end-to-end runner
- `tests/` - unit and integration tests

## Input and Output

### Input CSV

Required columns:

- `id`
- `product_name`
- `price`

Optional metadata columns: `merchant`, `url`, `sku`.

Example files:

- `data/input_products.csv` (base sample)
- `data/edge_cases_products.csv` (edge-case sample)

### Output CSV

Use one canonical output file:

- `output/deduped_products.csv`

Columns:

- `cluster_id`
- `canonical_product_name`
- `offer_count`
- `min_price`
- `source_ids`

## Run

```bash
pip install -r requirements.txt
python src/main.py --input data/input_products.csv --output output/deduped_products.csv
```

`output/deduped_products.csv` is overwritten on each run.

## AI Support (Optional)

This project can use AI to help in ambiguous matches, but it does not require an API key to work.

- **No API key:** pipeline runs fully with deterministic rules only.
- **API key present:** `llm_verify` can call OpenAI (`OPENAI_API_KEY`, optional `OPENAI_MODEL`).

Using `.env`:

1. Copy `.env.example` to `.env`.
2. Add `OPENAI_API_KEY=...`.
3. Run the pipeline normally.

If you do not have a key, nothing breaks. The code keeps working in non-AI mode.

## Tests

Run:

```bash
python -m pytest tests -v
```

What the tests validate:

- **Normalization tests**: Hebrew/English cleanup and attribute extraction.
- **Rule tests**: prevents wrong merges (storage mismatch, Ultra/FE/Pro differences).
- **Clustering tests**: Union-Find component behavior.
- **Integration tests**: end-to-end run verifies final cluster count and min-price correctness.

All tests run without any API key. AI-related tests use mocks so they stay deterministic.

## Security Note

Never commit API keys or paste them in chat/logs. Use local environment variables or `.env` only.
