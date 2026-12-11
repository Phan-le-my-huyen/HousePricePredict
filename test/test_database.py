import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "database"))

import database

database.init_db()
print("\n1. Khoi tao database: THANH CONG")

house_data = {
    "area": 100,
    "province": "TP.HCM",
    "district": "Quan 7",
    "house_type": "Nha pho",
    "bedrooms": 3,
    "bathrooms": 2,
    "floors": 2,
    "price": 5000000000
}

house_id = database.add_property(house_data)
print("\n2. Them nha: THANH CONG")
print("ID nha:", house_id)

houses = database.get_houses()
print("\n3. Danh sach nha:")
print(houses)

house = database.get_property_by_id(house_id)
print("\n4. Tim nha theo ID:")
print(house)

updated_data = house_data.copy()
updated_data["price"] = 5500000000

result = database.update_property(house_id, updated_data)
print("\n5. Cap nhat nha:", result)

results = database.search_houses(
    district="Quan 7",
    min_price=4000000000
)
print("\n6. Tim kiem nha:")
print(results)

prediction_id = database.save_prediction(
    house_data,
    5200000000,
    "Linear Regression"
)
print("\n7. Luu lich su du doan:", prediction_id)

history = database.get_prediction_history()
print("\n8. Lich su du doan:")
print(history)

result = database.delete_property(house_id)
print("\n9. Xoa nha:", result)

house = database.get_property_by_id(house_id)
print("\n10. Kiem tra sau khi xoa:", house)

print("\nHOAN THANH KIEM THU!")