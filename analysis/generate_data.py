"""Create the sample data: made-up bookings with typical data-entry mistakes."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

TRAINS = [
    (10101, "Kanpur", "New Delhi", 440),
    (10102, "Lucknow", "Mumbai", 1410),
    (10103, "Kanpur", "Lucknow", 75),
    (10104, "New Delhi", "Jaipur", 310),
    (10105, "Kanpur", "Kolkata", 1010),
    (10106, "Varanasi", "New Delhi", 760),
    (10107, "Prayagraj", "Kanpur", 195),
    (10108, "Lucknow", "Dehradun", 545),
]
TRAIN_WEIGHTS = [24, 12, 16, 12, 9, 13, 8, 6]
FARES = [("Sleeper", 0.6), ("AC 3 Tier", 1.6), ("AC 2 Tier", 2.3), ("AC 1st Class", 3.9)]
CLASS_WEIGHTS = [52, 30, 13, 5]
CLASS_TYPOS = {
    "Sleeper": ["SL", "sleeper", "Sleeper "],
    "AC 3 Tier": ["3A", "ac 3 tier", "AC3"],
    "AC 2 Tier": ["2A", "ac 2 tier"],
    "AC 1st Class": ["1A", "ac 1st class"],
}
# Festival and holiday months are busier.
MONTH_WEIGHTS = [7, 6, 9, 8, 11, 10, 7, 7, 8, 12, 12, 9]


def seat_fare(distance_km, rupees_per_km):
    return round(distance_km * rupees_per_km)


def make_bookings(count=5000, seed=42):
    rng = random.Random(seed)
    rows = []
    for number in range(1, count + 1):
        train_no, _, _, distance = rng.choices(TRAINS, TRAIN_WEIGHTS)[0]
        travel_class, rate = rng.choices(FARES, CLASS_WEIGHTS)[0]
        month = rng.choices(range(1, 13), MONTH_WEIGHTS)[0]
        travel = date(2025, month, 1) + timedelta(days=rng.randrange(28))
        days_ahead = min(int(rng.expovariate(1 / 25)), 90)
        seats = rng.choices([1, 2, 3, 4, 5, 6], [45, 27, 12, 10, 4, 2])[0]
        cancelled = rng.random() < 0.06 + days_ahead * 0.0025
        rows.append({
            "booking_id": f"B{number:05d}",
            "train_no": str(train_no),
            "travel_class": travel_class,
            "booking_date": (travel - timedelta(days=days_ahead)).isoformat(),
            "travel_date": travel.isoformat(),
            "seats": str(seats),
            "amount": str(seat_fare(distance, rate) * seats),
            "status": "Cancelled" if cancelled else "Confirmed",
        })
    return rows


def add_mistakes(rows, seed=7):
    """Damage some rows the way real exports are damaged."""
    rng = random.Random(seed)
    messy = []
    for row in rows:
        row = dict(row)
        chance = rng.random()
        if chance < 0.08:
            row["travel_class"] = rng.choice(CLASS_TYPOS[row["travel_class"]])
        elif chance < 0.13:
            row["booking_date"] = date.fromisoformat(row["booking_date"]).strftime("%d/%m/%Y")
        elif chance < 0.15:
            row["amount"] = ""
        elif chance < 0.157:
            row["seats"] = rng.choice(["0", "-1", "60"])
        elif chance < 0.163:
            row["train_no"] = "99999"
        elif chance < 0.169:
            late = date.fromisoformat(row["travel_date"]) + timedelta(days=5)
            row["booking_date"] = late.isoformat()
        messy.append(row)
        if rng.random() < 0.015:
            messy.append(dict(row))
    return messy


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    bookings = add_mistakes(make_bookings())
    write_csv(RAW / "trains.csv", ["train_no", "origin", "destination", "distance_km"], TRAINS)
    write_csv(RAW / "fares.csv", ["travel_class", "rupees_per_km"], FARES)
    write_csv(RAW / "bookings.csv", bookings[0].keys(), [b.values() for b in bookings])
    print(f"Wrote {len(bookings)} raw bookings")


if __name__ == "__main__":
    main()
