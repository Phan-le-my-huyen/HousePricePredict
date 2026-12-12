from pathlib import Path
import re
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import (
    GroupKFold,
    GroupShuffleSplit,
    cross_val_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_data.csv"
MODEL_PATH = BASE_DIR / "machine_learning" / "saved_model.joblib"
EVAL_CSV_PATH = BASE_DIR / "reports" / "model_evaluation.csv"
EVAL_MD_PATH = BASE_DIR / "reports" / "model_evaluation.md"

NUM_FEATURES = [
    "area", "bedrooms", "bathrooms", "floors", "frontage_width",
    "tong_so_phong", "dien_tich_san"
]
CAT_FEATURES = ["district", "ward"]
ALL_FEATURES = NUM_FEATURES + CAT_FEATURES


def normalize_ward(val) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "NO INFO"
    text = str(val).strip()
    match = re.match(r"^(?:phường|p\.?)\s*0*(\d+)$", text, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    text = re.sub(r"^(?:phường|p\.?)\s+", "", text, flags=re.IGNORECASE).strip()
    return text if text else "NO INFO"


def prepare_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=dataframe.index)
    out["area"] = pd.to_numeric(dataframe["area"], errors="coerce")
    out["bedrooms"] = pd.to_numeric(dataframe.get("bedrooms"), errors="coerce")
    out["bathrooms"] = pd.to_numeric(dataframe.get("bathrooms"), errors="coerce")
    out["floors"] = pd.to_numeric(dataframe.get("floors"), errors="coerce")
    out["frontage_width"] = pd.to_numeric(dataframe.get("frontage_width"), errors="coerce")

    out["tong_so_phong"] = out["bedrooms"].fillna(0) + out["bathrooms"].fillna(0)
    out.loc[out["bedrooms"].isna() & out["bathrooms"].isna(), "tong_so_phong"] = np.nan
    out["dien_tich_san"] = out["area"] * out["floors"]

    out["district"] = dataframe["district"].fillna("NO INFO").astype(str).str.strip()
    out["ward"] = dataframe["ward"].apply(normalize_ward)
    return out


def build_pipeline(regressor):
    num_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="NO INFO")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", num_transformer, NUM_FEATURES),
            ("cat", cat_transformer, CAT_FEATURES),
        ]
    )
    full_pipe = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", regressor),
    ])
    return TransformedTargetRegressor(
        regressor=full_pipe,
        func=np.log1p,
        inverse_func=np.expm1,
    )


def train_and_evaluate():
    print("Dang doc du lieu...")

    df = pd.read_csv(DATA_PATH).dropna(
        subset=["price", "area"]
    ).copy()

    X = prepare_features(df).reset_index(drop=True)
    y = df["price"].reset_index(drop=True)

    # 1. Tao nhom cac ban ghi co dac trung giong nhau
    groups = pd.util.hash_pandas_object(
        X[ALL_FEATURES],
        index=False
    ).to_numpy()

    # 2. Chia Train/Test theo nhom
    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.2,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(X, y, groups=groups)
    )

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    groups_train = groups[train_idx]
    groups_test = groups[test_idx]

    overlap = len(
        set(groups_train) & set(groups_test)
    )

    if overlap != 0:
        raise RuntimeError("Train/Test bi trung nhom!")

    print(f"Train: {len(X_train)}")
    print(f"Test: {len(X_test)}")
    print(f"So nhom trung lap: {overlap}")

    # 3. Khoi tao ba mo hinh
    models = {
        "LinearRegression": build_pipeline(
            LinearRegression()
        ),

        "DecisionTreeRegressor": build_pipeline(
            DecisionTreeRegressor(
                max_depth=14,
                min_samples_leaf=10,
                random_state=42
            )
        ),

        "RandomForestRegressor": build_pipeline(
            RandomForestRegressor(
                n_estimators=120,
                max_depth=20,
                n_jobs=-1,
                random_state=42
            )
        ),
    }

    # 4. Cross-Validation tren tap Train
    cv = GroupKFold(n_splits=5)

    eval_records = []
    best_cv_rmse = float("inf")
    best_model_name = None

    for name, model in models.items():

        print(f"\nDang danh gia CV: {name}")

        nmse = cross_val_score(
            model,
            X_train,
            y_train,
            groups=groups_train,
            cv=cv,
            scoring="neg_mean_squared_error",
            n_jobs=1,
            error_score="raise"
        )

        cv_rmse = float(np.mean(np.sqrt(-nmse)))

        if not np.isfinite(cv_rmse):
            raise RuntimeError(
                f"CV RMSE khong hop le: {name}"
            )

        print(f"CV RMSE: {cv_rmse / 1e9:.3f} ty VND")

        eval_records.append({
            "Model": name,
            "CV_RMSE (Tỷ VND)": round(cv_rmse / 1e9, 3),
            "Test_MAE (Tỷ VND)": None,
            "Test_RMSE (Tỷ VND)": None,
            "Test_R2": None,
            "Test_MAE (VND)": None,
            "Test_RMSE (VND)": None,
        })

        # Chon mo hinh dua tren CV, khong dung tap Test
        if cv_rmse < best_cv_rmse:
            best_cv_rmse = cv_rmse
            best_model_name = name

    # 5. Huan luyen mo hinh duoc chon
    best_model = models[best_model_name]

    print(f"\nMo hinh duoc chon: {best_model_name}")
    print("Dang huan luyen mo hinh cuoi cung...")

    best_model.fit(X_train, y_train)

    # 6. Danh gia mo hinh duoc chon tren tap Test
    y_pred = best_model.predict(X_test)

    if not np.isfinite(y_pred).all():
        raise RuntimeError("Gia du doan khong hop le!")

    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(
        mean_squared_error(y_test, y_pred)
    )
    r2 = r2_score(y_test, y_pred)

    for record in eval_records:
        if record["Model"] == best_model_name:
            record.update({
                "Test_MAE (Tỷ VND)": round(mae / 1e9, 3),
                "Test_RMSE (Tỷ VND)": round(rmse / 1e9, 3),
                "Test_R2": round(r2, 4),
                "Test_MAE (VND)": round(mae, 0),
                "Test_RMSE (VND)": round(rmse, 0),
            })

    # 7. Luu mo hinh
    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        {
            "model": best_model,
            "model_name": best_model_name,
            "feature_columns": ALL_FEATURES,
        },
        MODEL_PATH,
        compress=3
    )

    # 8. Xuat bao cao CSV
    eval_df = pd.DataFrame(eval_records)

    EVAL_CSV_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    eval_df.to_csv(
        EVAL_CSV_PATH,
        index=False,
        encoding="utf-8-sig"
    )

    # 9. Xuat bao cao Markdown
    report_lines = [
        "# Báo cáo đánh giá mô hình Machine Learning",
        "",
        "## 1. Thiết lập huấn luyện",
        "",
        f"- Tổng số bản ghi: {len(X):,}",
        f"- Tập Train: {len(X_train):,}",
        f"- Tập Test: {len(X_test):,}",
        "- Phương pháp chia: GroupShuffleSplit.",
        "- Tỷ lệ chia mục tiêu: 80/20.",
        "- Random state: 42.",
        "- Cross-Validation: GroupKFold, 5 folds.",
        f"- Số nhóm Train: {len(set(groups_train)):,}",
        f"- Số nhóm Test: {len(set(groups_test)):,}",
        f"- Số nhóm trùng Train/Test: {overlap}",
        "- Biến mục tiêu: price (VND).",
        f"- Đặc trưng: {', '.join(ALL_FEATURES)}.",
        "",
        "## 2. Kết quả Cross-Validation",
        "",
        "| Mô hình | CV RMSE (tỷ VND) |",
        "|---|---:|",
    ]

    for record in eval_records:
        name = record["Model"]
        score = record["CV_RMSE (Tỷ VND)"]

        report_lines.append(
            f"| {name} | {score:.3f} |"
        )

    report_lines.extend([
        "",
        "## 3. Mô hình được lựa chọn",
        "",
        f"- Mô hình: {best_model_name}.",
        "- Tiêu chí: CV RMSE thấp nhất trên tập Train.",
        "",
        "## 4. Kết quả trên tập Test",
        "",
        "| Chỉ số | Kết quả |",
        "|---|---:|",
        f"| MAE (tỷ VND) | {mae / 1e9:.3f} |",
        f"| RMSE (tỷ VND) | {rmse / 1e9:.3f} |",
        f"| R² | {r2:.4f} |",
        "",
        "## 5. Nhận xét",
        "",
        "Tập Test chỉ được sử dụng để đánh giá "
        "mô hình đã được lựa chọn bằng Cross-Validation.",
        "",
        "Các bản ghi có đặc trưng giống nhau được "
        "đưa vào cùng một nhóm để hạn chế rò rỉ dữ liệu.",
        "",
        "Do dữ liệu không có mã định danh bất động sản, "
        "chưa thể loại trừ hoàn toàn các tin đăng lại.",
        "",
        "Giá dự đoán chỉ mang tính tham khảo, "
        "không phải giá giao dịch thực tế.",
    ])

    EVAL_MD_PATH.write_text(
        "\n".join(report_lines) + "\n",
        encoding="utf-8"
    )

    # 10. Hien thi ket qua
    print("\n===== KET QUA CUOI CUNG =====")
    print(f"Mo hinh: {best_model_name}")
    print(f"MAE: {mae / 1e9:.3f} ty VND")
    print(f"RMSE: {rmse / 1e9:.3f} ty VND")
    print(f"R2: {r2:.4f}")

    print("\nDa luu mo hinh:")
    print(MODEL_PATH)

    print("\nDa luu bao cao:")
    print(EVAL_CSV_PATH)
    print(EVAL_MD_PATH)


if __name__ == "__main__":
    train_and_evaluate()
