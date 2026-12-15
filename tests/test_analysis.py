import sqlite3

import pandas as pd
import pytest
from openpyxl import load_workbook

from analysis.clean import clean_bookings
from analysis.database import build_database, run_query
from analysis.generate_data import FARES, TRAINS, add_mistakes, make_bookings
from analysis.report import write_excel

TRAIN_TABLE = pd.DataFrame(TRAINS, columns=["train_no", "origin", "destination", "distance_km"])
FARE_TABLE = pd.DataFrame(FARES, columns=["travel_class", "rupees_per_km"])
GOOD = {
    "booking_id": "B1", "train_no": "10101", "travel_class": "Sleeper",
    "booking_date": "2025-03-01", "travel_date": "2025-03-10",
    "seats": "2", "amount": "528", "status": "Confirmed",
}


def clean(*rows):
    return clean_bookings(pd.DataFrame(rows), TRAIN_TABLE, FARE_TABLE)


def database(*rows):
    return build_database(":memory:", TRAIN_TABLE, FARE_TABLE, clean(*rows)[0])


def test_good_row_is_kept():
    kept, rejected, filled = clean(GOOD)
    assert len(kept) == 1 and rejected.empty and filled == 0


@pytest.mark.parametrize("typed, expected", [
    ("SL", "Sleeper"), ("sleeper ", "Sleeper"), ("3A", "AC 3 Tier"), ("1a", "AC 1st Class"),
])
def test_class_names_are_standardised(typed, expected):
    kept, _, _ = clean(GOOD | {"travel_class": typed})
    assert kept.iloc[0]["travel_class"] == expected


def test_indian_date_is_read_day_first():
    kept, _, _ = clean(GOOD | {"booking_date": "05/02/2025"})
    assert kept.iloc[0]["booking_date"] == "2025-02-05"


def test_missing_amount_is_worked_out_from_the_fare():
    kept, _, filled = clean(GOOD | {"amount": ""})
    assert kept.iloc[0]["amount"] == 528 and filled == 1


@pytest.mark.parametrize("change, reason", [
    ({"train_no": "99999"}, "Unknown train"),
    ({"travel_class": "Balcony"}, "Unknown class"),
    ({"booking_date": "soon"}, "Unreadable date"),
    ({"booking_date": "2025-03-11"}, "Travel before booking"),
    ({"seats": "0"}, "Invalid seat count"),
    ({"seats": "1.5"}, "Invalid seat count"),
    ({"status": "Maybe"}, "Unknown status"),
])
def test_bad_rows_are_rejected_with_a_reason(change, reason):
    kept, rejected, _ = clean(GOOD | change)
    assert kept.empty and rejected.iloc[0]["reason"] == reason


def test_only_the_repeat_of_a_duplicate_is_rejected():
    kept, rejected, _ = clean(GOOD, GOOD)
    assert len(kept) == 1 and list(rejected["reason"]) == ["Duplicate booking"]


def test_no_row_goes_missing():
    raw = pd.DataFrame(add_mistakes(make_bookings(500)))
    kept, rejected, _ = clean_bookings(raw, TRAIN_TABLE, FARE_TABLE)
    assert len(kept) + len(rejected) == len(raw)


def test_cancelled_bookings_do_not_count_as_revenue():
    connection = database(GOOD, GOOD | {"booking_id": "B2", "status": "Cancelled"})
    assert run_query(connection, "monthly_revenue")["revenue"].sum() == 528
    assert run_query(connection, "class_summary").iloc[0]["cancelled_pct"] == 50


def test_monthly_change():
    april = GOOD | {"booking_id": "B2", "travel_date": "2025-04-10", "seats": "3", "amount": "792"}
    table = run_query(database(GOOD, april), "monthly_revenue")
    assert table["change_pct"].iloc[1] == 50


def test_sql_totals_match_pandas():
    kept, _, _ = clean_bookings(pd.DataFrame(make_bookings(500)), TRAIN_TABLE, FARE_TABLE)
    connection = build_database(":memory:", TRAIN_TABLE, FARE_TABLE, kept)
    expected = kept.loc[kept["status"] == "Confirmed", "amount"].sum()
    for name in ("monthly_revenue", "route_revenue", "class_summary"):
        assert run_query(connection, name)["revenue"].sum() == expected
    assert run_query(connection, "cancellation_by_lead_time")["bookings"].sum() == len(kept)


def test_lead_time_groups_edges():
    week = GOOD | {"booking_date": "2025-03-03"}
    eight_days = GOOD | {"booking_id": "B2", "booking_date": "2025-03-02"}
    table = run_query(database(week, eight_days), "cancellation_by_lead_time")
    assert list(table["booked_ahead"]) == ["0-7 days", "8-30 days"]


def test_database_refuses_bad_rows():
    connection = database(GOOD)
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("UPDATE bookings SET seats = 0")


def test_excel_report_has_a_total(tmp_path):
    table = run_query(database(GOOD), "monthly_revenue")
    write_excel(tmp_path / "report.xlsx", [("Monthly", table, ["revenue"])])
    sheet = load_workbook(tmp_path / "report.xlsx")["Monthly"]
    assert sheet["C2"].value == 528 and sheet["C3"].value == "=SUM(C2:C2)"
