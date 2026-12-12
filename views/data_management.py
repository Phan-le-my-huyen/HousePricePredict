
import streamlit as st
import pandas as pd

from database.database import (
    add_property,
    get_houses,
    update_property,
    delete_property
)

from views.data_analysis import load_data


# =====================================================
# 1. CẤU HÌNH HIỂN THỊ
# =====================================================

COLUMN_NAMES = {
    "id": "ID",
    "province": "Tỉnh/thành phố",
    "district": "Quận/huyện",
    "ward": "Phường/xã",
    "street": "Đường",
    "house_type": "Loại nhà",
    "area": "Diện tích (m²)",
    "price": "Giá rao bán (tỷ)",
    "bedrooms": "Phòng ngủ",
    "bathrooms": "Phòng vệ sinh",
    "floors": "Số tầng",
    "frontage_width": "Mặt tiền (m)",
    "created_at": "Ngày tạo"
}

REQUIRED_COLUMNS = [
    "price", "area", "district", "ward",
    "bedrooms", "bathrooms", "floors",
    "frontage_width", "province",
    "house_type", "street"
]

DISPLAY_ORDER = [
    "id",
    "district",
    "ward",
    "street",
    "house_type",
    "area",
    "price",
    "bedrooms",
    "bathrooms",
    "floors",
    "frontage_width",
    "province"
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


def prepare_display(df):
    """Chỉ chuyển đổi dữ liệu phục vụ hiển thị."""

    display = df.copy()

    if "price" in display.columns:

        display["price"] = (
            pd.to_numeric(
                display["price"],
                errors="coerce"
            ) / 1e9
        ).round(2)

    columns = [
        col for col in DISPLAY_ORDER
        if col in display.columns
    ]

    display = display[columns]

    return display.rename(columns=COLUMN_NAMES)


def show_table(df):

    st.dataframe(
        prepare_display(df),
        width="stretch",
        hide_index=True,
        height=420
    )


def paginate(df, key, page_size=100):

    total_rows = len(df)

    total_pages = max(
        1,
        (total_rows + page_size - 1) // page_size
    )

    page_key = f"{key}_page"

    if st.session_state.get(page_key, 1) > total_pages:
        st.session_state[page_key] = 1

    col1, col2 = st.columns([3, 1])

    with col2:

        page = st.number_input(
            "Trang",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key=page_key
        )

    start = (page - 1) * page_size
    end = min(start + page_size, total_rows)

    with col1:

        if total_rows:

            st.caption(
                f"Hiển thị bản ghi "
                f"{format_number(start + 1)}–"
                f"{format_number(end)} "
                f"/ {format_number(total_rows)}"
            )

    return df.iloc[start:end].copy()


def text_or_none(value):

    value = value.strip()

    return value if value else None


# =====================================================
# 3. THỐNG KÊ BỘ DỮ LIỆU
# =====================================================

def render_statistics(df):

    st.subheader("Thông tin bộ dữ liệu")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Tổng số bản ghi",
            format_number(len(df))
        )

    with col2:

        st.metric(
            "Số thuộc tính",
            len(REQUIRED_COLUMNS)
        )

    with col3:

        st.metric(
            "Giá rao bán trung bình",
            f"{format_number(df['price'].mean() / 1e9, 2)} tỷ"
        )

    with col4:

        st.metric(
            "Diện tích trung bình",
            f"{format_number(df['area'].mean(), 2)} m²"
        )

    st.caption(
        "Nguồn dữ liệu: SQLite. "
        "Các chỉ số được cập nhật sau khi thêm, "
        "sửa hoặc xóa dữ liệu."
    )


# =====================================================
# 4. TRA CỨU VÀ LỌC DỮ LIỆU
# =====================================================

def render_lookup():

    try:

        df = load_data()

    except Exception as error:

        st.error(f"Không thể đọc dữ liệu: {error}")
        return

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:

        st.error(
            f"Dữ liệu thiếu các thuộc tính: "
            f"{', '.join(missing_columns)}"
        )
        return

    if df.empty:

        st.info(
            "Chưa có dữ liệu. "
            "Hãy chuyển sang chế độ Thêm / Sửa / Xóa "
            "để thêm bản ghi."
        )
        return

    render_statistics(df)

    st.subheader("Tìm kiếm và lọc dữ liệu")

    with st.expander(
        "Bộ lọc dữ liệu",
        expanded=True
    ):

        col1, col2, col3 = st.columns(3)

        districts = sorted(
            df["district"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        house_types = sorted(
            df["house_type"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        with col1:

            selected_district = st.selectbox(
                "Quận / Huyện",
                ["Tất cả"] + districts,
                key="lookup_district"
            )

        with col2:

            selected_type = st.selectbox(
                "Loại nhà",
                ["Tất cả"] + house_types,
                key="lookup_house_type"
            )

        with col3:

            search_street = st.text_input(
                "Tên đường",
                placeholder="Nhập tên đường...",
                key="lookup_street"
            )

        price_billion = df["price"] / 1e9

        price_min = float(price_billion.min())
        price_max = float(price_billion.max())

        area_min = float(df["area"].min())
        area_max = float(df["area"].max())

        col4, col5 = st.columns(2)

        with col4:

            if price_min < price_max:

                price_range = st.slider(
                    "Khoảng giá (tỷ VND)",
                    min_value=price_min,
                    max_value=price_max,
                    value=(price_min, price_max),
                    step=0.01,
                    key="price_filter"
                )

            else:

                price_range = (price_min, price_max)

                st.caption(
                    f"Giá: {format_number(price_min, 2)} tỷ"
                )

        with col5:

            if area_min < area_max:

                area_range = st.slider(
                    "Khoảng diện tích (m²)",
                    min_value=area_min,
                    max_value=area_max,
                    value=(area_min, area_max),
                    step=0.1,
                    key="area_filter"
                )

            else:

                area_range = (area_min, area_max)

                st.caption(
                    f"Diện tích: {area_min} m²"
                )

    # Áp dụng bộ lọc

    filtered_df = df.copy()

    if selected_district != "Tất cả":

        filtered_df = filtered_df[
            filtered_df["district"] == selected_district
        ]

    if selected_type != "Tất cả":

        filtered_df = filtered_df[
            filtered_df["house_type"] == selected_type
        ]

    if search_street.strip():

        filtered_df = filtered_df[
            filtered_df["street"]
            .astype("string")
            .str.contains(
                search_street.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

    filtered_df = filtered_df[
        (filtered_df["price"] / 1e9).between(
            price_range[0],
            price_range[1]
        )
    ]

    filtered_df = filtered_df[
        filtered_df["area"].between(
            area_range[0],
            area_range[1]
        )
    ]

    # =================================================
    # HIỂN THỊ KẾT QUẢ
    # =================================================

    st.divider()

    st.subheader("Danh sách bất động sản")

    if filtered_df.empty:

        st.warning(
            "Không tìm thấy dữ liệu "
            "phù hợp với điều kiện lọc."
        )

    else:

        result_col, download_col = st.columns([3, 1])

        with result_col:

            st.markdown(
                f"Tìm thấy **"
                f"{format_number(len(filtered_df))}"
                f" bản ghi** phù hợp."
            )

        with download_col:

            csv_data = filtered_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Tải dữ liệu CSV",
                data=csv_data,
                file_name="filtered_house_data.csv",
                mime="text/csv",
                width="stretch"
            )

        page_df = paginate(
            filtered_df,
            key="lookup",
            page_size=100
        )

        show_table(page_df)

        st.caption(
            "Giá trong bảng được hiển thị theo tỷ VND. "
            "File CSV chứa toàn bộ kết quả lọc "
            "với giá gốc theo VND."
        )

    render_data_quality(df)


# =====================================================
# 5. KIỂM TRA CHẤT LƯỢNG DỮ LIỆU
# =====================================================

def render_data_quality(df):

    st.divider()

    st.subheader("Chất lượng dữ liệu")

    missing_total = int(
        df.isnull().sum().sum()
    )

    duplicate_total = int(
        df[REQUIRED_COLUMNS].duplicated().sum()
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Tổng giá trị bị thiếu",
            format_number(missing_total)
        )

    with col2:

        st.metric(
            "Số dòng trùng thuộc tính",
            format_number(duplicate_total)
        )

    with st.expander(
        "Chi tiết giá trị bị thiếu",
        expanded=False
    ):

        missing = df.isnull().sum()

        missing = missing[missing > 0]

        if missing.empty:

            st.success(
                "Không có giá trị bị thiếu."
            )

        else:

            missing_df = pd.DataFrame({
                "Thuộc tính": [
                    COLUMN_NAMES.get(col, col)
                    for col in missing.index
                ],

                "Số giá trị thiếu": missing.values,

                "Tỷ lệ (%)": (
                    missing.values / len(df) * 100
                ).round(2)
            })

            st.dataframe(
                missing_df,
                width="stretch",
                hide_index=True,
                column_config={
                    "Tỷ lệ (%)": st.column_config.ProgressColumn(
                        "Tỷ lệ (%)",
                        min_value=0,
                        max_value=100,
                        format="%.2f%%"
                    )
                }
            )

    st.caption(
        "Dữ liệu thiếu ở một số thuộc tính không bắt buộc "
        "được giữ nguyên. Các dòng trùng thuộc tính "
        "không nhất thiết là cùng một bất động sản."
    )


# =====================================================
# 6. QUẢN LÝ CRUD
# =====================================================

def render_crud():

    st.subheader("Quản lý bản ghi nhà ở")

    st.caption(
        "Thêm, cập nhật và xóa thông tin "
        "trực tiếp trong cơ sở dữ liệu SQLite."
    )

    if "crud_message" in st.session_state:

        st.success(
            st.session_state.pop("crud_message")
        )

    try:

        houses = get_houses()

    except Exception as error:

        st.error(f"Không thể đọc dữ liệu: {error}")
        return

    districts = sorted({
        house["district"]
        for house in houses
        if house.get("district")
    })

    col1, col2 = st.columns(2)

    with col1:

        picked = st.selectbox(
            "Lọc theo quận / huyện",
            ["Tất cả"] + districts,
            key="crud_district"
        )

    with col2:

        search_id = st.text_input(
            "Tìm theo ID bản ghi",
            placeholder="Ví dụ: 100",
            key="crud_search_id"
        )

    filtered_houses = houses

    if picked != "Tất cả":

        filtered_houses = [
            house for house in filtered_houses
            if house.get("district") == picked
        ]

    if search_id.strip():

        filtered_houses = [
            house for house in filtered_houses
            if str(house["id"]) == search_id.strip()
        ]

    page_records = []

    if filtered_houses:

        st.caption(
            f"Có {format_number(len(filtered_houses))} "
            f"bản ghi phù hợp."
        )

        page_df = paginate(
            pd.DataFrame(filtered_houses),
            key="crud",
            page_size=100
        )

        show_table(page_df)

        page_records = page_df.to_dict(
            orient="records"
        )

    else:

        st.info(
            "Không tìm thấy bản ghi phù hợp. "
            "Bạn vẫn có thể thêm dữ liệu mới."
        )

    # Chọn bản ghi theo ID

    by_id = {
        house["id"]: house
        for house in filtered_houses
    }

    options = [0] + [
        house["id"]
        for house in page_records
    ]

    if st.session_state.get(
        "crud_choice", 0
    ) not in options:

        st.session_state["crud_choice"] = 0

    choice = st.selectbox(
        "Chọn thao tác hoặc bản ghi cần chỉnh sửa",
        options,
        format_func=lambda value: (
            "Thêm bản ghi mới"
            if value == 0
            else f"Chỉnh sửa bản ghi ID {value}"
        ),
        key="crud_choice"
    )

    old = by_id.get(choice, {})

    st.divider()

    if choice:

        st.subheader(
            f"Chỉnh sửa bản ghi #{choice}"
        )

    else:

        st.subheader("Thêm bất động sản mới")

    # =================================================
    # FORM NHẬP DỮ LIỆU
    # =================================================

    with st.form(f"crud_form_{choice}"):

        st.markdown("**1. Thông tin vị trí**")

        col1, col2 = st.columns(2)

        with col1:

            province = st.text_input(
                "Tỉnh / Thành phố",
                value=(
                    old.get("province")
                    or "TP. Hồ Chí Minh"
                ),
                disabled=True
            )

            district = st.text_input(
                "Quận / Huyện",
                value=old.get("district") or ""
            )

        with col2:

            ward = st.text_input(
                "Phường / Xã",
                value=old.get("ward") or ""
            )

            street = st.text_input(
                "Tên đường",
                value=old.get("street") or ""
            )

        st.divider()

        st.markdown("**2. Thông tin bất động sản**")

        col3, col4 = st.columns(2)

        with col3:

            house_type = st.text_input(
                "Loại nhà",
                value=(
                    old.get("house_type") or ""
                    if choice
                    else "Nhà"
                )
            )

            area = st.number_input(
                "Diện tích (m²)",
                min_value=10.0,
                max_value=1000.0,
                value=float(
                    old.get("area") or 80
                ),
                step=1.0
            )

            price = st.number_input(
                "Giá rao bán (VND)",
                min_value=0.0,
                value=float(
                    old.get("price") or 0
                ),
                step=1000000.0,
                format="%.0f"
            )

            frontage_width = st.number_input(
                "Chiều rộng mặt tiền (m)",
                min_value=0.0,
                max_value=100.0,
                value=float(
                    old.get("frontage_width") or 0
                ),
                step=0.1
            )

        with col4:

            bedrooms = st.number_input(
                "Số phòng ngủ",
                min_value=0,
                max_value=30,
                value=int(
                    old.get("bedrooms") or 0
                )
            )

            bathrooms = st.number_input(
                "Số phòng vệ sinh",
                min_value=0,
                max_value=30,
                value=int(
                    old.get("bathrooms") or 0
                )
            )

            floors = st.number_input(
                "Số tầng",
                min_value=0,
                max_value=30,
                value=int(
                    old.get("floors") or 0
                )
            )

        st.caption(
            "Nhập 0 nếu chưa biết số phòng, "
            "số tầng hoặc chiều rộng mặt tiền. "
            "Các giá trị này sẽ được lưu dưới dạng NULL."
        )

        st.divider()

        confirm = False

        if choice:

            confirm = st.checkbox(
                f"Tôi xác nhận muốn xóa "
                f"bản ghi ID {choice}."
            )

            save_col, delete_col = st.columns(2)

            with save_col:

                save = st.form_submit_button(
                    "Lưu thay đổi",
                    type="primary",
                    width="stretch"
                )

            with delete_col:

                remove = st.form_submit_button(
                    "Xóa bản ghi",
                    type="secondary",
                    width="stretch"
                )

        else:

            save = st.form_submit_button(
                "Thêm bản ghi mới",
                type="primary",
                width="stretch"
            )

            remove = False

    # =================================================
    # XỬ LÝ THÊM VÀ CẬP NHẬT
    # =================================================

    if save:

        if price <= 0:

            st.error(
                "Giá rao bán phải lớn hơn 0."
            )
            return

        data = {
            "province": province.strip(),
            "district": text_or_none(district),
            "ward": text_or_none(ward),
            "street": text_or_none(street),
            "house_type": text_or_none(house_type),
            "area": area,
            "price": price,
            "bedrooms": bedrooms or None,
            "bathrooms": bathrooms or None,
            "floors": floors or None,
            "frontage_width": frontage_width or None
        }

        try:

            if choice:

                updated = update_property(
                    choice,
                    data
                )

                if not updated:

                    st.error(
                        "Không tìm thấy bản ghi "
                        "cần cập nhật."
                    )
                    return

                st.session_state["crud_message"] = (
                    f"Đã cập nhật bản ghi "
                    f"ID {choice} thành công."
                )

            else:

                add_property(data)

                st.session_state["crud_message"] = (
                    "Thêm bất động sản thành công."
                )

            st.rerun()

        except Exception as error:

            st.error(
                f"Không thể lưu dữ liệu: {error}"
            )

    # =================================================
    # XỬ LÝ XÓA
    # =================================================

    if remove:

        if not confirm:

            st.warning(
                "Bạn cần xác nhận trước khi "
                "xóa bản ghi."
            )
            return

        try:

            deleted = delete_property(choice)

            if not deleted:

                st.error(
                    "Bản ghi không tồn tại "
                    "hoặc đã bị xóa."
                )
                return

            st.session_state["crud_message"] = (
                f"Đã xóa bản ghi ID {choice} "
                f"thành công."
            )

            st.rerun()

        except Exception as error:

            st.error(
                f"Không thể xóa dữ liệu: {error}"
            )


# =====================================================
# 7. GIAO DIỆN CHÍNH
# =====================================================

def render():

    st.markdown(
        '<div class="breadcrumb">'
        'HOUSE PRICE / QUẢN LÝ DỮ LIỆU'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-title">'
        'Quản lý dữ liệu'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-description">'
        'Tra cứu, lọc và quản lý thông tin '
        'bất động sản tại TP. Hồ Chí Minh.'
        '</div>',
        unsafe_allow_html=True
    )

    mode = st.radio(
        "Chế độ quản lý",
        [
            "Tra cứu dữ liệu",
            "Thêm / Sửa / Xóa"
        ],
        horizontal=True,
        key="management_mode"
    )

    if mode == "Tra cứu dữ liệu":

        render_lookup()

    else:

        render_crud()

    st.markdown("""
        <div class="footer">
            HOUSE PRICE &nbsp; / &nbsp;
            Quản lý dữ liệu bất động sản
            <span style="float:right;">
                SQLite Database
            </span>
        </div>
    """, unsafe_allow_html=True)
