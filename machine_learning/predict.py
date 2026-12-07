from pathlib import Path
import re
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "machine_learning" / "saved_model.joblib"

_ARTIFACT = None


def _get_artifact() -> dict:
    global _ARTIFACT
    if _ARTIFACT is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Không tìm thấy {MODEL_PATH}. Hãy chạy 'python -m machine_learning.train_model' trước."
            )
        _ARTIFACT = joblib.load(MODEL_PATH)
    return _ARTIFACT


def _normalize_ward(val) -> str:
    if val is None or str(val).strip() == "":
        return "NO INFO"
    text = str(val).strip()
    match = re.match(r"^(?:phường|p\.?)\s*0*(\d+)$", text, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    text = re.sub(r"^(?:phường|p\.?)\s+", "", text, flags=re.IGNORECASE).strip()
    return text if text else "NO INFO"


def predict_price(input_data: dict) -> float:
    """Nhận dictionary house_info từ Streamlit UI và trả về giá dự đoán (VND)."""
    if not isinstance(input_data, dict):
        raise ValueError("input_data phải là dictionary.")

    area = float(input_data.get("area", 0))
    if area <= 0:
        raise ValueError("Diện tích phải lớn hơn 0 m².")

    artifact = _get_artifact()
    pipeline = artifact["full_pipeline"]
    model = artifact["model"]

    def _to_float_or_nan(val):
        if val is None or val == "":
            return np.nan
        num = float(val)
        return np.nan if num <= 0 else num

    row = {
        "area": area,
        "bedrooms": _to_float_or_nan(input_data.get("bedrooms")),
        "bathrooms": _to_float_or_nan(input_data.get("bathrooms")),
        "floors": _to_float_or_nan(input_data.get("floors")),
        "frontage_width": _to_float_or_nan(input_data.get("frontage_width")),
        "district": str(input_data.get("district") or "NO INFO").strip(),
        "ward": _normalize_ward(input_data.get("ward")),
    }

    input_df = pd.DataFrame([row])
    processed = pipeline.transform(input_df)
    pred_vnd = model.predict(processed)[0]
    return float(max(0.0, pred_vnd))


def get_model_name() -> str:
    return _get_artifact().get("model_name", "RandomForestRegressor")