import sqlite3
from pathlib import Path
from contextlib import contextmanager

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "price_prediction.db"

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    schema_path = BASE_DIR / "schema.sql"

    with get_connection() as conn:
        with open(schema_path, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        # Bổ sung cột cho database cũ (không mất dữ liệu)
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(prediction_history)")}
        for column, kind in (("ward", "TEXT"), ("street", "TEXT"), ("frontage_width", "REAL")):
            if column not in existing:
                conn.execute(f"ALTER TABLE prediction_history ADD COLUMN {column} {kind}")

    print("Database đã được khởi tạo thành công!")

def add_property(data):
    sql = """
        INSERT INTO houses (
            area, province, district, house_type,
            bedrooms, bathrooms, floors, price
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        data["area"],
        data["province"],
        data.get("district"),
        data.get("house_type"),
        data.get("bedrooms"),
        data.get("bathrooms"),
        data.get("floors"),
        data.get("price")
    )

    with get_connection() as conn:
        cursor = conn.execute(sql, values)
        return cursor.lastrowid

def get_houses():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM houses
            ORDER BY id DESC
        """).fetchall()

    return [dict(row) for row in rows]

def get_property_by_id(property_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM houses WHERE id = ?",
            (property_id,)
        ).fetchone()

    return dict(row) if row else None

def update_property(property_id, data):
    sql = """
        UPDATE houses
        SET area = ?,
            province = ?,
            district = ?,
            house_type = ?,
            bedrooms = ?,
            bathrooms = ?,
            floors = ?,
            price = ?
        WHERE id = ?
    """

    values = (
        data["area"],
        data["province"],
        data.get("district"),
        data.get("house_type"),
        data.get("bedrooms"),
        data.get("bathrooms"),
        data.get("floors"),
        data.get("price"),
        property_id
    )

    with get_connection() as conn:
        cursor = conn.execute(sql, values)
        return cursor.rowcount > 0

def delete_property(property_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM houses WHERE id = ?",
            (property_id,)
        )

        return cursor.rowcount > 0

def search_houses(
    district=None,
    house_type=None,
    min_price=None,
    max_price=None,
    min_area=None,
    max_area=None
):
    sql = "SELECT * FROM houses WHERE 1=1"
    values = []

    if district:
        sql += " AND district = ?"
        values.append(district)

    if house_type:
        sql += " AND house_type = ?"
        values.append(house_type)

    if min_price is not None:
        sql += " AND price >= ?"
        values.append(min_price)

    if max_price is not None:
        sql += " AND price <= ?"
        values.append(max_price)

    if min_area is not None:
        sql += " AND area >= ?"
        values.append(min_area)

    if max_area is not None:
        sql += " AND area <= ?"
        values.append(max_area)

    sql += " ORDER BY id DESC"

    with get_connection() as conn:
        rows = conn.execute(sql, values).fetchall()

    return [dict(row) for row in rows]

def save_prediction(input_data, predicted_price, model_name):
    sql = """
        INSERT INTO prediction_history (
            house_id, area, province, district,
            house_type, bedrooms, bathrooms,
            floors, predicted_price, model_name,
            ward, street, frontage_width
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        input_data.get("house_id"),
        input_data["area"],
        input_data["province"],
        input_data.get("district"),
        input_data.get("house_type"),
        input_data.get("bedrooms"),
        input_data.get("bathrooms"),
        input_data.get("floors"),
        predicted_price,
        model_name,
        input_data.get("ward"),
        input_data.get("street"),
        input_data.get("frontage_width")
    )

    with get_connection() as conn:
        cursor = conn.execute(sql, values)
        return cursor.lastrowid

def get_prediction_history(limit=None):
    sql = """
        SELECT *
        FROM prediction_history
        ORDER BY id DESC
    """

    values = []

    if limit is not None:
        if not isinstance(limit, int) or limit <= 0:
            raise ValueError("limit phải là số nguyên dương")

        sql += " LIMIT ?"
        values.append(limit)

    with get_connection() as conn:
        rows = conn.execute(sql, values).fetchall()

    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()