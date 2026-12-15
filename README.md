# Railway Booking Analysis

[![CI](https://github.com/sapana225/railway-booking-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/sapana225/railway-booking-analysis/actions/workflows/ci.yml)

Cleans a messy export of train bookings with Python, loads it into an SQLite database, answers
business questions in SQL, and writes an Excel MIS report with charts.

![Revenue by travel month](docs/charts/monthly_revenue.png)

> **About the data:** the bookings are made up by [`generate_data.py`](analysis/generate_data.py),
> including the data-entry mistakes. They are not real railway figures. Patterns such as busy
> festival months were built into the data, so the results show the method, not facts about
> Indian Railways.

## Questions and answers

| Question | Answer in this data | SQL |
|---|---|---|
| Which months earn the most? | November (₹7.28 lakh) and October (₹7.02 lakh); February is lowest | [monthly_revenue.sql](sql/queries/monthly_revenue.sql) |
| Which routes earn the most? | Lucknow - Mumbai brings in 29.2% of revenue | [route_revenue.sql](sql/queries/route_revenue.sql) |
| Which class earns the most? | AC 3 Tier, although Sleeper has more bookings | [class_summary.sql](sql/queries/class_summary.sql) |
| Do early bookings get cancelled more? | Yes: 26.2% when booked over 60 days ahead, 7.8% within a week | [cancellation_by_lead_time.sql](sql/queries/cancellation_by_lead_time.sql) |

Revenue counts confirmed bookings only.

![Revenue by route](docs/charts/route_revenue.png)
![Cancellations by how early people booked](docs/charts/cancellations.png)

## Data cleaning

The raw file has 5,064 rows and 4,915 are kept. Every rejected row is saved with its reason.

| Problem | Rows | What happens |
|---|---|---|
| Duplicate booking | 64 | First copy kept, repeat rejected |
| Invalid seat count | 40 | Rejected |
| Unknown train | 25 | Rejected |
| Travel date before booking date | 20 | Rejected |
| Missing amount | 105 | Worked out again from distance, class and seats |
| Mixed class names (`SL`, `3A`) and date formats | - | Converted to one format |

## How it works

1. [`clean.py`](analysis/clean.py) standardises the raw CSV and separates the bad rows (pandas).
2. [`schema.sql`](sql/schema.sql) creates three linked tables, with rules that refuse invalid data.
3. The files in [`sql/queries`](sql/queries) answer the questions, using joins, CTEs and window functions.
4. [`report.py`](analysis/report.py) writes [`mis_report.xlsx`](reports/mis_report.xlsx) and the charts.

**Tech:** Python, pandas, SQL (SQLite), Excel (openpyxl), Matplotlib, pytest

## Run it

Needs Python 3.12 or newer.

```bash
git clone https://github.com/sapana225/railway-booking-analysis.git
cd railway-booking-analysis
python -m venv .venv
.venv\Scripts\activate          # Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Test it

```bash
pip install -r requirements-dev.txt
pytest
```

The 22 tests cover the cleaning rules, the SQL results, the database rules and the Excel report.
GitHub Actions runs them on every push.

## License

[MIT](LICENSE)
