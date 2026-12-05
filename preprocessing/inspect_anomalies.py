
from pathlib import Path
import pandas as pd

# Đường dẫn dự án
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "raw" / "house_raw.parquet"
OUTPUT_PATH = PROJECT_DIR / "reports" / "kiem_tra_bat_thuong.xlsx"

# Đọc dữ liệu
df = pd.read_parquet(DATA_PATH)

# Lọc nhà tại TP.HCM
hcm = df[
    (df["province_name"] == "Hồ Chí Minh") &
    (df["property_type_name"] == "Nhà")
].copy()

# Chuyển giá và diện tích sang dạng số
hcm["price_num"] = pd.to_numeric(hcm["price"], errors="coerce")
hcm["area_num"] = pd.to_numeric(hcm["area"], errors="coerce")

# Đánh dấu giá bất thường để kiểm tra
def check_price(price):
    if pd.isna(price):
        return "Thiếu giá"
    elif price <= 0:
        return "Giá không hợp lệ"
    elif price < 100_000_000:
        return "Giá dưới 100 triệu"
    elif price > 1_000_000_000_000:
        return "Giá trên 1.000 tỷ"
    return "Trong ngưỡng kiểm tra"

hcm["price_check"] = hcm["price_num"].apply(check_price)

# Đánh dấu diện tích bất thường để kiểm tra
def check_area(area):
    if pd.isna(area) or area <= 0:
        return "Diện tích không hợp lệ"
    elif area > 1_000:
        return "Diện tích trên 1.000 m2"
    return "Trong ngưỡng kiểm tra"

hcm["area_check"] = hcm["area_num"].apply(check_area)

# Lọc những tin cần kiểm tra
suspicious = hcm[
    (hcm["price_check"] != "Trong ngưỡng kiểm tra") |
    (hcm["area_check"] != "Trong ngưỡng kiểm tra")
].copy()

# Chọn cột cần xem
columns = [
    "name",
    "description",
    "district_name",
    "area",
    "price",
    "price_num",
    "area_check",
    "price_check"
]

suspicious = suspicious[columns]

# Thống kê số trường hợp
price_summary = (
    hcm["price_check"]
    .value_counts()
    .rename_axis("Loại kiểm tra")
    .reset_index(name="Số lượng")
)

area_summary = (
    hcm["area_check"]
    .value_counts()
    .rename_axis("Loại kiểm tra")
    .reset_index(name="Số lượng")
)

# Xuất Excel thành 3 sheet
with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
    suspicious.to_excel(
        writer, sheet_name="Tin_can_kiem_tra", index=False
    )
    price_summary.to_excel(
        writer, sheet_name="Thong_ke_gia", index=False
    )
    area_summary.to_excel(
        writer, sheet_name="Thong_ke_dien_tich", index=False
    )

print("===== KẾT QUẢ KIỂM TRA =====")
print("Tổng số tin nhà TP.HCM:", len(hcm))
print("Số tin cần kiểm tra:", len(suspicious))
print("\nThống kê giá:")
print(price_summary.to_string(index=False))
print("\nThống kê diện tích:")
print(area_summary.to_string(index=False))
print("\nĐã xuất file:", OUTPUT_PATH)
