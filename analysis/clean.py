"""Clean the raw bookings. Bad rows are set aside with a reason, never silently dropped."""
import pandas as pd

from analysis.generate_data import seat_fare

CLASS_NAMES = {
    "sl": "Sleeper", "sleeper": "Sleeper",
    "3a": "AC 3 Tier", "ac3": "AC 3 Tier", "ac 3 tier": "AC 3 Tier",
    "2a": "AC 2 Tier", "ac 2 tier": "AC 2 Tier",
    "1a": "AC 1st Class", "ac 1st class": "AC 1st Class",
}


def parse_dates(column):
    """Read YYYY-MM-DD and DD/MM/YYYY. Anything else becomes missing."""
    iso = pd.to_datetime(column, format="%Y-%m-%d", errors="coerce")
    indian = pd.to_datetime(column, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(indian)


def clean_bookings(raw, trains, fares):
    """Return (clean rows, rejected rows with a reason, number of amounts filled in)."""
    df = raw.apply(lambda column: column.str.strip())
    df["travel_class"] = df["travel_class"].str.lower().map(CLASS_NAMES)
    df["booking_date"] = parse_dates(df["booking_date"])
    df["travel_date"] = parse_dates(df["travel_date"])
    for column in ["train_no", "seats", "amount"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # The first rule a row breaks is its reason.
    rules = [
        ("Duplicate booking", df["booking_id"].duplicated()),
        ("Unknown train", ~df["train_no"].isin(trains["train_no"])),
        ("Unknown class", df["travel_class"].isna()),
        ("Unreadable date", df["booking_date"].isna() | df["travel_date"].isna()),
        ("Travel before booking", df["travel_date"] < df["booking_date"]),
        ("Invalid seat count", ~df["seats"].isin(range(1, 7))),
        ("Unknown status", ~df["status"].isin(["Confirmed", "Cancelled"])),
    ]
    reason = pd.Series("", index=df.index)
    for name, broken in rules:
        reason = reason.mask((reason == "") & broken, name)

    rejected = raw[reason != ""].assign(reason=reason[reason != ""])
    clean = df[reason == ""].copy()

    # A missing amount can be worked out again from the fare table.
    distance = clean["train_no"].map(trains.set_index("train_no")["distance_km"])
    rate = clean["travel_class"].map(fares.set_index("travel_class")["rupees_per_km"])
    missing = clean["amount"].isna()
    for row in clean.index[missing]:
        clean.loc[row, "amount"] = seat_fare(distance[row], rate[row]) * clean.loc[row, "seats"]

    clean = clean.astype({"train_no": int, "seats": int, "amount": int})
    for column in ["booking_date", "travel_date"]:
        clean[column] = clean[column].dt.strftime("%Y-%m-%d")
    return clean, rejected, int(missing.sum())
