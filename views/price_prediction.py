
from pathlib import Path
import datetime

import streamlit as st
import pandas as pd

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

    st.caption(
        "Vui lòng cung cấp thông tin căn nhà cần dự đoán."
    )

    with st.form("house_prediction_form"):

        # Vị trí

        st.markdown("**1. Vị trí bất động sản**")

        col1, col2 = st.columns(2)

        with col1:
            province = st.selectbox(
                "Tỉnh / Thành phố",
                provinces
            )

            district = st.selectbox(
                "Quận / Huyện",
                districts
            )

        with col2:
            ward = st.text_input(
                "Phường / Xã",
                placeholder="Ví dụ: Phường 5"
            )

            street = st.text_input(
                "Tên đường",
                placeholder="Ví dụ: Nguyễn Trãi"
            )

        st.divider()

        # Đặc điểm căn nhà

        st.markdown("**2. Đặc điểm căn nhà**")

        col3, col4 = st.columns(2)

        with col3:
            house_type = st.selectbox(
                "Loại bất động sản",
                house_types
            )

            area = st.number_input(
                "Diện tích (m²)",
                min_value=1.0,
                max_value=1000.0,
                value=80.0,
                step=1.0
            )

            frontage_width = st.number_input(
                "Chiều rộng mặt tiền (m)",
                min_value=0.0,
                max_value=100.0,
                value=4.0,
                step=0.5
            )

        with col4:
            bedrooms = st.number_input(
                "Số phòng ngủ",
                min_value=0,
                max_value=30,
                value=3,
                step=1
            )

            bathrooms = st.number_input(
                "Số phòng tắm",
                min_value=0,
                max_value=30,
                value=2,
                step=1
            )

            floors = st.number_input(
                "Số tầng",
                min_value=1,
                max_value=30,
                value=2,
                step=1
            )

        st.divider()

        submitted = st.form_submit_button(
            "DỰ ĐOÁN GIÁ NHÀ",
            use_container_width=True,
            type="primary"
        )

    # ======================================
    # 4. XỬ LÝ THÔNG TIN ĐẦU VÀO
    # ======================================

    if submitted:

        if not ward.strip() or not street.strip():
            st.warning(
                "Vui lòng nhập đầy đủ phường/xã và tên đường."
            )

        else:
            house_info = {
                "province": province,
                "district": district,
                "ward": ward.strip(),
                "house_type": house_type,
                "street": street.strip(),
                "area": area,
                "bedrooms": bedrooms,
                "bathrooms": bathrooms,
                "floors": floors,
                "frontage_width": frontage_width
            }

            st.session_state["house_prediction_input"] = house_info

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

       

# Sau khi tích hợp mô hình:
#
# predicted_price = model.predict(input_data)
#
# save_prediction_history(
#     house_info,
#     predicted_price
# )
#
# st.success(
#     f"Giá nhà dự đoán: {predicted_price:,.0f} VNĐ"
# )
        
