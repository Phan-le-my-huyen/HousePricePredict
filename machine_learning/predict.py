from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from machine_learning.train_model import prepare_features
BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "machine_learning" / "saved_model.joblib"

_ARTIFACT = None


def _get_artifact() -> dict:
    global _ARTIFACT
    if _ARTIFACT is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Không tìm thấy file mô hình tại {MODEL_PATH}.")
        _ARTIFACT = joblib.load(MODEL_PATH)
    return _ARTIFACT






def predict_price(input_data: dict) -> float:
    """
    Nhận thông tin nhà từ giao diện Streamlit
    và trả về giá dự đoán theo đơn vị VND.
    """

    if not isinstance(input_data, dict):
        raise ValueError("input_data phải là dictionary.")

    # 1. Kiểm tra diện tích
    try:
        area = float(input_data.get("area", 0))
    except (TypeError, ValueError):
        raise ValueError("Diện tích phải là số.")

    if not np.isfinite(area) or not 10 <= area <= 1000:
        raise ValueError(
            "Diện tích phải nằm trong khoảng 10 đến 1000 m²."
        )

    # 2. Chuẩn hóa thuộc tính số không bắt buộc
    def to_optional_number(value, name, maximum, integer=False):

        if value is None or pd.isna(value):
            return np.nan

        if isinstance(value, str) and not value.strip():
            return np.nan

        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name} phải là số.")

        if not np.isfinite(number):
            raise ValueError(f"{name} không hợp lệ.")

        # Giao diện dùng 0 để biểu thị chưa có thông tin
        if number == 0:
            return np.nan

        if number < 0 or number > maximum:
            raise ValueError(f"{name} nằm ngoài phạm vi hợp lệ.")

        if integer and not number.is_integer():
            raise ValueError(f"{name} phải là số nguyên.")

        return number

    # 3. Chuẩn hóa thông tin địa điểm
    def to_optional_text(value):
        if value is None or pd.isna(value):
            return np.nan

        text = str(value).strip()

        return text if text else np.nan

    # 4. Tạo dữ liệu đầu vào
    row = {
        "area": area,

        "bedrooms": to_optional_number(
            input_data.get("bedrooms"),
            "Số phòng ngủ",
            30,
            integer=True
        ),

        "bathrooms": to_optional_number(
            input_data.get("bathrooms"),
            "Số phòng vệ sinh",
            30,
            integer=True
        ),

        "floors": to_optional_number(
            input_data.get("floors"),
            "Số tầng",
            30,
            integer=True
        ),

        "frontage_width": to_optional_number(
            input_data.get("frontage_width"),
            "Chiều rộng mặt tiền",
            100
        ),

        "district": to_optional_text(
            input_data.get("district")
        ),

        "ward": to_optional_text(
            input_data.get("ward")
        ),
    }

    # 5. Sử dụng cùng hàm xử lý với lúc huấn luyện
    input_df = pd.DataFrame([row])
    input_df = prepare_features(input_df)

    # 6. Tải mô hình
    artifact = _get_artifact()

    model = artifact["model"]
    feature_columns = artifact["feature_columns"]

    input_df = input_df[feature_columns]

    # 7. Dự đoán giá nhà
    pred_vnd = float(model.predict(input_df)[0])

    if not np.isfinite(pred_vnd):
        raise RuntimeError(
            "Mô hình trả về giá dự đoán không hợp lệ."
        )

    return max(0.0, pred_vnd)


def get_model_name() -> str:
    return _get_artifact().get("model_name", "RandomForestRegressor")