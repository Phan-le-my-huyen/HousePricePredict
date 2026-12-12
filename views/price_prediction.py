
from pathlib import Path
import datetime

import streamlit as st
import pandas as pd

from database.database import save_prediction
from machine_learning.predict import predict_price, get_model_name

# ==========================================
# 1. CẤU HÌNH VÀ ĐỌC DỮ LIỆU
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_data.csv"


@st.cache_data
def load_reference_data():
    """Đọc dữ liệu để lấy danh sách khu vực và loại nhà."""

    if not DATA_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(DATA_PATH)


def get_options(df, column, default):
    """Lấy danh sách lựa chọn từ dữ liệu."""

    if column not in df.columns:
        return default

    values = (
        df[column]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    return sorted(values) if values else default

# ==========================================
# HÀM LƯU LỊCH SỬ DỰ ĐOÁN
# ==========================================

def save_prediction_history(house_info, predicted_price):

    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []

    record = {
        "created_at": datetime.datetime.now().strftime(
            "%d/%m/%Y %H:%M:%S"
        ),
        "province": house_info["province"],
        "district": house_info["district"],
        "ward": house_info["ward"],
        "street": house_info["street"],
        "house_type": house_info["house_type"],
        "area": house_info["area"],
        "bedrooms": house_info["bedrooms"],
        "bathrooms": house_info["bathrooms"],
        "floors": house_info["floors"],
        "frontage_width": house_info["frontage_width"],
        "predicted_price": float(predicted_price)
    }

    st.session_state["prediction_history"].append(record)


# ==========================================
# 2. GIAO DIỆN DỰ ĐOÁN GIÁ NHÀ
# ==========================================

def render_price_prediction():

    st.markdown("""
        <style>
        .prediction-title {
            color: #183D3D;
            font-size: 30px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .prediction-description {
            color: #819391;
            font-size: 14px;
            margin-bottom: 25px;
        }

        .section-heading {
            color: #183D3D;
            font-size: 20px;
            font-weight: 700;
            margin-top: 10px;
        }

        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid #E5ECEA;
            padding: 17px;
            border-radius: 12px;
        }

        div[data-testid="stForm"] {
            background: white;
            padding: 22px;
            border: 1px solid #E5ECEA;
            border-radius: 14px;
        }

        </style>
    """, unsafe_allow_html=True)

    # Tiêu đề

    st.markdown(
        '<div class="prediction-title">DỰ ĐOÁN GIÁ NHÀ</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="prediction-description">'
        'Nhập thông tin bất động sản để chuẩn bị dự đoán giá nhà '
        'bằng mô hình Machine Learning.'
        '</div>',
        unsafe_allow_html=True
    )

    # Đọc dữ liệu tham khảo

    try:
        df = load_reference_data()
    except Exception as e:
        st.error(f"Không thể đọc dữ liệu tham khảo: {e}")
        df = pd.DataFrame()

    if df.empty:
        st.warning(
            "Chưa tìm thấy dữ liệu tham khảo. "
            "Bạn vẫn có thể nhập thông tin bằng các lựa chọn mặc định."
        )

    # Lấy danh sách lựa chọn

    provinces = get_options(
        df, "province", ["TP. Hồ Chí Minh"]
    )

    districts = get_options(
        df, "district", ["Quận 1", "Quận 3", "Quận 5"]
    )

    house_types = get_options(
        df, "house_type", ["Nhà"]
    )

    # ======================================
    # 3. FORM NHẬP THÔNG TIN
    # ======================================
    st.markdown(
        '<div class="section-heading">Thông tin bất động sản</div>',
        unsafe_allow_html=True
    )

    district = st.selectbox("Quận / Huyện", districts)
    wards = []
    if not df.empty:
        wards = sorted(df.loc[df["district"] == district, "ward"].dropna().astype(str).unique())

    with st.form("house_prediction_form"):
        st.markdown("**1. Vị trí bất động sản**")
        col1, col2 = st.columns(2)
        with col1:
            province = st.selectbox("Tỉnh / Thành phố", provinces)
        with col2:
            ward = st.selectbox("Phường / Xã", wards or ["NO INFO"])
            street = st.text_input("Tên đường", placeholder="Ví dụ: Nguyễn Trãi")

        st.divider()
        st.markdown("**2. Đặc điểm căn nhà**")
        col3, col4 = st.columns(2)
        with col3:
            house_type = st.selectbox("Loại bất động sản", house_types)
            area = st.number_input("Diện tích (m²)", 1.0, 1000.0, 80.0, 1.0)
            frontage_width = st.number_input("Chiều rộng mặt tiền (m)", 0.0, 100.0, 4.0, 0.5)
        with col4:
            bedrooms = st.number_input("Số phòng ngủ", 0, 30, 3)
            bathrooms = st.number_input("Số phòng tắm", 0, 30, 2)
            floors = st.number_input("Số tầng", 1, 30, 2)

        submitted = st.form_submit_button(
            "DỰ ĐOÁN GIÁ NHÀ",
            use_container_width=True,
            type="primary"
        )


    # ======================================
    # 4. XỬ LÝ THÔNG TIN ĐẦU VÀO
    # ======================================
    if submitted:
        st.session_state.pop("prediction_result", None)
        house_info = {
            "province": province,
            "district": district,
            "ward": ward,
            "house_type": house_type,
            "street": street.strip(),
            "area": area,
            "bedrooms": bedrooms or None,
            "bathrooms": bathrooms or None,
            "floors": floors,
            "frontage_width": frontage_width or None
        }

        try:
            with st.spinner("Đang dự đoán..."):
                price = predict_price(house_info)
                model_name = get_model_name()
        except Exception as error:
            st.error(f"Không thể dự đoán: {error}")
        else:
            st.session_state["prediction_result"] = (price, model_name)
            try:
                save_prediction(house_info, price, model_name)
                st.success("Đã lưu vào lịch sử dự đoán.")
            except Exception as error:
                st.warning(f"Chưa lưu được lịch sử: {error}")

    if "prediction_result" in st.session_state:
        price, model_name = st.session_state["prediction_result"]
        st.metric("Giá ước tính tham khảo", f"{price / 1e9:,.2f} tỷ đồng")
        st.caption(f"{price:,.0f} VND · Mô hình: {model_name}")
        st.warning("Giá chỉ mang tính tham khảo, không thay thế thẩm định giá.")

    # ======================================
    # 5. HIỂN THỊ THÔNG TIN ĐÃ NHẬP
    # ======================================

    if "house_prediction_input" in st.session_state:

        house_info = st.session_state[
            "house_prediction_input"
        ]

        st.divider()

        st.markdown(
            '<div class="section-heading">'
            'Thông tin căn nhà đã nhập'
            '</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Diện tích",
                f"{house_info['area']:.1f} m²"
            )

        with col2:
            st.metric(
                "Phòng ngủ",
                house_info["bedrooms"]
            )

        with col3:
            st.metric(
                "Số tầng",
                house_info["floors"]
            )

        st.write("**Địa chỉ:**")
        st.write(
            f"{house_info['street']}, "
            f"{house_info['ward']}, "
            f"{house_info['district']}, "
            f"{house_info['province']}"
        )

        st.write(
            f"**Loại nhà:** {house_info['house_type']}"
        )

        st.info(
            "Giao diện đã nhận thông tin thành công. "
            "Chức năng tính giá thực tế sẽ được kích hoạt "
            "sau khi tích hợp mô hình Machine Learning."
        )

       

  
