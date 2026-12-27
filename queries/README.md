# Reproducible answer queries

The canonical reproducible implementation for all 12 questions is
`analysis/answers.py`. Run it from the repository root:

```bash
python -m analysis.answers
```

It writes:

- `outputs/answers.json`
- `outputs/answers.csv`

The implementation should be used for reconciliation rather than copying
numbers manually. It applies the same labels and cleaning rules as
`analysis.prepare`, `analysis.clean`, and the dashboard.

## Question-to-code map

| Questions | Implementation area |
|---|---|
| Q1, Q10, Q11 | Cleaning and raw-row summaries |
| Q2 | Delivered GMV plus negative refund GMV by canonical city |
| Q3 | Night delivered-order share since launch |
| Q4 | Delivered GMV mean by night/day |
| Q5 | Delivered on-time mean by night/day |
| Q6, Q7 | Net revenue, rider, packaging and allocated night-store cost |
| Q8 | Customers with at least one night order; repeat proportion |
| Q9 | Absolute refund GMV divided by delivered GMV |
| Q12 | Assigned-user experiment denominator and night-order lift |

SQL is not a project dependency. If a BI tool or final submission requires SQL,
translate the documented formulas above into SQL against the cleaned base and
refund tables; the Python output should remain the reconciliation source until
the SQL variants are also executed and checked.
