# Zippto Night Owl dataset (v1.1)

India AI Open, Round 2, Data Analyst (Build).

- `orders.csv`: about 340,000 raw order rows over 16 weeks (from 3 August 2026), with promo codes, delivery fees, promised and delivered minutes, refunds (negative rows, status REFUNDED) and real-world mess: duplicates, city spellings, UTC and IST timestamps mixed (`source_system`), test orders.
- `customers.csv`, `stores.csv`, `riders.csv`: dimensions.
- `experiment_assignment.csv`: each customer's group (`free_delivery` or `control`) for the night free-delivery experiment.
- `cost_sheet.json`, `cost_rider_by_hour.csv`: margin, packaging, night store and rider costs.
- `questions.md`: the 12 business questions and the definitions to use.

v1.1 adds `questions.md` and this README. The data files are unchanged from v1.

## Layout

- `analysis/definitions.py`: night window, launch timestamp, city spellings.
- `analysis/prepare.py`: loads `orders.csv` and labels each raw row. It does not drop rows and does not answer the 12 questions.
- `outputs/step1_profile.json`: counts from that labeling step.
- `main.ipynb`: runs the labeling step and shows the profile.

Run it from the repo root:

```bash
python -m analysis.prepare
```
