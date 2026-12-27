# Reproducible answer queries

This folder contains SQLite implementations of all 12 questions:

- `00_setup.sql` creates cleaned-order, refund, and label views.
- `q01.sql` through `q12.sql` contain one question each.
- `run_sql_answers.py` loads the CSV source files into SQLite, creates the
  views, executes every question, and writes `outputs/sql_answers.json`.

Run it from the repository root:

```bash
python queries/run_sql_answers.py
```

The canonical Python implementation is `analysis/answers.py`. It writes
`outputs/answers.json` and `outputs/answers.csv`. The SQL and Python outputs
should be reconciled before publication; the checked SQL runner currently
matches Q1–Q12 for the key figures, including Q6 after night-store allocation.
