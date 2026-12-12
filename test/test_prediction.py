
import sys
import unittest
import math
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from machine_learning.predict import predict_price, get_model_name


class TestPrediction(unittest.TestCase):

    # 1. Du doan voi du lieu hop le
    def test_valid_input(self):
        price = predict_price({
            "area": 80,
            "district": "Quận 7",
            "ward": "Tân Phong",
            "bedrooms": 3,
            "bathrooms": 2,
            "floors": 2,
            "frontage_width": 4
        })

        self.assertIsInstance(price, float)
        self.assertTrue(math.isfinite(price))
        self.assertGreater(price, 0)

    # 2. Dien tich khong hop le
    def test_invalid_area(self):
        for area in [0, -10, 5, 1001, float("inf"), float("nan")]:
            with self.subTest(area=area):
                with self.assertRaises(ValueError):
                    predict_price({"area": area})

    # 3. Dien tich khong phai so
    def test_invalid_area_type(self):
        with self.assertRaises(ValueError):
            predict_price({"area": "abc"})

    # 4. Thieu cac thuoc tinh khong bat buoc
    def test_missing_optional_fields(self):
        price = predict_price({
            "area": 80,
            "district": "Quận 7",
            "ward": "Tân Phong"
        })

        self.assertTrue(math.isfinite(price))
        self.assertGreater(price, 0)

    # 5. Thuoc tinh bang 0 la chua co thong tin
    def test_zero_optional_fields(self):
        price = predict_price({
            "area": 80,
            "district": "Quận 7",
            "bedrooms": 0,
            "bathrooms": 0,
            "floors": 0,
            "frontage_width": 0
        })

        self.assertTrue(math.isfinite(price))
        self.assertGreater(price, 0)

    # 6. So phong ngu khong hop le
    def test_invalid_bedrooms(self):
        for bedrooms in [-1, 31, 2.5, "abc"]:
            with self.subTest(bedrooms=bedrooms):
                with self.assertRaises(ValueError):
                    predict_price({
                        "area": 80,
                        "bedrooms": bedrooms
                    })

    # 7. So phong ve sinh khong hop le
    def test_invalid_bathrooms(self):
        with self.assertRaises(ValueError):
            predict_price({
                "area": 80,
                "bathrooms": -2
            })

    # 8. So tang khong hop le
    def test_invalid_floors(self):
        with self.assertRaises(ValueError):
            predict_price({
                "area": 80,
                "floors": 31
            })

    # 9. Mat tien khong hop le
    def test_invalid_frontage_width(self):
        with self.assertRaises(ValueError):
            predict_price({
                "area": 80,
                "frontage_width": 101
            })

    # 10. Dau vao khong phai dictionary
    def test_invalid_input_type(self):
        with self.assertRaises(ValueError):
            predict_price([80, 3, 2])

    # 11. Kiem tra ten mo hinh da luu
    def test_model_name(self):
        model_name = get_model_name()

        self.assertIn(model_name, [
            "LinearRegression",
            "DecisionTreeRegressor",
            "RandomForestRegressor"
        ])


if __name__ == "__main__":
    unittest.main(verbosity=2)
