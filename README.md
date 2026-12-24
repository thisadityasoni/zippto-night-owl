# Zippto Night Owl dataset (v1.1)

India AI Open, Round 2, Data Analyst (Build).

The files you were given are unchanged and live in `data/raw/`:

- `orders.csv`: about 340,000 raw order rows over 16 weeks (from 3 August 2026), with promo codes, delivery fees, promised and delivered minutes, refunds (negative rows, status REFUNDED) and real-world mess: duplicates, city spellings, UTC and IST timestamps mixed (`source_system`), test orders.
- `customers.csv`, `stores.csv`, `riders.csv`: dimensions.
- `experiment_assignment.csv`: each customer's group (`free_delivery` or `control`) for the night free-delivery experiment.
- `cost_sheet.json`, `cost_rider_by_hour.csv`: margin, packaging, night store and rider costs.

The 12 business questions are in `docs/questions.md`.

## Layout

```
data/raw/     files as provided, never edited
analysis/     code that reads those files
notebooks/    walkthroughs that call the code
docs/         the question brief
outputs/      counts and later answer tables
```

`analysis/prepare.py` labels each raw order. It does not drop rows and does not answer the 12 questions. The counts from that pass are in `outputs/step1_profile.json`.

`analysis/clean.py` builds the cleaned delivered-orders table: test orders and duplicate rows are dropped, only DELIVERED orders are kept, and city/timestamp labels come from step 1. It answers Q1, Q10 and Q11; counts are in `outputs/step2_clean.json` (316,981 delivered orders, 3,702 duplicate rows removed, 102,224 raw rows stamped UTC).

Run from the repo root:

```bash
python -m analysis.prepare
python -m analysis.clean
```
