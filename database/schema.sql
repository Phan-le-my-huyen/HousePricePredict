
PRAGMA foreign_keys = ON;

-- Bang quan ly du lieu nha o
CREATE TABLE IF NOT EXISTS houses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    area REAL NOT NULL
        CHECK (area >= 10 AND area <= 1000),

    province TEXT NOT NULL,
    district TEXT,
    ward TEXT,
    street TEXT,
    house_type TEXT,

    bedrooms INTEGER
        CHECK (bedrooms BETWEEN 1 AND 30),

    bathrooms INTEGER
        CHECK (bathrooms BETWEEN 1 AND 30),

    floors INTEGER
        CHECK (floors BETWEEN 1 AND 30),

    frontage_width REAL
        CHECK (frontage_width > 0 AND frontage_width <= 100),

    price REAL NOT NULL
        CHECK (price > 0),

    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Bang luu lich su du doan
CREATE TABLE IF NOT EXISTS prediction_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    house_id INTEGER,

    area REAL NOT NULL
        CHECK (area >= 10 AND area <= 1000),

    province TEXT NOT NULL,
    district TEXT,
    ward TEXT,
    street TEXT,
    house_type TEXT,

    bedrooms INTEGER,
    bathrooms INTEGER,
    floors INTEGER,
    frontage_width REAL,

    predicted_price REAL NOT NULL
        CHECK (predicted_price >= 0),

    model_name TEXT NOT NULL,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (house_id)
        REFERENCES houses(id)
        ON DELETE SET NULL
);

-- Bang danh dau trang thai khoi tao du lieu
CREATE TABLE IF NOT EXISTS app_metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Chi muc ho tro tim kiem va loc
CREATE INDEX IF NOT EXISTS idx_houses_district
ON houses(district);

CREATE INDEX IF NOT EXISTS idx_houses_price
ON houses(price);

CREATE INDEX IF NOT EXISTS idx_houses_area
ON houses(area);

CREATE INDEX IF NOT EXISTS idx_houses_type
ON houses(house_type);

CREATE INDEX IF NOT EXISTS idx_history_house_id
ON prediction_history(house_id);
