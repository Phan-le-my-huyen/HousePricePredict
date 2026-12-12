import sqlite3
import csv
import math
from pathlib import Path
from contextlib import contextmanager

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "price_prediction.db"
CSV_PATH = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "cleaned_data.csv"
)

HOUSE_COLUMNS = (
    "area",
    "province",
    "district",
    "ward",
    "street",
    "house_type",
    "bedrooms",
    "bathrooms",
    "floors",
    "frontage_width",
    "price",
)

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

        # Khoi tao cac bang va chi muc
        with open(schema_path, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        # Cap nhat cau truc database cu
        # Khong xoa bang va khong lam mat du lieu
        migrations = {
            "houses": [
                ("ward", "TEXT"),
                ("street", "TEXT"),
                ("frontage_width", "REAL"),
            ],

            "prediction_history": [
                ("ward", "TEXT"),
                ("street", "TEXT"),
                ("frontage_width", "REAL"),
            ],
        }

        for table, columns in migrations.items():

            existing = {
                row["name"]
                for row in conn.execute(
                    f"PRAGMA table_info({table})"
                )
            }

            for column, kind in columns:

                if column not in existing:

                    conn.execute(
                        f"ALTER TABLE {table} "
                        f"ADD COLUMN {column} {kind}"
                    )

                    print(
                        f"Da bo sung cot {table}.{column}"
                    )

    print("Database da duoc khoi tao thanh cong!")


def _clean_text(value):
    if value is None:
        return None

    text = str(value).strip()
    return text if text else None


def _validate_number(
    value,
    name,
    minimum,
    maximum=None,
    required=False,
    integer=False
):
    if value is None or str(value).strip() == "":
        if required:
            raise ValueError(f"{name} không được để trống.")
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} phải là số.")

    if not math.isfinite(number):
        raise ValueError(f"{name} không hợp lệ.")

    # Giá trị 0 ở thuộc tính tùy chọn
    # được xem là chưa có thông tin.
    if not required and number == 0:
        return None

    if number < minimum:
        raise ValueError(
            f"{name} phải lớn hơn hoặc bằng {minimum}."
        )

    if maximum is not None and number > maximum:
        raise ValueError(
            f"{name} không được vượt quá {maximum}."
        )

    if integer:
        if not number.is_integer():
            raise ValueError(f"{name} phải là số nguyên.")
        return int(number)

    return number


def validate_house_data(data):
    if not isinstance(data, dict):
        raise ValueError("Dữ liệu nhà phải là dictionary.")

    province = _clean_text(data.get("province"))

    if not province:
        raise ValueError(
            "Tỉnh/thành phố không được để trống."
        )

    price = _validate_number(
        data.get("price"),
        "Giá nhà",
        0,
        required=True
    )

    if price <= 0:
        raise ValueError("Giá nhà phải lớn hơn 0.")

    return {
        "area": _validate_number(
            data.get("area"),
            "Diện tích",
            10,
            1000,
            required=True
        ),

        "province": province,

        "district": _clean_text(data.get("district")),

        "ward": _clean_text(data.get("ward")),

        "street": _clean_text(data.get("street")),

        "house_type": _clean_text(data.get("house_type")),

        "bedrooms": _validate_number(
            data.get("bedrooms"),
            "Số phòng ngủ",
            1,
            30,
            integer=True
        ),

        "bathrooms": _validate_number(
            data.get("bathrooms"),
            "Số phòng vệ sinh",
            1,
            30,
            integer=True
        ),

        "floors": _validate_number(
            data.get("floors"),
            "Số tầng",
            1,
            30,
            integer=True
        ),

        "frontage_width": _validate_number(
            data.get("frontage_width"),
            "Chiều rộng mặt tiền",
            0,
            100
        ),

        "price": price,
    }


def add_property(data):
    data = validate_house_data(data)

    sql = """
        INSERT INTO houses (
            area,
            province,
            district,
            ward,
            street,
            house_type,
            bedrooms,
            bathrooms,
            floors,
            frontage_width,
            price
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = tuple(
        data[column] for column in HOUSE_COLUMNS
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
    if not isinstance(data, dict):
        raise ValueError("Dữ liệu cập nhật không hợp lệ.")

    with get_connection() as conn:

        existing = conn.execute(
            "SELECT * FROM houses WHERE id = ?",
            (property_id,)
        ).fetchone()

        if existing is None:
            return False

        # Giu lai cac thuoc tinh khong duoc cap nhat
        updated_data = dict(existing)
        updated_data.update(data)

        updated_data = validate_house_data(updated_data)

        sql = """
            UPDATE houses
            SET area = ?,
                province = ?,
                district = ?,
                ward = ?,
                street = ?,
                house_type = ?,
                bedrooms = ?,
                bathrooms = ?,
                floors = ?,
                frontage_width = ?,
                price = ?
            WHERE id = ?
        """

        values = tuple(
            updated_data[column]
            for column in HOUSE_COLUMNS
        ) + (property_id,)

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
    max_area=None,
    ward=None,
    street=None,
    province=None
):
    sql = "SELECT * FROM houses WHERE 1=1"
    values = []

    # Loc theo thong tin dia diem va loai nha
    filters = {
        "province": province,
        "district": district,
        "ward": ward,
        "street": street,
        "house_type": house_type,
    }

    for column, value in filters.items():
        value = _clean_text(value)

        if value is not None:
            sql += f" AND {column} = ?"
            values.append(value)

    # Kiem tra khoang gia va dien tich
    def validate_range(min_value, max_value, name):

        if min_value is not None:
            min_value = _validate_number(
                min_value,
                f"{name} tối thiểu",
                0,
                required=True
            )

        if max_value is not None:
            max_value = _validate_number(
                max_value,
                f"{name} tối đa",
                0,
                required=True
            )

        if (
            min_value is not None
            and max_value is not None
            and min_value > max_value
        ):
            raise ValueError(
                f"{name} tối thiểu không được lớn hơn tối đa."
            )

        return min_value, max_value

    min_price, max_price = validate_range(
        min_price, max_price, "Giá"
    )

    min_area, max_area = validate_range(
        min_area, max_area, "Diện tích"
    )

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

    if not isinstance(input_data, dict):
        raise ValueError("Dữ liệu dự đoán phải là dictionary.")

    province = _clean_text(input_data.get("province"))

    if not province:
        raise ValueError("Tỉnh/thành phố không được để trống.")

    model_name = _clean_text(model_name)

    if not model_name:
        raise ValueError("Tên mô hình không được để trống.")

    area = _validate_number(
        input_data.get("area"),
        "Diện tích",
        10,
        1000,
        required=True
    )

    predicted_price = _validate_number(
        predicted_price,
        "Giá dự đoán",
        0,
        required=True
    )

    house_id = input_data.get("house_id")

    if house_id is not None:
        house_id = _validate_number(
            house_id,
            "ID nhà",
            1,
            required=True,
            integer=True
        )

    bedrooms = _validate_number(
        input_data.get("bedrooms"),
        "Số phòng ngủ",
        1,
        30,
        integer=True
    )

    bathrooms = _validate_number(
        input_data.get("bathrooms"),
        "Số phòng vệ sinh",
        1,
        30,
        integer=True
    )

    floors = _validate_number(
        input_data.get("floors"),
        "Số tầng",
        1,
        30,
        integer=True
    )

    frontage_width = _validate_number(
        input_data.get("frontage_width"),
        "Chiều rộng mặt tiền",
        0,
        100
    )

    sql = """
        INSERT INTO prediction_history (
            house_id,
            area,
            province,
            district,
            house_type,
            bedrooms,
            bathrooms,
            floors,
            predicted_price,
            model_name,
            ward,
            street,
            frontage_width
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        house_id,
        area,
        province,
        _clean_text(input_data.get("district")),
        _clean_text(input_data.get("house_type")),
        bedrooms,
        bathrooms,
        floors,
        predicted_price,
        model_name,
        _clean_text(input_data.get("ward")),
        _clean_text(input_data.get("street")),
        frontage_width
    )

    with get_connection() as conn:

        if house_id is not None:

            existing = conn.execute(
                "SELECT id FROM houses WHERE id = ?",
                (house_id,)
            ).fetchone()

            if existing is None:
                raise ValueError("ID nhà không tồn tại.")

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

def import_houses_from_csv(csv_path=CSV_PATH):
    init_db()

    csv_path = Path(csv_path)

    with get_connection() as conn:

        # Ngan hai tien trinh import cung luc
        conn.execute("BEGIN IMMEDIATE")

        imported = conn.execute(
            """
            SELECT value
            FROM app_metadata
            WHERE key = ?
            """,
            ("cleaned_data_v2_imported",)
        ).fetchone()

        if imported is not None:
            print("Dataset V2 da duoc nhap truoc do.")
            print("Khong nhap trung du lieu.")
            return 0

        if not csv_path.exists():
            raise FileNotFoundError(
                f"Khong tim thay file: {csv_path}"
            )

        sql = """
            INSERT INTO houses (
                area,
                province,
                district,
                ward,
                street,
                house_type,
                bedrooms,
                bathrooms,
                floors,
                frontage_width,
                price
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        records = []

        with open(
            csv_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not set(HOUSE_COLUMNS).issubset(
                reader.fieldnames or []
            ):
                raise ValueError(
                    "File CSV thieu cot du lieu bat buoc."
                )

            for line_number, row in enumerate(
                reader,
                start=2
            ):
                try:
                    data = validate_house_data(row)

                    records.append(
                        tuple(
                            data[column]
                            for column in HOUSE_COLUMNS
                        )
                    )

                except ValueError as error:
                    raise ValueError(
                        f"Loi du lieu tai dong "
                        f"{line_number}: {error}"
                    ) from error

        if not records:
            raise ValueError("File CSV khong co du lieu.")

        conn.executemany(sql, records)

        conn.execute(
            """
            INSERT INTO app_metadata (key, value)
            VALUES (?, ?)
            """,
            (
                "cleaned_data_v2_imported",
                str(len(records))
            )
        )

        print(
            f"Da nhap {len(records)} ban ghi vao SQLite."
        )

        return len(records)

if __name__ == "__main__":
    init_db()