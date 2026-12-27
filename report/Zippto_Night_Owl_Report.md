# Zippto Night Owl — Data Analysis Report

## Executive summary

After cleaning, the dataset contains 316,981 delivered orders across 16 weeks.
Since launch, night orders account for 16.89% of orders. Night orders have a
lower average GMV (₹475.08) than day orders (₹575.30), but higher on-time
performance (80.31% versus 66.58%). Night delivery is contribution-negative
under the supplied cost assumptions (approximately -₹21.52 per night order),
while day delivery contributes approximately ₹97.17 per order. Hyderabad has
the lowest night contribution at approximately -₹52.14 per night order.

The supplied experiment shows 0.7467 night orders per assigned free-delivery
user versus 0.6501 for control, a 14.85% lift.

## 12 business answers

| Question | Answer |
|---|---|
| Q1 Delivered orders, all 16 weeks | 316,981 |
| Q2 Net GMV by city since launch | Bengaluru ₹32.112m (rank 1); Mumbai ₹29.153m (rank 2); Gurugram ₹17.009m (rank 3); Hyderabad ₹16.809m (rank 4) |
| Q3 Night share since launch | 16.89% |
| Q4 Average GMV | Night ₹475.08; day ₹575.30 |
| Q5 On-time | Night 80.31%; day 66.58% |
| Q6 Contribution margin per order | Night approximately -₹21.52; day approximately ₹97.17 |
| Q7 Lowest night contribution city | Hyderabad, approximately -₹52.14 per night order |
| Q8 Night repeat rate | 85.72% |
| Q9 Refund rate | Night 3.76%; day 1.68% |
| Q10 Duplicate rows removed | 3,702 |
| Q11 Raw rows stamped UTC | 102,224 |
| Q12 Experiment | Free delivery 0.7467; control 0.6501 night orders per assigned user; 14.85% lift |

## Methodology

- The cleaned delivered base excludes test rows and repeated `order_id` rows,
  keeps `DELIVERED` status, and canonicalizes city spellings.
- UTC timestamps ending in `Z` are converted to IST; naive app timestamps are
  treated as IST.
- Night is 00:00–03:59 IST. Since launch is 28 September 2026 00:00 IST.
- Refund GMV is negative in the source. Net GMV equals delivered GMV plus
  refund GMV.
- Contribution net revenue follows the supplied cost sheet:
  `22% × (GMV - discount) + delivery fee`. Rider cost is looked up by order
  hour and packaging cost is ₹7 per order.
- Night store cost is ₹2,300 per night-enabled store-night since launch.
  Store-nights are included even when there are no orders, and cost is
  allocated across night orders. Q7 uses the city's night-enabled store-nights
  allocated across that city's night orders.
- Refund rate is absolute negative refund GMV divided by delivered GMV.
- Q12 uses all assigned users as denominator, including users with zero
  cleaned night orders.

## CFO memo

**To:** CFO / Leadership

**Subject:** Night delivery economics

Night delivery is growing enough to matter (16.89% of post-launch orders),
but the current supplied-cost model does not support its unit economics:
night orders have approximately -₹21.52 contribution per order versus ₹97.17
for day orders. The night-store allocation is the dominant strategic issue;
Hyderabad is the weakest city at approximately -₹52.14 per night order.

Before scaling night operations, investigate store-level utilization and
confirm the treatment of refunds and store-nights with no orders. Test targeted
service-fee, basket-size, or rider-routing changes and restrict expansion in
markets where store-night costs remain above incremental revenue. Continue the
free-delivery experiment, but read the 14.85% observed lift as descriptive
until statistical uncertainty and sample assignment validity are assessed.

## Reconciliation

The canonical answer-generation code is `analysis/answers.py`.
Generated machine-readable outputs are `outputs/answers.json` and
`outputs/answers.csv`. Source cleaning is implemented in
`analysis/prepare.py` and `analysis/clean.py`.
