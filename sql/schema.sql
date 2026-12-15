PRAGMA foreign_keys = ON;

CREATE TABLE trains (
    train_no     INTEGER PRIMARY KEY,
    origin       TEXT NOT NULL,
    destination  TEXT NOT NULL,
    distance_km  INTEGER NOT NULL CHECK (distance_km > 0)
);

CREATE TABLE fares (
    travel_class  TEXT PRIMARY KEY,
    rupees_per_km REAL NOT NULL CHECK (rupees_per_km > 0)
);

CREATE TABLE bookings (
    booking_id    TEXT PRIMARY KEY,
    train_no      INTEGER NOT NULL REFERENCES trains (train_no),
    travel_class  TEXT NOT NULL REFERENCES fares (travel_class),
    booking_date  TEXT NOT NULL,
    travel_date   TEXT NOT NULL,
    seats         INTEGER NOT NULL CHECK (seats BETWEEN 1 AND 6),
    amount        INTEGER NOT NULL CHECK (amount > 0),
    status        TEXT NOT NULL CHECK (status IN ('Confirmed', 'Cancelled')),
    CHECK (travel_date >= booking_date)
);

CREATE INDEX idx_bookings_travel_date ON bookings (travel_date);
CREATE INDEX idx_bookings_train_no ON bookings (train_no);
