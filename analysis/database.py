"""Load the clean data into SQLite and run the saved SQL queries."""
import sqlite3
from pathlib import Path

import pandas as pd

SQL = Path(__file__).resolve().parent.parent / "sql"


def build_database(path, trains, fares, bookings):
    connection = sqlite3.connect(path)
    connection.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))
    trains.to_sql("trains", connection, if_exists="append", index=False)
    fares.to_sql("fares", connection, if_exists="append", index=False)
    bookings.to_sql("bookings", connection, if_exists="append", index=False)
    connection.commit()
    return connection


def run_query(connection, name):
    sql = (SQL / "queries" / f"{name}.sql").read_text(encoding="utf-8")
    return pd.read_sql_query(sql, connection)
