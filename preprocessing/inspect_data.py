
from pathlib import Path
import pandas as pd

# Xác định thư mục dự án
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Đường dẫn file dữ liệu gốc
DATA_PATH = PROJECT_DIR / "data" / "raw" / "house_raw.parquet"

# Đọc dữ liệu
print("ĐANG ĐỌC DỮ LIỆU...")
df = pd.read_parquet(DATA_PATH)

# 1. Kích thước dữ liệu
print("\n===== 1. KÍCH THƯỚC DỮ LIỆU =====")
print("Số dòng:", df.shape[0])
print("Số cột:", df.shape[1])

# 2. Danh sách cột
print("\n===== 2. DANH SÁCH CỘT =====")
print(df.columns.tolist())

# 3. Kiểu dữ liệu
print("\n===== 3. KIỂU DỮ LIỆU =====")
print(df.dtypes)

# 4. Giá trị thiếu
print("\n===== 4. GIÁ TRỊ THIẾU =====")
print(df.isna().sum())

# 5. Dữ liệu trùng
print("\n===== 5. DỮ LIỆU TRÙNG =====")
print("Số dòng trùng hoàn toàn:", df.duplicated().sum())

# 6. Loại bất động sản
print("\n===== 6. LOẠI BẤT ĐỘNG SẢN =====")
print(df["property_type_name"].value_counts())

# 7. Tỉnh thành
print("\n===== 7. TỈNH THÀNH =====")
print(df["province_name"].value_counts().head(15))

# 8. Lọc sơ bộ nhà tại TP.HCM
hcm = df[
    (df["province_name"] == "Hồ Chí Minh") &
    (df["property_type_name"] == "Nhà")
].copy()

print("\n===== 8. NHÀ TẠI TP.HCM =====")
print("Số dòng:", len(hcm))

# 9. Thống kê diện tích
print("\n===== 9. DIỆN TÍCH =====")
print(hcm["area"].describe())

# 10. Thống kê giá
hcm["price_num"] = pd.to_numeric(
    hcm["price"], errors="coerce"
)

print("\n===== 10. GIÁ NHÀ =====")
print(hcm["price_num"].describe())

# 11. Lưu báo cáo khảo sát
REPORT_PATH = PROJECT_DIR / "reports" / "data_inspection.txt"

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write(f"Kích thước dữ liệu: {df.shape}\n")
    f.write(f"Số dòng trùng: {df.duplicated().sum()}\n")

    f.write("\nGIÁ TRỊ THIẾU:\n")
    f.write(df.isna().sum().to_string())

    f.write("\n\nLOẠI BẤT ĐỘNG SẢN:\n")
    f.write(df["property_type_name"].value_counts().to_string())

    f.write("\n\nNHÀ TẠI TP.HCM:\n")
    f.write(f"Số dòng: {len(hcm)}\n")

    f.write("\nTHỐNG KÊ DIỆN TÍCH:\n")
    f.write(hcm["area"].describe().to_string())

    f.write("\n\nTHỐNG KÊ GIÁ:\n")
    f.write(hcm["price_num"].describe().to_string())

print("\nĐÃ HOÀN THÀNH KHẢO SÁT!")
print("Báo cáo được lưu tại:", REPORT_PATH)
