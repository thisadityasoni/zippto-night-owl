# Zippto Night Owl

Data analysis project for the India AI Open, Round 2 – Data Analyst (Build).

The project analyzes 16 weeks of Zippto order data, including cleaning
irregular timestamps and city spellings, delivered-order de-duplication,
night/day behavior, refunds, contribution measures, and a night free-delivery
experiment. The 12 required business questions are listed in
[`docs/questions.md`](docs/questions.md).

## Repository contents

```text
data/raw/       Source files provided for the project
analysis/       Data preparation and cleaning code
dashboard/      Streamlit dashboard
notebooks/      Data walkthrough notebooks
docs/           Project question brief
outputs/        Generated profiles and intermediate answers
```

## Notebooks

- `notebooks/01_label_orders.ipynb`: labels raw rows and profiles cleaning flags.
- `notebooks/02_clean_delivered_orders.ipynb`: builds the cleaned delivered base.
- `notebooks/03_business_answers.ipynb`: regenerates and presents all 12 answers.
- `notebooks/04_experiment_and_sql_reconciliation.ipynb`: checks experiment and
  SQL/Python reconciliation.

The source files under `data/raw/` are not edited by the analysis code:

- `orders.csv`: approximately 340,000 order rows across 16 weeks
- `customers.csv`, `stores.csv`, and `riders.csv`: supporting dimensions
- `experiment_assignment.csv`: free-delivery/control experiment assignments
- `cost_sheet.json` and `cost_rider_by_hour.csv`: margin and cost inputs

## Current project status

Implemented:

- Raw-order labeling for UTC/naive timestamps, IST conversion, canonical cities,
  test orders, refunds, and duplicate order rows
- Cleaned delivered-order table logic
- Reproducible answers for all 12 questions
- Streamlit dashboard with city, date, period, and night/day filters
- Report draft and one-page CFO memo

Remaining:

- Public dashboard deployment and incognito verification
- Final report export (for example PDF)
- SQL/BI translation and final reconciliation, if required by the submission
- Statistical validation of the experiment and any assumptions requiring
  stakeholder confirmation

## Cleaning and analysis

### Definitions

- **Night:** orders placed between 00:00:00 and 03:59:59 IST
- **Day:** all other hours
- **Since launch:** 28 September 2026, 00:00 IST or later
- UTC timestamps ending in `Z` are converted to IST.
- Naive application timestamps are treated as IST.
- City variants are mapped to Bengaluru, Mumbai, Gurugram, and Hyderabad.
- Test orders are excluded.
- Duplicate rows are identified by repeated `order_id`; later copies are
  removed.
- REFUNDED rows are separate negative rows and are not included in the
  delivered-order base.

### Run the preparation and cleaning steps

From the repository root:

```bash
python -m analysis.prepare
python -m analysis.clean
```

`analysis.prepare` keeps every raw row and adds cleaning labels. Counts from
this pass are written to `outputs/step1_profile.json`.

`analysis.clean` applies the delivered-order filtering rules and writes
`outputs/step2_clean.json`.

Run `python -m analysis.answers` to generate all 12 answers in
`outputs/answers.json` and `outputs/answers.csv`. The question-to-code inventory
is in `queries/README.md`.

The repository's checked-in `.venv` is environment-specific and may point to
an unavailable local Python executable. For reproducible setup, create a new
environment instead of relying on it.

## Dashboard

The Streamlit dashboard is [dashboard/app.py](dashboard/app.py). It reads the
source files, applies the project cleaning rules, and provides:

- City filter
- Order date range
- All time/since launch period filter
- All/night/day filter
- Delivered-order and GMV KPIs
- GMV by city
- Night/day orders over time
- City-level summary table
- Data checks and methodology

### Run locally

```bash
python -m venv .dashboard-venv
source .dashboard-venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit, usually
`http://localhost:8501`.

### Public deployment

The dashboard can be deployed from this repository to Streamlit Community
Cloud or another approved Streamlit host:

1. Push this repository to GitHub.
2. Create a new app/host deployment.
3. Select `dashboard/app.py` as the entry point.
4. Set the repository root as the working directory or project root.
5. Install [requirements.txt](requirements.txt).
6. After deployment, open the public URL in an incognito/private browser and
   verify that it loads and the filters respond.
7. Add the verified public URL below.

**Public dashboard URL:** https://zippto-night-owl-bgrjzmbibgyzywnkfdug7l.streamlit.app/

The dashboard should not require a login or repository access in the browser.
Deployment credentials and account permissions are not stored in this
repository.

## Outputs

- `outputs/step1_profile.json`: raw-row and labeling profile
- `outputs/step2_clean.json`: cleaned delivered-order counts and checks
- `outputs/answers.json`: all 12 answers in machine-readable form
- `outputs/answers.csv`: all 12 answers in tabular form
- `report/Zippto_Night_Owl_Report.md`: report draft and methodology
- `report/CFO_Memo.md`: one-page CFO memo
- `report/Zippto_Night_Owl_Report.pdf`: PDF report export
- `report/CFO_Memo.pdf`: PDF CFO memo export

To regenerate the HTML/PDF exports:

```bash
pip install -r requirements.txt
python report/export.py
```

Reconcile
final report numbers against `analysis/answers.py` and `outputs/answers.*`.

## Notes

- Use the repository root as the working directory when running modules or the
  dashboard.
- Dashboard metrics and the final report must use the same cleaning rules.
- Large source data and generated figures should be reviewed before committing
  to ensure they are appropriate for the repository and submission.
