
from pathlib import Path
import pandas as pd
import re
import unicodedata

# ==================================================
# 1. DUONG DAN
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "data" / "raw" / "house_raw.parquet"

OUTPUT_PATH = PROJECT_DIR / "reports" / "classification_review_v3.xlsx"


# ==================================================
# 2. HAM CHUAN HOA TIENG VIET
# ==================================================

def normalize_text(value):
    """
    Chuyen chu ve dang khong dau de nhan dien tu khoa.
    """
    if pd.isna(value):
        return ""

    text = str(value).lower().strip()
    text = text.replace("đ", "d")

    text = unicodedata.normalize("NFD", text)
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ==================================================
# 3. TU KHOA
# ==================================================

SALE_KEYWORDS = [
    "ban nha",
    "ban can nha",
    "ban gap",
    "can ban",
    "chinh chu ban",
    "nha ban",
    "gia ban",
    "chao ban",
    "ban bat dong san",
    "ban nha pho",
    "ban biet thu",
    "ban nha mat tien",
    "ban nha hem",
    "ban nha nguyen can",
    "ban nha rieng",
    "ban nha pho rieng",
    "ban nha rieng le",
    "ban nha pho thuong mai",
    "ban mat tien",
    "ban can goc",
    "ban nha 4 tang",
    "ban nha 3 tang",
    "ban nha 2 tang",
    "ban nha cap 4",
    "ket tien ban",
    "ban nhanh",
    "sang nhuong nha"
]

RENT_KEYWORDS = [
    "cho thue",
    "can cho thue",
    "nha cho thue",
    "cho thue nha",
    "cho thue nguyen can",
    "cho thue mat bang",
    "cho thue dai han",
    "gia thue",
    "cho thue phong",
    "thue nha",
    "cho thue can ho"
]

OUT_SCOPE_KEYWORDS = [
    "dat nen",
    "ban dat",
    "quy dat",
    "khach san",
    "toa nha van phong",
    "building van phong",
    "nha xuong",
    "nha kho",
    "truong hoc",
    "benh vien",
    "can ho chung cu",
    "ban can ho"
]

STRONG_SALE_KEYWORDS = [
    "ban nha",
    "ban can nha",
    "ban gap",
    "can ban",
    "chinh chu ban",
    "nha ban",
    "gia ban",
    "chao ban",
    "ban mat tien",
    "ban nha pho",
    "ban nha hem",
    "ban nha rieng",
    "ban nha nguyen can",
    "ban biet thu",
    "ket tien ban",
    "ban nhanh",
    "ban can goc",
    "ban bat dong san",
    "sang nhuong nha"
]


def find_keywords(text, keywords):
    return [
        keyword
        for keyword in keywords
        if keyword in text
    ]


def has_sale_signal(text):
    """
    Nhan dien tin ban:
    - Co cum tu ban nha / can ban / ban mat tien...
    - Hoac co tu ban doc lap, nhung loai tru mot so
      ngu canh de tranh nhan dien nham.
    """
    if find_keywords(text, STRONG_SALE_KEYWORDS):
        return True

    if re.search(r"\bban\b", text):
        excluded_contexts = [
            "ban kinh",
            "ban quan ly",
            "ban giao",
            "ban dieu hanh"
        ]

        if not any(item in text for item in excluded_contexts):
            return True

    return False


# ==================================================
# 4. DOC DU LIEU
# ==================================================

print("DANG DOC DU LIEU...")

df = pd.read_parquet(DATA_PATH)

hcm = df[
    (df["province_name"] == "Hồ Chí Minh") &
    (df["property_type_name"] == "Nhà")
].copy()

hcm.insert(0, "row_id", range(1, len(hcm) + 1))

hcm["price_num"] = pd.to_numeric(
    hcm["price"], errors="coerce"
)

hcm["area_num"] = pd.to_numeric(
    hcm["area"], errors="coerce"
)

hcm["title_check"] = hcm["name"].apply(normalize_text)

hcm["description_check"] = hcm["description"].apply(normalize_text)


# ==================================================
# 5. PHAN LOAI
# ==================================================

def classify_listing(row):

    title = row["title_check"]
    description = row["description_check"]

    price = row["price_num"]
    area = row["area_num"]

    sale_title = has_sale_signal(title)
    sale_description = has_sale_signal(description)

    rent_title = bool(find_keywords(title, RENT_KEYWORDS))
    rent_description = bool(
        find_keywords(description, RENT_KEYWORDS)
    )

    out_scope_title = find_keywords(
        title, OUT_SCOPE_KEYWORDS
    )

    has_sale = sale_title or sale_description
    has_rent = rent_title or rent_description

    # TRUONG HOP 1: NGOAI PHAM VI

    if out_scope_title and not sale_title:
        return pd.Series([
            "C",
            "De xuat loai",
            "Tieu de co dau hieu bat dong san ngoai pham vi"
        ])

    # TRUONG HOP 2: CHI CHO THUE

    if rent_title and not has_sale:
        return pd.Series([
            "C",
            "De xuat loai",
            "Tin co dau hieu cho thue, khong tim thay dau hieu ban"
        ])

    # TRUONG HOP 3: THIEU GIA

    if pd.isna(price):
        return pd.Series([
            "D",
            "Chua du dieu kien",
            "Thieu gia"
        ])

    # TRUONG HOP 4: KIEM TRA GIA VA DIEN TICH

    reasons = []

    if price <= 0:
        reasons.append("Gia khong hop le")

    elif price < 100_000_000:
        reasons.append("Gia duoi 100 trieu")

    elif price > 1_000_000_000_000:
        reasons.append("Gia tren 1.000 ty")

    if pd.isna(area) or area <= 0:
        reasons.append("Dien tich thieu hoac khong hop le")

    elif area > 1_000:
        reasons.append("Dien tich tren 1.000 m2")

    if reasons:
        return pd.Series([
            "B",
            "Can kiem tra",
            "; ".join(reasons)
        ])

    # TRUONG HOP 5: CO DAU HIEU BAN

    if has_sale:

        if has_rent:
            reason = (
                "Co dau hieu ban va cho thue; "
                "van giu ung vien ban, can xem lai ngu canh"
            )
        elif sale_title:
            reason = "Tieu de co dau hieu ban nha ro rang"
        else:
            reason = "Mo ta co dau hieu ban nha ro rang"

        return pd.Series([
            "A",
            "Ung vien su dung",
            reason
        ])

    # TRUONG HOP 6: CHUA XAC DINH

    return pd.Series([
        "B",
        "Can kiem tra",
        "Chua tim thay dau hieu ban nha ro rang"
    ])


# ==================================================
# 6. THUC HIEN PHAN LOAI
# ==================================================

print("DANG PHAN LOAI TIN DANG V3...")

hcm[
    ["nhom_du_kien", "trang_thai", "ly_do"]
] = hcm.apply(classify_listing, axis=1)


# ==================================================
# 7. THONG KE
# ==================================================

summary = (
    hcm["nhom_du_kien"]
    .value_counts()
    .reindex(["A", "B", "C", "D"], fill_value=0)
    .rename_axis("Nhom")
    .reset_index(name="So_luong")
)

summary["Y_nghia"] = summary["Nhom"].map({
    "A": "Ung vien su dung",
    "B": "Can kiem tra thu cong",
    "C": "De xuat loai",
    "D": "Thieu gia"
})

reason_summary = (
    hcm.groupby(["nhom_du_kien", "ly_do"])
    .size()
    .reset_index(name="So_luong")
    .sort_values(
        ["nhom_du_kien", "So_luong"],
        ascending=[True, False]
    )
)


# ==================================================
# 8. CHUAN BI DU LIEU XUAT
# ==================================================

columns = [
    "row_id",
    "name",
    "description",
    "district_name",
    "area",
    "price",
    "price_num",
    "nhom_du_kien",
    "trang_thai",
    "ly_do"
]

result = hcm[columns].copy()

manual_review = result[
    result["nhom_du_kien"].isin(["A", "B", "D"])
].copy()


# ==================================================
# 9. XUAT EXCEL
# ==================================================

print("DANG XUAT FILE EXCEL V3...")

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

with pd.ExcelWriter(
    OUTPUT_PATH,
    engine="openpyxl"
) as writer:

    summary.to_excel(
        writer,
        sheet_name="Thong_ke_nhom",
        index=False
    )

    reason_summary.to_excel(
        writer,
        sheet_name="Thong_ke_ly_do",
        index=False
    )

    result.to_excel(
        writer,
        sheet_name="Tat_ca_tin_dang",
        index=False
    )

    manual_review.to_excel(
        writer,
        sheet_name="Can_xem_xet",
        index=False
    )


# ==================================================
# 10. IN KET QUA
# ==================================================

print("\n========== KET QUA PHAN LOAI V3 ==========")

print("Tong so tin nha TP.HCM:", len(hcm))

print("\nThong ke:")
print(summary.to_string(index=False))

print("\nDa xuat file:", OUTPUT_PATH)

print("\nHOAN THANH PHAN LOAI V3!")
