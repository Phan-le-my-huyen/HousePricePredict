import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from machine_learning.predict import predict_price


class TestPrediction(unittest.TestCase):
    def test_valid_input(self):
        price = predict_price({
            "area": 80, "district": "Quận 7", "ward": "Tân Phong",
            "bedrooms": 3, "bathrooms": 2, "floors": 2, "frontage_width": 4
        })
        self.assertGreater(price, 0)

    def test_invalid_area(self):
        with self.assertRaises(ValueError):
            predict_price({"area": 0})


if __name__ == "__main__":
    unittest.main()