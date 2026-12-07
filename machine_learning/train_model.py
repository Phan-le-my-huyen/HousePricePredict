from pathlib import Path
import re
from statistics import mean
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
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
    df = pd.read_csv(DATA_PATH).dropna(subset=["price", "area"]).copy()
    X = prepare_features(df)
    y = df["price"].copy()

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        "LinearRegression": build_pipeline(LinearRegression()),
        "DecisionTreeRegressor": build_pipeline(
            DecisionTreeRegressor(max_depth=14, min_samples_leaf=10, random_state=42)
        ),
        "RandomForestRegressor": build_pipeline(
            RandomForestRegressor(n_estimators=120, max_depth=20, n_jobs=-1, random_state=42)
        ),
    }

    cv = KFold(n_splits=5, shuffle=True, random_state=37)
    eval_records = []
    best_model = None
    best_model_name = ""
    best_r2 = -float("inf")

    for name, model in models.items():
        nmse = cross_val_score(model, X_train, y_train, cv=cv, scoring="neg_mean_squared_error", n_jobs=-1)
        cv_rmse = mean(np.sqrt(-nmse))

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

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
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": best_model, "model_name": best_model_name, "feature_columns": ALL_FEATURES},
        MODEL_PATH,
    )
    EVAL_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    eval_df.to_csv(EVAL_CSV_PATH, index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    train_and_evaluate()