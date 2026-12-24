# Retail Sales Analytics — Rossmann Store Sales

A retail analytics project using the Rossmann Store Sales dataset. It combines Python data preparation and exploratory analysis with a Power BI report template. The goal is to examine sales patterns across dates, stores and promotions.

## Project contents

| File | Purpose |
|---|---|
| `train.csv.zip` | Rossmann historical training data |
| `test.csv.zip` | Rossmann competition test data |
| `store.csv` | Store metadata |
| `notebooks_03_eda.ipynb` | Exploratory analysis notebook |
| `retail_analysis.py` | Reusable validation, merge, calendar features and sales summaries |
| `Sales Date analysis.pbit` | Power BI report template |
| `E_commer.ipynb` | Separate Online Retail customer RFM/segmentation experiment; requires an external `Online_Retail.csv` file |

## Python setup

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python retail_analysis.py
```

The script reads `train.csv.zip` and `store.csv`, validates required columns and store relationships, creates date features, and writes a prepared CSV to `data/processed/retail_sales_prepared.csv`. Generated output is excluded from Git.

## Run the tests

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

Tests use small synthetic data to check schema validation, date parsing, store joins, open-store summaries and grouped sales. They do not replace a full business review of the Power BI report.

## Notebook workflow

Open `notebooks_03_eda.ipynb` in Jupyter or Google Colab. The notebook extracts the committed ZIP files before loading them, joins store metadata, and explores daily sales, weekday/month patterns, promotions, store performance and correlations.

Open `Sales Date analysis.pbit` in Power BI Desktop and configure the data source if prompted. Verify the report visuals and filters against the supplied data before using screenshots or quoting dashboard findings.

## Important interpretation notes

- Rossmann's `Sales` field is the recorded sales target in the training data. Closed-store rows should be treated separately; the reusable summary functions use open-store records.
- A higher average during promotion is descriptive, not proof that promotions caused the difference.
- The competition test file does not include the sales target and should not be used to calculate historical sales metrics.
- The Power BI template and notebook outputs must be refreshed and checked locally before presenting them as validated results.
- No forecast accuracy or business uplift is claimed in this repository.

## Data and attribution

The included Rossmann files are the dataset files supplied with this project. Preserve their original attribution/licence terms when redistributing or publishing derivatives. The separate `E_commer.ipynb` workflow expects an Online Retail dataset that is not included here; do not assume it is the same dataset as Rossmann.

## Author

Srividhya Yammani
