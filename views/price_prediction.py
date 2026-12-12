
from pathlib import Path
from html import escape

import streamlit as st
import pandas as pd

from database.database import save_prediction

from machine_learning.predict import (
    predict_price,
    get_model_name
)


# =====================================================
# 1. CẤU HÌNH DỮ LIỆU
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "cleaned_data.csv"
)


@st.cache_data
def load_reference_data():
    """Đọc dữ liệu tham khảo của mô hình."""

    if not DATA_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(DATA_PATH)


def get_options(df, column, default):
    """Lấy danh sách lựa chọn hợp lệ."""

    if column not in df.columns:
        return default

    values = (
        df[column]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    values = [
        value for value in values
        if value and value != "NO INFO"
    ]

    return sorted(values) if values else default


# =====================================================
# 2. HÀM HỖ TRỢ HIỂN THỊ
# =====================================================

def format_number(value, decimals=0):

    return (
        f"{value:,.{decimals}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def format_optional(value, unit=""):

    if value is None:
        return "Chưa rõ"

    if isinstance(value, float):
        value = format_number(value, 1)

    return f"{value}{unit}"


def go_to_history():

    st.session_state["menu_page"] = (
        "Lịch sử dự đoán"
    )


# =====================================================
# 3. FORM NHẬP THÔNG TIN
# =====================================================

def render_prediction_form(df):

    st.subheader("Thông tin bất động sản")

    provinces = get_options(
        df,
        "province",
        ["TP. Hồ Chí Minh"]
    )

    districts = get_options(
        df,
        "district",
        ["Quận 1", "Quận 3", "Quận 5"]
    )

    house_types = get_options(
        df,
        "house_type",
        ["Nhà"]
    )

    # Quận nằm ngoài form để danh sách phường
    # được cập nhật ngay khi thay đổi quận.

    district = st.selectbox(
        "Quận / Huyện",
        districts,
        key="prediction_district",
        help=(
            "Danh sách khu vực được lấy "
            "từ dữ liệu tham khảo của mô hình."
        )
    )

    wards = []

    if {"district", "ward"}.issubset(df.columns):

        ward_df = df[
            df["district"]
            .astype("string")
            .str.strip()
            .eq(district)
            .fillna(False)
        ]

        wards = get_options(
            ward_df,
            "ward",
            []
        )

    ward_options = ["NO INFO"] + wards

    ward_key = "prediction_ward"

    if st.session_state.get(
        ward_key, "NO INFO"
    ) not in ward_options:

        st.session_state[ward_key] = "NO INFO"

    # =================================================
    # FORM DỰ ĐOÁN
    # =================================================

    with st.form("house_prediction_form"):

        st.markdown(
            '<div class="hp-section-title">'
            '01. Vị trí bất động sản'
            '</div>',
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        with col1:

            province = st.selectbox(
                "Tỉnh / Thành phố",
                provinces,
                disabled=len(provinces) == 1
            )

        with col2:

            ward = st.selectbox(
                "Phường / Xã",
                ward_options,
                format_func=lambda value: (
                    "Chưa có thông tin"
                    if value == "NO INFO"
                    else value
                ),
                key=ward_key
            )

        street = st.text_input(
            "Tên đường",
            placeholder="Ví dụ: Nguyễn Văn Linh"
        )

        st.divider()

        st.markdown(
            '<div class="hp-section-title">'
            '02. Đặc điểm căn nhà'
            '</div>',
            unsafe_allow_html=True
        )

        col3, col4 = st.columns(2)

        with col3:

            house_type = st.selectbox(
                "Loại bất động sản",
                house_types
            )

        with col4:

            area = st.number_input(
                "Diện tích (m²)",
                min_value=10.0,
                max_value=1000.0,
                value=80.0,
                step=1.0
            )

        col5, col6 = st.columns(2)

        with col5:

            bedrooms = st.number_input(
                "Số phòng ngủ",
                min_value=0,
                max_value=30,
                value=3,
                step=1
            )

        with col6:

            bathrooms = st.number_input(
                "Số phòng vệ sinh",
                min_value=0,
                max_value=30,
                value=2,
                step=1
            )

        col7, col8 = st.columns(2)

        with col7:

            floors = st.number_input(
                "Số tầng",
                min_value=0,
                max_value=30,
                value=2,
                step=1
            )

        with col8:

            frontage_width = st.number_input(
                "Mặt tiền (m)",
                min_value=0.0,
                max_value=100.0,
                value=4.0,
                step=0.5
            )

        st.caption(
            "Nhập 0 nếu chưa biết số phòng, "
            "số tầng hoặc chiều rộng mặt tiền."
        )

        st.caption(
            "Tên đường và loại nhà được lưu "
            "để tham khảo, không trực tiếp "
            "tham gia dự đoán."
        )

        submitted = st.form_submit_button(
            "Dự đoán giá nhà →",
            type="primary",
            width="stretch"
        )

    house_info = {
        "province": province,
        "district": district,
        "ward": (
            None
            if ward == "NO INFO"
            else ward
        ),
        "house_type": house_type,
        "street": street.strip() or None,
        "area": area,
        "bedrooms": bedrooms or None,
        "bathrooms": bathrooms or None,
        "floors": floors or None,
        "frontage_width": frontage_width or None
    }

    return submitted, house_info


# =====================================================
# 4. XỬ LÝ DỰ ĐOÁN VÀ LƯU LỊCH SỬ
# =====================================================

def process_prediction(house_info):

    st.session_state.pop(
        "prediction_result",
        None
    )

    try:

        with st.spinner(
            "Đang phân tích và dự đoán giá nhà..."
        ):

            price = predict_price(house_info)

            model_name = get_model_name()

    except Exception as error:

        st.error(
            f"Không thể dự đoán: {error}"
        )
        return

    result = {
        "price": price,
        "model_name": model_name,
        "house_info": house_info.copy(),
        "history_saved": False,
        "history_error": None
    }

    # Chỉ lưu lịch sử khi thực hiện
    # một yêu cầu dự đoán mới.

    try:

        save_prediction(
            house_info,
            price,
            model_name
        )

        result["history_saved"] = True

    except Exception as error:

        result["history_error"] = str(error)

    st.session_state["prediction_result"] = result


# =====================================================
# 5. TRẠNG THÁI CHƯA DỰ ĐOÁN
# =====================================================

def render_empty_result():

    st.subheader("Kết quả dự đoán")

    st.markdown(
        '<div class="hp-card" '
        'style="text-align:center;padding:30px 20px;">'
        '<div style="font-size:40px;margin-bottom:10px;">'
        '🏡'
        '</div>'
        '<div class="hp-section-title">'
        'Chưa có kết quả dự đoán'
        '</div>'
        '<div class="hp-description">'
        'Nhập thông tin bất động sản và nhấn '
        'Dự đoán giá nhà để nhận kết quả ước tính.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hp-information">'
        '<b>Hướng dẫn sử dụng</b><br>'
        '1. Chọn khu vực bất động sản.<br>'
        '2. Nhập diện tích và đặc điểm căn nhà.<br>'
        '3. Nhấn Dự đoán giá nhà.<br>'
        '4. Xem kết quả và lịch sử dự đoán.'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================================
# 6. THÔNG TIN CĂN NHÀ ĐÃ DỰ ĐOÁN
# =====================================================

def render_house_summary(house_info):

    with st.container(border=True):

        st.markdown(
            "**Thông tin bất động sản đã dự đoán**"
        )

        information = [
            (
                "Diện tích",
                format_optional(
                    house_info.get("area"),
                    " m²"
                )
            ),
            (
                "Phòng ngủ",
                format_optional(
                    house_info.get("bedrooms")
                )
            ),
            (
                "Phòng vệ sinh",
                format_optional(
                    house_info.get("bathrooms")
                )
            ),
            (
                "Số tầng",
                format_optional(
                    house_info.get("floors")
                )
            ),
            (
                "Mặt tiền",
                format_optional(
                    house_info.get("frontage_width"),
                    " m"
                )
            ),
            (
                "Loại nhà",
                house_info.get("house_type")
                or "Chưa rõ"
            )
        ]

        for label, value in information:

            left, right = st.columns([1, 1])

            with left:

                st.caption(label)

            with right:

                st.text(str(value))

        st.divider()

        address = ", ".join(
            str(value)
            for value in [
                house_info.get("street"),
                house_info.get("ward"),
                house_info.get("district"),
                house_info.get("province")
            ]
            if value
        )

        st.caption("Địa chỉ")

        st.text(
            address or "Chưa có thông tin"
        )


# =====================================================
# 7. HIỂN THỊ KẾT QUẢ DỰ ĐOÁN
# =====================================================

def render_prediction_result():

    result = st.session_state.get(
        "prediction_result"
    )

    if not isinstance(result, dict):

        render_empty_result()
        return

    price = result["price"]

    model_name = result["model_name"]

    house_info = result["house_info"]

    price_billion = format_number(
        price / 1e9,
        2
    )

    price_vnd = format_number(price)

    safe_model_name = escape(
        str(model_name)
    )

    st.subheader("Kết quả dự đoán")

    # Sử dụng HTML nối chuỗi để tránh
    # lỗi hiển thị thành khối code Markdown.

    st.markdown(
        '<div class="hp-result-card">'
        '<div class="hp-result-label">'
        'GIÁ RAO BÁN ƯỚC TÍNH'
        '</div>'
        '<div class="hp-result-value">'
        f'{price_billion} tỷ'
        '</div>'
        '<div class="hp-result-caption">'
        f'{price_vnd} VND'
        '</div>'
        '<hr style="border:0;'
        'border-top:1px solid #79A99E;'
        'margin:16px 0;">'
        '<div class="hp-result-caption">'
        f'Mô hình: {safe_model_name}'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    if result["history_saved"]:

        st.success(
            "Đã lưu vào lịch sử dự đoán."
        )

        st.button(
            "Xem lịch sử dự đoán →",
            width="stretch",
            on_click=go_to_history
        )

    else:

        st.warning(
            "Dự đoán thành công nhưng "
            "chưa lưu được lịch sử."
        )

        if result["history_error"]:

            st.caption(
                result["history_error"]
            )

    render_house_summary(house_info)

    st.caption(
        "Thông tin và kết quả trên tương ứng "
        "với lần dự đoán gần nhất."
    )

    st.markdown(
        '<div class="hp-information">'
        '<b>Lưu ý</b><br>'
        'Giá dự đoán chỉ mang tính tham khảo, '
        'không phải giá giao dịch thực tế '
        'và không thay thế hoạt động thẩm định giá.'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================================
# 8. GIAO DIỆN CHÍNH
# =====================================================

def render_price_prediction():

    st.markdown(
        '<div class="breadcrumb">'
        'HOUSE PRICE / DỰ ĐOÁN GIÁ NHÀ'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="prediction-title">'
        'Dự đoán giá nhà'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="prediction-description">'
        'Ước tính giá rao bán bất động sản '
        'tại TP. Hồ Chí Minh bằng mô hình '
        'Machine Learning.'
        '</div>',
        unsafe_allow_html=True
    )

    try:

        df = load_reference_data()

    except Exception as error:

        st.warning(
            f"Không thể đọc dữ liệu tham khảo: {error}"
        )

        df = pd.DataFrame()

    if df.empty:

        st.warning(
            "Chưa có dữ liệu tham khảo. "
            "Bạn vẫn có thể sử dụng "
            "các lựa chọn mặc định."
        )

    # Chia giao diện thành hai khu vực.

    form_column, result_column = st.columns(
        [1.6, 1],
        gap="large"
    )

    with form_column:

        submitted, house_info = (
            render_prediction_form(df)
        )

        if submitted:

            process_prediction(house_info)

    with result_column:

        render_prediction_result()

    # Footer

    st.markdown(
        '<div class="footer">'
        'HOUSE PRICE &nbsp; / &nbsp; '
        'Dự đoán giá nhà'
        '<span style="float:right;">'
        'Python · Machine Learning · SQLite'
        '</span>'
        '</div>',
        unsafe_allow_html=True
    )
