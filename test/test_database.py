
import sys
import csv
import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from database import database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        # Tao database rieng cho moi bai kiem thu
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = (
            Path(self.temp_dir.name) / "test_database.db"
        )

        self.db_patch = patch.object(
            database,
            "DB_PATH",
            self.db_path
        )

        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)

        database.init_db()

        self.house_data = {
            "area": 100,
            "province": "TP. Hồ Chí Minh",
            "district": "Quận 7",
            "ward": "Tân Phong",
            "street": "Nguyễn Văn Linh",
            "house_type": "Nhà",
            "bedrooms": 3,
            "bathrooms": 2,
            "floors": 2,
            "frontage_width": 5,
            "price": 5000000000
        }

    # 1. Kiem tra khoi tao database
    def test_init_database(self):
        with database.get_connection() as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table'"
            ).fetchall()

        tables = {row["name"] for row in rows}

        self.assertIn("houses", tables)
        self.assertIn("prediction_history", tables)
        self.assertIn("app_metadata", tables)

    # 2. Kiem tra them nha
    def test_add_property(self):
        house_id = database.add_property(self.house_data)

        self.assertGreater(house_id, 0)

        house = database.get_property_by_id(house_id)

        for key, value in self.house_data.items():
            self.assertEqual(house[key], value)

    # 3. Kiem tra danh sach nha
    def test_get_houses(self):
        database.add_property(self.house_data)
        database.add_property(self.house_data)

        houses = database.get_houses()

        self.assertEqual(len(houses), 2)

    # 4. Kiem tra tim nha theo ID
    def test_get_property_by_id(self):
        house_id = database.add_property(self.house_data)

        house = database.get_property_by_id(house_id)

        self.assertIsNotNone(house)
        self.assertEqual(house["id"], house_id)

        self.assertIsNone(
            database.get_property_by_id(999999)
        )

    # 5. Kiem tra cap nhat nha
    def test_update_property(self):
        house_id = database.add_property(self.house_data)

        result = database.update_property(
            house_id,
            {"price": 5500000000}
        )

        self.assertTrue(result)

        house = database.get_property_by_id(house_id)

        self.assertEqual(house["price"], 5500000000)
        self.assertEqual(house["area"], 100)
        self.assertEqual(house["ward"], "Tân Phong")
        self.assertEqual(house["frontage_width"], 5)

    # 6. Kiem tra xoa nha
    def test_delete_property(self):
        house_id = database.add_property(self.house_data)

        self.assertTrue(
            database.delete_property(house_id)
        )

        self.assertIsNone(
            database.get_property_by_id(house_id)
        )

        self.assertFalse(
            database.delete_property(house_id)
        )

    # 7. Kiem tra loc theo dia diem
    def test_search_location(self):
        database.add_property(self.house_data)

        other = self.house_data.copy()
        other["district"] = "Quận 8"
        other["ward"] = "14"

        database.add_property(other)

        results = database.search_houses(
            district="Quận 7",
            ward="Tân Phong",
            street="Nguyễn Văn Linh"
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["district"], "Quận 7")

    # 8. Kiem tra loc theo gia
    def test_search_price(self):
        database.add_property(self.house_data)

        other = self.house_data.copy()
        other["price"] = 8000000000

        database.add_property(other)

        results = database.search_houses(
            min_price=4000000000,
            max_price=6000000000
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["price"], 5000000000)

    # 9. Kiem tra loc theo dien tich
    def test_search_area(self):
        database.add_property(self.house_data)

        other = self.house_data.copy()
        other["area"] = 200

        database.add_property(other)

        results = database.search_houses(
            min_area=50,
            max_area=150
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["area"], 100)

    # 10. Kiem tra khoang tim kiem sai
    def test_invalid_search_range(self):
        with self.assertRaises(ValueError):
            database.search_houses(
                min_price=6000000000,
                max_price=3000000000
            )

        with self.assertRaises(ValueError):
            database.search_houses(
                min_area=200,
                max_area=100
            )

    # 11. Kiem tra dien tich khong hop le
    def test_invalid_area(self):
        for value in [0, -10, 5, 1001, "abc"]:
            with self.subTest(value=value):
                data = self.house_data.copy()
                data["area"] = value

                with self.assertRaises(ValueError):
                    database.add_property(data)

    # 12. Kiem tra gia nha khong hop le
    def test_invalid_price(self):
        for value in [0, -1, None, "abc", float("inf")]:
            with self.subTest(value=value):
                data = self.house_data.copy()
                data["price"] = value

                with self.assertRaises(ValueError):
                    database.add_property(data)

    # 13. Kiem tra thuoc tinh tuy chon
    def test_optional_fields(self):
        house_id = database.add_property({
            "area": 80,
            "province": "TP. Hồ Chí Minh",
            "price": 4000000000,
            "bedrooms": 0,
            "floors": 0
        })

        house = database.get_property_by_id(house_id)

        self.assertIsNone(house["bedrooms"])
        self.assertIsNone(house["floors"])
        self.assertIsNone(house["bathrooms"])
        self.assertIsNone(house["frontage_width"])

    # 14. Kiem tra cap nhat du lieu sai
    def test_invalid_update(self):
        house_id = database.add_property(self.house_data)

        with self.assertRaises(ValueError):
            database.update_property(
                house_id,
                {"price": -1000}
            )

        house = database.get_property_by_id(house_id)

        self.assertEqual(house["price"], 5000000000)

    # 15. Kiem tra luu lich su du doan
    def test_save_prediction(self):
        house_id = database.add_property(self.house_data)

        data = self.house_data.copy()
        data["house_id"] = house_id

        prediction_id = database.save_prediction(
            data,
            5200000000,
            "RandomForestRegressor"
        )

        self.assertGreater(prediction_id, 0)

        history = database.get_prediction_history()

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["house_id"], house_id)
        self.assertEqual(
            history[0]["predicted_price"],
            5200000000
        )

        self.assertEqual(history[0]["ward"], "Tân Phong")

        self.assertEqual(
            history[0]["model_name"],
            "RandomForestRegressor"
        )

    # 16. Kiem tra gia du doan sai
    def test_invalid_prediction(self):
        with self.assertRaises(ValueError):
            database.save_prediction(
                self.house_data,
                -1000,
                "RandomForestRegressor"
            )

        with self.assertRaises(ValueError):
            database.save_prediction(
                self.house_data,
                5200000000,
                ""
            )

    # 17. Kiem tra ID nha khong ton tai
    def test_invalid_house_reference(self):
        data = self.house_data.copy()
        data["house_id"] = 999999

        with self.assertRaises(ValueError):
            database.save_prediction(
                data,
                5200000000,
                "RandomForestRegressor"
            )

    # 18. Kiem tra khoa ngoai khi xoa nha
    def test_foreign_key_on_delete(self):
        house_id = database.add_property(self.house_data)

        data = self.house_data.copy()
        data["house_id"] = house_id

        database.save_prediction(
            data,
            5200000000,
            "RandomForestRegressor"
        )

        database.delete_property(house_id)

        history = database.get_prediction_history()

        self.assertEqual(len(history), 1)
        self.assertIsNone(history[0]["house_id"])

    # 19. Kiem tra gioi han lich su
    def test_history_limit(self):
        for price in [5000000000, 6000000000]:
            database.save_prediction(
                self.house_data,
                price,
                "RandomForestRegressor"
            )

        history = database.get_prediction_history(limit=1)

        self.assertEqual(len(history), 1)
        self.assertEqual(
            history[0]["predicted_price"],
            6000000000
        )

        with self.assertRaises(ValueError):
            database.get_prediction_history(limit=0)

    # 20. Kiem tra import va chong nhap trung CSV
    def test_import_csv(self):
        csv_path = Path(self.temp_dir.name) / "sample.csv"

        with open(
            csv_path,
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=database.HOUSE_COLUMNS
            )

            writer.writeheader()
            writer.writerow(self.house_data)

        first = database.import_houses_from_csv(csv_path)
        second = database.import_houses_from_csv(csv_path)

        self.assertEqual(first, 1)
        self.assertEqual(second, 0)
        self.assertEqual(len(database.get_houses()), 1)

    # 21. Kiem tra rollback transaction
    def test_transaction_rollback(self):
        with self.assertRaises(RuntimeError):
            with database.get_connection() as conn:
                conn.execute(
                    "INSERT INTO houses "
                    "(area, province, price) VALUES (?, ?, ?)",
                    (80, "TP. Hồ Chí Minh", 4000000000)
                )

                raise RuntimeError("Test rollback")

        self.assertEqual(len(database.get_houses()), 0)

    # 22. Kiem tra rang buoc cua schema moi
    def test_schema_constraint(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with database.get_connection() as conn:
                conn.execute(
                    "INSERT INTO houses "
                    "(area, province, price) VALUES (?, ?, ?)",
                    (0, "TP. Hồ Chí Minh", 4000000000)
                )

    # 23. Kiem tra tinh toan ven database
    def test_database_integrity(self):
        with database.get_connection() as conn:
            integrity = conn.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            foreign_keys = conn.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

        self.assertEqual(integrity, "ok")
        self.assertEqual(len(foreign_keys), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
