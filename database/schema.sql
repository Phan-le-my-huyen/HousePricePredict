CREATE TABLE IF NOT EXISTS houses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    area REAL NOT NULL,
    province TEXT NOT NULL,
    district TEXT,
    house_type TEXT,
    bedrooms INTEGER,
    bathrooms INTEGER,
    floors INTEGER,
    price REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS prediction_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id INTEGER,
    area REAL NOT NULL,
    province TEXT NOT NULL,
    district TEXT,
    house_type TEXT,
    bedrooms INTEGER,
    bathrooms INTEGER,
    floors INTEGER,
    predicted_price REAL NOT NULL,
    model_name TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (house_id) REFERENCES houses (id) ON DELETE SET NULL
);