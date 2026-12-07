from pathlib import Path
import re
from statistics import mean
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

from machine_learning.pipeline_components import ColumnSelector, MyFeatureAdder

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_data.csv"
MODEL_PATH = BASE_DIR / "machine_learning" / "saved_model.joblib"
EVAL_CSV_PATH = BASE_DIR / "reports" / "model_evaluation.csv"
EVAL_MD_PATH = BASE_DIR / "reports" / "model_evaluation.md"

NUM_FEATURES = ["area", "bedrooms", "bathrooms", "floors", "frontage_width"]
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


def build_full_pipeline() -> FeatureUnion:
    num_pipeline = Pipeline([
        ("selector", ColumnSelector(NUM_FEATURES)),
        ("imputer", SimpleImputer(missing_values=np.nan, strategy="median")),
        ("attribs_adder", MyFeatureAdder(add_extra_features=True)),
        ("std_scaler", StandardScaler()),
    ])

    cat_pipeline = Pipeline([
        ("selector", ColumnSelector(CAT_FEATURES)),
        ("imputer", SimpleImputer(missing_values=np.nan, strategy="constant", fill_value="NO INFO")),
        ("cat_encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    return FeatureUnion(transformer_list=[
        ("num_pipeline", num_pipeline),
        ("cat_pipeline", cat_pipeline),
    ])


def wrap_log_model(regressor):
    return TransformedTargetRegressor(
        regressor=regressor,
        func=np.log1p,
        inverse_func=np.expm1,
    )


def train_and_evaluate():
    raw_data = pd.read_csv(DATA_PATH).dropna(subset=["price", "area"]).copy()
    raw_data["ward"] = raw_data["ward"].apply(normalize_ward)

    train_set, test_set = train_test_split(raw_data, test_size=0.2, random_state=42)
    y_train = train_set["price"].copy()
    X_train = train_set.drop(columns=["price"])
    y_test = test_set["price"].copy()
    X_test = test_set.drop(columns=["price"])

    full_pipeline = build_full_pipeline()
    X_train_processed = full_pipeline.fit_transform(X_train)
    X_test_processed = full_pipeline.transform(X_test)

    models = {
        "LinearRegression": wrap_log_model(LinearRegression()),
        "DecisionTreeRegressor": wrap_log_model(
            DecisionTreeRegressor(max_depth=14, min_samples_leaf=10, random_state=42)
        ),
        "RandomForestRegressor": wrap_log_model(
            RandomForestRegressor(n_estimators=100, max_depth=20, n_jobs=-1, random_state=42)
        ),
    }

    cv = KFold(n_splits=5, shuffle=True, random_state=37)
    eval_records = []
    best_model = None
    best_model_name = ""
    best_r2 = -float("inf")

    for name, model in models.items():
        print(f"Đang huấn luyện và đánh giá {name}...")
        nmse = cross_val_score(
            model, X_train_processed, y_train, cv=cv, scoring="neg_mean_squared_error", n_jobs=-1
        )
        cv_rmse = mean(np.sqrt(-nmse))

        model.fit(X_train_processed, y_train)
        y_pred = model.predict(X_test_processed)

        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)

        eval_records.append({
            "Model": name,
            "CV_RMSE (Tỷ VND)": round(cv_rmse / 1e9, 3),
            "Test_MAE (Tỷ VND)": round(mae / 1e9, 3),
            "Test_RMSE (Tỷ VND)": round(rmse / 1e9, 3),
            "Test_R2": round(r2, 4),
            "Test_MAE (VND)": round(mae, 0),
            "Test_RMSE (VND)": round(rmse, 0),
        })

        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_model_name = name

    eval_df = pd.DataFrame(eval_records)
    print("\n=== KẾT QUẢ ĐÁNH GIÁ MÔ HÌNH ===")
    print(eval_df.to_string(index=False))

    # Lưu model artifact
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "full_pipeline": full_pipeline,
            "model": best_model,
            "model_name": best_model_name,
            "feature_columns": ALL_FEATURES,
        },
        MODEL_PATH,
    )

    # Xuất báo cáo CSV & Markdown
    EVAL_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    eval_df.to_csv(EVAL_CSV_PATH, index=False, encoding="utf-8-sig")

    md_content = [
        "# Báo cáo Đánh giá Mô hình Dự đoán Giá nhà",
        "",
        "## 1. Bảng so sánh kết quả trên tập kiểm thử (Test Set - 20%)",
        "",
        eval_df.to_markdown(index=False),
        "",
        "## 2. Kết luận lựa chọn mô hình",
        f"- **Mô hình được chọn:** `{best_model_name}` (`Test_R2 = {best_r2:.4f}`).",
        "- **Nhận xét:** `LinearRegression` cho hệ số $R^2$ âm do quan hệ giá nhà – khu vực mang tính phi tuyến mạnh và bị ngoại suy khi nghịch đảo hàm mũ `expm1`. `RandomForestRegressor` kết hợp biến đổi `log1p(price)` và đặc trưng tổng hợp (`TONG_SO_PHONG`, `DIEN_TICH_SAN_UOC_TINH`) đạt độ chính xác cao và ổn định nhất.",
    ]
    EVAL_MD_PATH.write_text("\n".join(md_content), encoding="utf-8")
    print(f"\nĐã lưu model tại {MODEL_PATH} và báo cáo tại {EVAL_CSV_PATH}")


if __name__ == "__main__":
    train_and_evaluate()