
from pathlib import Path

import streamlit as st
import pandas as pd
from database.database import (
    add_property, get_houses, search_houses,
    update_property, delete_property
)


# ==========================================
# 1. CẤU HÌNH VÀ ĐỌC DỮ LIỆU
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_data.csv"


@st.cache_data
def load_data():
    """Đọc dữ liệu nhà ở từ file CSV."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file dữ liệu: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    # Chuyển các cột số về dạng numeric
    numeric_columns = [
        "price",
        "area",
        "bedrooms",
        "bathrooms",
        "floors",
        "frontage_width"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

    return df


# ==========================================
# 2. GIAO DIỆN TRANG
# ==========================================

def render_crud():
    """Thêm / tìm / sửa / xóa nhà trong SQLite."""
    if "crud_message" in st.session_state:
        st.success(st.session_state.pop("crud_message"))

    districts = sorted({h["district"] for h in get_houses() if h["district"]})
    picked = st.selectbox("Lọc theo quận/huyện", ["Tất cả"] + districts, key="crud_district")
    houses = search_houses(district=None if picked == "Tất cả" else picked)

    if houses:
        st.dataframe(pd.DataFrame(houses), hide_index=True, use_container_width=True)
    else:
        st.info("Chưa có nhà nào. Hãy thêm mới bên dưới.")

    by_id = {h["id"]: h for h in houses}
    choice = st.selectbox(
        "Chọn bản ghi", [0] + list(by_id),
        format_func=lambda i: "Thêm mới" if i == 0 else f"Sửa / xóa ID {i}"
    )
    old = by_id.get(choice, {})

    with st.form(f"crud_{choice}"):
        district = st.text_input("Quận / Huyện", old.get("district") or "")
        area = st.number_input("Diện tích (m²)", 1.0, 100000.0, float(old.get("area") or 50))
        price = st.number_input("Giá (tỷ đồng)", 0.0, 100000.0, float(old.get("price") or 0) / 1e9)
        bedrooms = st.number_input("Phòng ngủ (0 = không rõ)", 0, 100, int(old.get("bedrooms") or 0))
        bathrooms = st.number_input("Phòng tắm (0 = không rõ)", 0, 100, int(old.get("bathrooms") or 0))
        floors = st.number_input("Số tầng", 1, 100, int(old.get("floors") or 1))
        confirm = st.checkbox("Xác nhận xóa") if choice else False
        save = st.form_submit_button("Lưu")
        remove = st.form_submit_button("Xóa") if choice else False

    if save:
        if not district.strip() or price <= 0:
            st.error("Vui lòng nhập quận/huyện và giá lớn hơn 0.")
            return
        data = {
            "area": area, "province": old.get("province") or "TP. Hồ Chí Minh",
            "district": district.strip(), "house_type": old.get("house_type") or "Nhà",
            "bedrooms": bedrooms or None, "bathrooms": bathrooms or None,
            "floors": floors, "price": price * 1e9
        }
        if choice:
            update_property(choice, data)
        else:
            add_property(data)
        st.session_state["crud_message"] = "Đã lưu."
        st.rerun()

    if remove:
        if not confirm:
            st.warning("Hãy tích 'Xác nhận xóa' trước khi xóa.")
            return
        delete_property(choice)
        st.session_state["crud_message"] = "Đã xóa."
        st.rerun()

def render():

    st.markdown("""
        <style>
        .page-title {
            color: #183D3D;
            font-size: 30px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .page-description {
            color: #819391;
            font-size: 14px;
            margin-bottom: 25px;
        }

        div[data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #E5ECEA;
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid #E5ECEA;
            border-radius: 10px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="page-title">QUẢN LÝ DỮ LIỆU</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-description">'
        'Tra cứu, lọc và quản lý thông tin bất động sản'
        '</div>',
        unsafe_allow_html=True
    )

    mode = st.radio(
        "Chế độ", ["Tra cứu dữ liệu", "Thêm / Sửa / Xóa"], horizontal=True
    )
    if mode == "Thêm / Sửa / Xóa":
        render_crud()
        return
    
    # ======================================
    # 3. ĐỌC FILE DỮ LIỆU
    # ======================================

    try:
        df = load_data()

    except Exception as e:
        st.error(f"Lỗi đọc dữ liệu: {e}")
        return

    required_columns = [
        "price", "area", "district", "ward",
        "bedrooms", "bathrooms", "floors",
        "frontage_width", "province",
        "house_type", "street"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            f"Dữ liệu thiếu các cột: {missing_columns}"
        )
        return

    # ======================================
    # 4. THỐNG KÊ TỔNG QUAN
    # ======================================

    st.subheader("Thông tin bộ dữ liệu")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Tổng số bản ghi",
            f"{len(df):,}"
        )

    with col2:
        st.metric(
            "Số thuộc tính",
            len(df.columns)
        )

    with col3:
        st.metric(
            "Giá nhà trung bình",
            f"{df['price'].mean() / 1e9:.2f} tỷ"
        )

    with col4:
        st.metric(
            "Diện tích trung bình",
            f"{df['area'].mean():.2f} m²"
        )

    st.divider()

    # ======================================
    # 5. BỘ LỌC DỮ LIỆU
    # ======================================

    st.subheader("Tìm kiếm và lọc dữ liệu")

    with st.expander("Mở bộ lọc dữ liệu", expanded=True):

        filter_col1, filter_col2, filter_col3 = (
            st.columns(3)
        )

        with filter_col1:
            districts = sorted(
                df["district"].dropna().astype(str).unique()
            )

            selected_district = st.selectbox(
                "Chọn quận",
                ["Tất cả"] + districts
            )

        with filter_col2:
            house_types = sorted(
                df["house_type"].dropna().astype(str).unique()
            )

            selected_type = st.selectbox(
                "Loại nhà",
                ["Tất cả"] + house_types
            )

        with filter_col3:
            search_street = st.text_input(
                "Tìm theo tên đường",
                placeholder="Nhập tên đường..."
            )

        price_min = float(df["price"].min() / 1e9)
        price_max = float(df["price"].max() / 1e9)

        area_min = float(df["area"].min())
        area_max = float(df["area"].max())

        st.markdown("**Khoảng giá nhà (tỷ đồng)**")

        if price_min < price_max:
            price_range = st.slider(
                "Chọn khoảng giá",
                min_value=price_min,
                max_value=price_max,
                value=(price_min, price_max),
                step=0.5,
                key="price_filter"
            )
        else:
            price_range = (price_min, price_max)

        st.markdown("**Khoảng diện tích (m²)**")

        if area_min < area_max:
            area_range = st.slider(
                "Chọn khoảng diện tích",
                min_value=area_min,
                max_value=area_max,
                value=(area_min, area_max),
                key="area_filter"
            )
        else:
            area_range = (area_min, area_max)

    # ======================================
    # 6. XỬ LÝ LỌC DỮ LIỆU
    # ======================================

    filtered_df = df.copy()

    if selected_district != "Tất cả":
        filtered_df = filtered_df[
            filtered_df["district"].astype(str)
            == selected_district
        ]

    if selected_type != "Tất cả":
        filtered_df = filtered_df[
            filtered_df["house_type"].astype(str)
            == selected_type
        ]

    if search_street.strip():
        filtered_df = filtered_df[
            filtered_df["street"].astype(str).str.contains(
                search_street.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

    filtered_df = filtered_df[
        filtered_df["price"].between(
            price_range[0] * 1e9,
            price_range[1] * 1e9
        )
    ]

    filtered_df = filtered_df[
        filtered_df["area"].between(
            area_range[0],
            area_range[1]
        )
    ]

    # ======================================
    # 7. HIỂN THỊ BẢNG DỮ LIỆU
    # ======================================

    st.divider()

    st.subheader("Danh sách bất động sản")

    st.write(
        f"Tìm thấy **{len(filtered_df):,}** "
        f"bản ghi phù hợp."
    )

    if not filtered_df.empty:

        # Tạo bảng hiển thị riêng, không thay đổi dữ liệu gốc
        display_df = filtered_df.copy()

        display_df["price"] = (
            display_df["price"] / 1e9
        ).round(2)

        display_df = display_df.rename(
            columns={
                "price": "Giá nhà (tỷ)",
                "area": "Diện tích (m²)",
                "district": "Quận",
                "ward": "Phường",
                "bedrooms": "Phòng ngủ",
                "bathrooms": "Phòng tắm",
                "floors": "Số tầng",
                "frontage_width": "Mặt tiền",
                "province": "Tỉnh/thành",
                "house_type": "Loại nhà",
                "street": "Đường"
            }
        )

        st.dataframe(
            display_df.head(1000),
            use_container_width=True,
            height=450
        )

        if len(filtered_df) > 1000:
            st.caption(
                "Bảng đang hiển thị 1.000 dòng đầu tiên. "
                "Tải CSV để xem toàn bộ kết quả."
            )

        # ==================================
        # 8. XUẤT DỮ LIỆU CSV
        # ==================================

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Tải dữ liệu CSV",
            data=csv_data,
            file_name="filtered_house_data.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.warning(
            "Không tìm thấy dữ liệu phù hợp với điều kiện lọc."
        )

    # ======================================
    # 9. KIỂM TRA CHẤT LƯỢNG DỮ LIỆU
    # ======================================

    st.divider()

    st.subheader("Kiểm tra chất lượng dữ liệu")

    quality_col1, quality_col2 = st.columns(2)

    with quality_col1:
        st.metric(
            "Tổng số giá trị bị thiếu",
            f"{int(df.isnull().sum().sum()):,}"
        )

    with quality_col2:
        st.metric(
            "Số dòng bị trùng",
            f"{int(df.duplicated().sum()):,}"
        )

    with st.expander("Chi tiết giá trị bị thiếu"):
        missing_data = df.isnull().sum()

        missing_data = missing_data[
            missing_data > 0
        ]

        if not missing_data.empty:
            missing_df = pd.DataFrame({
                "Thuộc tính": missing_data.index,
                "Số giá trị thiếu": missing_data.values
            })

            st.dataframe(
                missing_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("Không có giá trị bị thiếu.")

    


