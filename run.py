"""Run the whole analysis: clean the data, load it, query it and write the reports."""
from pathlib import Path

import pandas as pd

from analysis.clean import clean_bookings
from analysis.database import build_database, run_query
from analysis.report import cancellation_chart, monthly_chart, route_chart, write_excel

ROOT = Path(__file__).resolve().parent


def main():
    raw_dir, clean_dir = ROOT / "data" / "raw", ROOT / "data" / "clean"
    charts = ROOT / "docs" / "charts"
    for folder in (clean_dir, charts, ROOT / "reports"):
        folder.mkdir(parents=True, exist_ok=True)

    trains = pd.read_csv(raw_dir / "trains.csv")
    fares = pd.read_csv(raw_dir / "fares.csv")
    raw = pd.read_csv(raw_dir / "bookings.csv", dtype=str, keep_default_na=False)

    clean, rejected, filled = clean_bookings(raw, trains, fares)
    clean.to_csv(clean_dir / "bookings.csv", index=False)
    rejected.to_csv(clean_dir / "rejected.csv", index=False)

    database = ROOT / "railway.db"
    database.unlink(missing_ok=True)
    connection = build_database(database, trains, fares, clean)
    monthly = run_query(connection, "monthly_revenue")
    routes = run_query(connection, "route_revenue")
    classes = run_query(connection, "class_summary")
    lead_time = run_query(connection, "cancellation_by_lead_time")
    connection.close()

    reasons = rejected["reason"].value_counts()
    quality = pd.DataFrame(
        [("Raw rows", len(raw)), ("Clean rows", len(clean)), ("Missing amounts filled in", filled)]
        + [(f"Rejected: {reason}", int(count)) for reason, count in reasons.items()],
        columns=["check", "rows"],
    )

    write_excel(ROOT / "reports" / "mis_report.xlsx", [
        ("Monthly revenue", monthly, ["bookings", "revenue"]),
        ("Routes", routes, ["bookings", "revenue"]),
        ("Travel classes", classes, ["bookings", "revenue"]),
        ("Cancellations", lead_time, ["bookings", "cancelled"]),
        ("Data quality", quality, []),
    ])
    monthly_chart(monthly, charts / "monthly_revenue.png")
    route_chart(routes, charts / "route_revenue.png")
    cancellation_chart(lead_time, charts / "cancellations.png")

    for table in (quality, monthly, routes, classes, lead_time):
        print(table.to_string(index=False), end="\n\n")


if __name__ == "__main__":
    main()
