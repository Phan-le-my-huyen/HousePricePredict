
import streamlit as st
import pandas as pd

from database.database import get_prediction_history


# =====================================================
# 1. CẤU HÌNH HIỂN THỊ
# =====================================================

COLUMN_NAMES = {
    "id": "ID dự đoán",
    "house_id": "ID nhà",
    "created_at": "Thời gian",
    "province": "Tỉnh/thành phố",
    "district": "Quận/huyện",
    "ward": "Phường/xã",
    "street": "Đường",
    "house_type": "Loại nhà",
    "area": "Diện tích (m²)",
    "bedrooms": "Phòng ngủ",
    "bathrooms": "Phòng vệ sinh",
    "floors": "Số tầng",
    "frontage_width": "Mặt tiền (m)",
    "predicted_price": "Giá dự đoán (tỷ)",
    "model_name": "Mô hình"
}

DISPLAY_ORDER = [
    "id",
    "created_at",
    "district",
    "ward",
    "street",
    "area",
    "predicted_price",
    "model_name",
    "house_type",
    "bedrooms",
    "bathrooms",
    "floors",
    "frontage_width",
    "province",
    "house_id"
]


# =====================================================
# 2. HÀM HỖ TRỢ
# =====================================================

def format_number(value, decimals=0):

    return (
        f"{value:,.{decimals}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def go_to_prediction():

    st.session_state["menu_page"] = (
        "Dự đoán giá nhà"
    )


def prepare_history(history):
    """Chuẩn hóa dữ liệu phục vụ hiển thị."""

    df = pd.DataFrame(history)

    if df.empty:
        return df

    if "created_at" in df.columns:

        timestamps = pd.to_datetime(
            df["created_at"],
            errors="coerce",
            utc=True
        )

        df["created_at"] = (
            timestamps
            .dt.tz_convert("Asia/Ho_Chi_Minh")
            .dt.strftime("%d/%m/%Y %H:%M:%S")
            .fillna("Chưa có thông tin")
        )

    if "predicted_price" in df.columns:

        df["predicted_price"] = pd.to_numeric(
            df["predicted_price"],
            errors="coerce"
        )

    return df


# =====================================================
# 3. THỐNG KÊ LỊCH SỬ
# =====================================================

def render_statistics(df):

    st.subheader("Thống kê lịch sử")

    if df.empty:

        average = 0
        highest = 0

    else:

        prices = pd.to_numeric(
            df["predicted_price"],
            errors="coerce"
        ).dropna()

        average = (
            prices.mean()
            if not prices.empty
            else 0
        )

        highest = (
            prices.max()
            if not prices.empty
            else 0
        )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Tổng số dự đoán",
            format_number(len(df))
        )

    with col2:

        st.metric(
            "Giá dự đoán trung bình",
            f"{format_number(average / 1e9, 2)} tỷ"
            if not df.empty else "—"
        )

    with col3:

        st.metric(
            "Giá dự đoán cao nhất",
            f"{format_number(highest / 1e9, 2)} tỷ"
            if not df.empty else "—"
        )

    st.caption(
        "Nguồn dữ liệu: SQLite · "
        "Thống kê trên toàn bộ lịch sử dự đoán."
    )


# =====================================================
# 4. TRẠNG THÁI CHƯA CÓ LỊCH SỬ
# =====================================================

def render_empty_history():

    st.markdown(
        '<div class="hp-card" '
        'style="text-align:center;padding:35px 20px;">'
        '<div style="font-size:40px;margin-bottom:12px;">'
        '🕒'
        '</div>'
        '<div class="hp-section-title">'
        'Chưa có lịch sử dự đoán'
        '</div>'
        '<div class="hp-description">'
        'Hãy thực hiện dự đoán giá nhà đầu tiên. '
        'Kết quả sẽ được lưu và hiển thị tại đây.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.button(
        "Thực hiện dự đoán",
        type="primary",
        on_click=go_to_prediction
    )


# =====================================================
# 5. TÌM KIẾM LỊCH SỬ
# =====================================================

def render_filters(df):

    with st.container(border=True):

        st.markdown("**Tra cứu lịch sử**")

        col1, col2 = st.columns([2, 1])

        with col1:

            search = st.text_input(
                "Tìm kiếm theo địa chỉ",
                placeholder=(
                    "Nhập quận, phường "
                    "hoặc tên đường..."
                ),
                key="history_search"
            )

        models = sorted(
            df["model_name"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        with col2:

            selected_model = st.selectbox(
                "Mô hình dự đoán",
                ["Tất cả"] + models,
                key="history_model"
            )

    filtered = df.copy()

    search_columns = [
        column
        for column in [
            "district",
            "ward",
            "street"
        ]
        if column in filtered.columns
    ]

    if search.strip() and search_columns:

        searchable = (
            filtered[search_columns]
            .astype("string")
            .apply(
                lambda col: col.str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
            )
            .any(axis=1)
        )

        filtered = filtered[searchable]

    if selected_model != "Tất cả":

        filtered = filtered[
            filtered["model_name"]
            == selected_model
        ]

    return filtered.copy()


# =====================================================
# 6. HIỂN THỊ BẢNG LỊCH SỬ
# =====================================================

def render_history_table(filtered):

    st.subheader("Danh sách dự đoán")

    if filtered.empty:

        st.warning(
            "Không tìm thấy lịch sử dự đoán "
            "phù hợp với điều kiện lọc."
        )

        return

    info_col, download_col = st.columns([3, 1])

    with info_col:

        st.markdown(
            f"Tìm thấy **"
            f"{format_number(len(filtered))}"
            f" kết quả** phù hợp."
        )

    with download_col:

        csv_data = filtered.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "Tải lịch sử CSV",
            data=csv_data,
            file_name="prediction_history.csv",
            mime="text/csv",
            width="stretch"
        )

    # Chỉ đổi đơn vị giá trong bảng hiển thị.
    # Không làm thay đổi dữ liệu gốc.

    display = filtered.copy()

    display["predicted_price"] = (
        display["predicted_price"] / 1e9
    ).round(2)

    ordered_columns = [
        col for col in DISPLAY_ORDER
        if col in display.columns
    ]

    remaining_columns = [
        col for col in display.columns
        if col not in ordered_columns
    ]

    display = display[
        ordered_columns + remaining_columns
    ]

    display = display.rename(
        columns=COLUMN_NAMES
    )

    # Phân trang lịch sử

    page_size = 100

    total_pages = max(
        1,
        (len(display) + page_size - 1)
        // page_size
    )

    if st.session_state.get(
        "history_page", 1
    ) > total_pages:

        st.session_state["history_page"] = 1

    if total_pages > 1:

        page = st.number_input(
            "Trang",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key="history_page"
        )

    else:

        page = 1

    start = (page - 1) * page_size
    end = min(start + page_size, len(display))

    st.dataframe(
        display.iloc[start:end],
        width="stretch",
        hide_index=True,
        height=min(420, 38 + 35 * (end - start))
    )

    st.caption(
        f"Hiển thị bản ghi "
        f"{format_number(start + 1)}–"
        f"{format_number(end)} "
        f"/ {format_number(len(display))}."
    )

    st.caption(
        "Thời gian hiển thị theo giờ Việt Nam. "
        "Giá trong bảng tính theo tỷ VND. "
        "File CSV giữ giá theo đơn vị VND."
    )


# =====================================================
# 7. GIAO DIỆN CHÍNH
# =====================================================

def render_prediction_history():

    st.markdown(
        '<div class="breadcrumb">'
        'HOUSE PRICE / LỊCH SỬ DỰ ĐOÁN'
        '</div>',
        unsafe_allow_html=True
    )

    header_left, header_right = st.columns([4, 1])

    with header_left:

        st.markdown(
            '<div class="history-title">'
            'Lịch sử dự đoán'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="history-description">'
            'Theo dõi và tra cứu các kết quả '
            'dự đoán giá nhà đã được lưu trong hệ thống.'
            '</div>',
            unsafe_allow_html=True
        )

    with header_right:

        st.button(
            "+ Dự đoán mới",
            type="primary",
            width="stretch",
            on_click=go_to_prediction
        )

    # Đọc lịch sử từ SQLite

    try:

        history = get_prediction_history()

        df = prepare_history(history)

    except Exception as error:

        st.error(
            f"Không thể đọc lịch sử dự đoán: {error}"
        )
        return

    # Thống kê

    render_statistics(df)

    if df.empty:

        render_empty_history()
        return

    # Tra cứu và hiển thị kết quả

    filtered = render_filters(df)

    render_history_table(filtered)

    # Thông tin cuối trang

    st.markdown(
        '<div class="hp-information">'
        '<b>Thông tin lịch sử dự đoán</b><br>'
        'Mỗi bản ghi tương ứng với một lần dự đoán '
        'được lưu thành công vào cơ sở dữ liệu. '
        'Kết quả chỉ mang tính tham khảo, '
        'không phải giá giao dịch thực tế.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="footer">'
        'HOUSE PRICE &nbsp; / &nbsp; '
        'Lịch sử dự đoán'
        '<span style="float:right;">'
        'Machine Learning · SQLite'
        '</span>'
        '</div>',
        unsafe_allow_html=True
    )
