
import streamlit as st
import pandas as pd
import plotly.express as px

from database.database import import_houses_from_csv

from views.ui_theme import apply_ui_theme
from views.data_management import render as render_data_management
from views.data_analysis import render_data_analysis, load_data
from views.price_prediction import render_price_prediction
from views.prediction_history import render_prediction_history


# =====================================================
# 1. CẤU HÌNH ỨNG DỤNG
# =====================================================

st.set_page_config(
    page_title="House Price Predict",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. BẢNG MÀU GIAO DIỆN
# =====================================================

DARK = "#22363D"
TEAL = "#168B73"
TEAL_LIGHT = "#E9F4F1"
BG = "#F5F7F8"
TEXT = "#20383A"
MUTED = "#64748B"
BORDER = "#E2E8E8"


# =====================================================
# 3. CSS GIAO DIỆN
# =====================================================

apply_ui_theme()

st.markdown("""
<style>

.stApp {
    background-color: #F5F7F8;
}

header[data-testid="stHeader"] {
    background-color: #F5F7F8;
}

.block-container {
    max-width: 1500px;
    padding-top: 3.5rem !important;
    padding-bottom: 2rem !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
    background-color: #22363D;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #E9F3F1;
}

.brand {
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF !important;
    margin-bottom: 4px;
}

.brand-sub {
    font-size: 12px;
    color: #A8C3C0 !important;
    margin-bottom: 18px;
}

.menu-label {
    color: #A8C3C0 !important;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 14px;
    margin-bottom: 8px;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] {
    gap: 4px;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] label {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid transparent;
    border-radius: 8px;
    transition: background-color 0.2s ease;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] label:hover {
    background-color: #34534F;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] label:has(input:checked) {
    background-color: #345B53;
    border: 1px solid #498675;
}

.sidebar-info {
    background-color: #2D454B;
    border: 1px solid #45615D;
    border-radius: 10px;
    padding: 14px;
    color: #B9D0CC;
    font-size: 12px;
    line-height: 1.9;
}

.sidebar-info b {
    color: #FFFFFF;
}

/* PAGE HEADER */

.breadcrumb {
    color: #64748B;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    margin-bottom: 8px;
}

.main-heading {
    color: #183D3D;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.7px;
    line-height: 1.3;
    margin-bottom: 6px;
}

.sub-heading {
    color: #64748B;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 12px;
}

.section-heading {
    color: #183D3D;
    font-size: 20px;
    font-weight: 700;
    margin-top: 12px;
    margin-bottom: 8px;
}

.system-status {
    color: #168B73;
    background-color: #E9F4F1;
    padding: 7px 12px;
    border: 1px solid #D6EBE4;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    text-align: center;
    margin-bottom: 10px;
}

/* CHARTS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8E8;
    border-radius: 12px;
}

/* FOOTER */

.footer {
    color: #64748B;
    font-size: 11px;
    padding-top: 12px;
    margin-top: 16px;
    border-top: 1px solid #E2E8E8;
}

@media (max-width: 900px) {

    .main-heading {
        font-size: 25px;
    }

    .block-container {
        padding-top: 3rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. KHỞI TẠO DATABASE
# =====================================================

try:
    import_houses_from_csv()

except Exception as error:
    st.error(
        f"Không thể khởi tạo dữ liệu hệ thống: {error}"
    )
    st.stop()


# =====================================================
# 5. HÀM HỖ TRỢ
# =====================================================

def format_number(value, decimals=0):
    """Định dạng số theo cách viết tiếng Việt."""

    return (
        f"{value:,.{decimals}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def go_to_prediction():
    st.session_state["menu_page"] = "Dự đoán giá nhà"


def style_chart(fig, height=330):

    fig.update_layout(
        height=height,
        template="plotly_white",
        showlegend=False,
        margin=dict(
            l=15,
            r=20,
            t=30,
            b=20
        ),
        font=dict(
            family="Arial",
            size=12,
            color=TEXT
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_color=TEXT
        )
    )

    return fig


# =====================================================
# 6. THANH ĐIỀU HƯỚNG
# =====================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">🏡 HOUSE PRICE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-sub">'
        'Hệ thống dự đoán giá nhà'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="menu-label">'
        'KHÔNG GIAN LÀM VIỆC'
        '</div>',
        unsafe_allow_html=True
    )

    menu_items = [
        "Tổng quan",
        "Quản lý dữ liệu",
        "Phân tích dữ liệu",
        "Dự đoán giá nhà",
        "Lịch sử dự đoán"
    ]

    menu_icons = {
        "Tổng quan": "▦  Tổng quan",
        "Quản lý dữ liệu": "▤  Quản lý dữ liệu",
        "Phân tích dữ liệu": "⌁  Phân tích dữ liệu",
        "Dự đoán giá nhà": "⚒  Dự đoán giá nhà",
        "Lịch sử dự đoán": "◷  Lịch sử dự đoán"
    }

    selected_page = st.radio(
        "Điều hướng",
        menu_items,
        key="menu_page",
        label_visibility="collapsed",
        format_func=lambda value: menu_icons[value]
    )

    st.divider()

    st.markdown(
        '<div class="menu-label">'
        'THÔNG TIN HỆ THỐNG'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
        <div class="sidebar-info">
            <div>Đề tài: <b>Dự đoán giá nhà</b></div>
            <div>Công nghệ: <b>Python</b></div>
            <div>Cơ sở dữ liệu: <b>SQLite</b></div>
            <div>Lĩnh vực: <b>Machine Learning</b></div>
        </div>
    """, unsafe_allow_html=True)

    st.caption("HousePricePredict · TP. Hồ Chí Minh")


# =====================================================
# 7. ĐIỀU HƯỚNG CÁC TRANG CHỨC NĂNG
# =====================================================

if selected_page == "Quản lý dữ liệu":

    render_data_management()
    st.stop()

elif selected_page == "Phân tích dữ liệu":

    render_data_analysis()
    st.stop()

elif selected_page == "Dự đoán giá nhà":

    render_price_prediction()
    st.stop()

elif selected_page == "Lịch sử dự đoán":

    render_prediction_history()
    st.stop()


# =====================================================
# 8. ĐỌC DỮ LIỆU TRANG TỔNG QUAN
# =====================================================

try:

    df = load_data()

except Exception as error:

    st.error(
        f"Không thể đọc dữ liệu SQLite: {error}"
    )
    st.stop()

if df.empty:

    st.info(
        "Chưa có dữ liệu nhà ở. "
        "Hãy vào trang Quản lý dữ liệu để thêm bản ghi."
    )
    st.stop()


# =====================================================
# 9. TÍNH TOÁN CHỈ SỐ
# =====================================================

valid_price = pd.to_numeric(
    df["price"],
    errors="coerce"
).dropna()

valid_price = valid_price[valid_price > 0]

valid_area = pd.to_numeric(
    df["area"],
    errors="coerce"
).dropna()

valid_area = valid_area[valid_area > 0]

total_houses = len(df)

avg_price = (
    valid_price.mean() / 1e9
    if not valid_price.empty
    else 0
)

median_price = (
    valid_price.median() / 1e9
    if not valid_price.empty
    else 0
)

avg_area = (
    valid_area.mean()
    if not valid_area.empty
    else 0
)


# =====================================================
# 10. HEADER TRANG TỔNG QUAN
# =====================================================

st.markdown(
    '<div class="breadcrumb">'
    'HOUSE PRICE / TỔNG QUAN'
    '</div>',
    unsafe_allow_html=True
)

header_left, header_right = st.columns([4, 1])

with header_left:

    st.markdown(
        '<div class="main-heading">'
        'Tổng quan hệ thống'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-heading">'
        'Khám phá và phân tích dữ liệu giá rao bán '
        'nhà ở tại TP. Hồ Chí Minh.'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:

    st.markdown(
        '<div class="system-status">'
        '● Hệ thống hoạt động'
        '</div>',
        unsafe_allow_html=True
    )

    st.button(
        "Dự đoán giá nhà →",
        type="primary",
        width="stretch",
        on_click=go_to_prediction
    )

st.caption(
    "Nguồn dữ liệu: SQLite · "
    "Dữ liệu được đồng bộ với trang Quản lý dữ liệu"
)


# =====================================================
# 11. CÁC THẺ THỐNG KÊ
# =====================================================

st.markdown(
    '<div class="section-heading">'
    'Chỉ số tổng quan'
    '</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Tổng số bản ghi",
        format_number(total_houses)
    )

with col2:

    st.metric(
        "Giá rao bán trung bình",
        f"{format_number(avg_price, 2)} tỷ"
    )

with col3:

    st.metric(
        "Giá rao bán trung vị",
        f"{format_number(median_price, 2)} tỷ"
    )

with col4:

    st.metric(
        "Diện tích trung bình",
        f"{format_number(avg_area, 2)} m²"
    )


# =====================================================
# 12. BIỂU ĐỒ PHÂN TÍCH
# =====================================================

st.markdown(
    '<div class="section-heading">'
    'Phân tích dữ liệu giá nhà'
    '</div>',
    unsafe_allow_html=True
)

chart1, chart2 = st.columns(2)


# -----------------------------------------------------
# BIỂU ĐỒ 1: PHÂN BỐ GIÁ RAO BÁN
# -----------------------------------------------------

with chart1:

    with st.container(border=True):

        st.markdown("**Phân bố giá rao bán**")

        st.caption(
            "Số lượng bản ghi theo khoảng giá (tỷ VND)"
        )

        if valid_price.empty:

            st.info("Chưa có dữ liệu giá hợp lệ.")

        else:

            price_billion = valid_price / 1e9

            bins = [
                0, 3, 5, 10, 20,
                30, 50, 100, float("inf")
            ]

            labels = [
                "0–3", "3–5", "5–10",
                "10–20", "20–30", "30–50",
                "50–100", "100+"
            ]

            price_groups = pd.cut(
                price_billion,
                bins=bins,
                labels=labels,
                right=False
            )

            distribution = (
                price_groups
                .value_counts(sort=False)
                .reindex(labels, fill_value=0)
                .rename_axis("Khoảng giá")
                .reset_index(name="Số lượng")
            )

            fig1 = px.bar(
                distribution,
                x="Khoảng giá",
                y="Số lượng",
                color_discrete_sequence=[TEAL],
                category_orders={
                    "Khoảng giá": labels
                }
            )

            fig1.update_traces(
                marker_line_width=0,
                text=[
                    format_number(value)
                    for value in distribution["Số lượng"]
                ],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "Khoảng giá: %{x} tỷ VND"
                    "<br>Số bản ghi: %{y:,}"
                    "<extra></extra>"
                )
            )

            style_chart(fig1)

            fig1.update_layout(
                bargap=0.25,
                xaxis_title="Khoảng giá (tỷ VND)",
                yaxis_title="Số bản ghi"
            )

            fig1.update_xaxes(
                showgrid=False
            )

            fig1.update_yaxes(
                gridcolor="#EDF1F0",
                zeroline=False,
                range=[
                    0,
                    max(distribution["Số lượng"].max() * 1.18, 1)
                ]
            )

            st.plotly_chart(
                fig1,
                width="stretch",
                theme=None,
                config={
                    "displayModeBar": False
                }
            )


# -----------------------------------------------------
# BIỂU ĐỒ 2: GIÁ TRUNG BÌNH THEO KHU VỰC
# -----------------------------------------------------

with chart2:

    with st.container(border=True):

        st.markdown(
            "**Giá rao bán trung bình theo quận/huyện**"
        )

        st.caption(
            "5 khu vực có giá rao bán trung bình cao nhất"
        )

        district_data = df[
            ["district", "price"]
        ].copy()

        district_data["price"] = pd.to_numeric(
            district_data["price"],
            errors="coerce"
        )

        district_data = district_data.dropna(
            subset=["district", "price"]
        )

        district_data = district_data[
            (district_data["price"] > 0)
            & (
                district_data["district"]
                .astype(str)
                .str.strip() != ""
            )
        ]

        district_avg = (
            district_data
            .groupby("district")
            .agg(
                average_price=("price", "mean"),
                record_count=("price", "count")
            )
            .sort_values(
                "average_price",
                ascending=False
            )
            .head(5)
            .reset_index()
        )

        if district_avg.empty:

            st.info(
                "Chưa có dữ liệu khu vực hợp lệ."
            )

        else:

            district_avg["price_billion"] = (
                district_avg["average_price"] / 1e9
            )

            district_avg = district_avg.sort_values(
                "price_billion",
                ascending=True
            )

            fig2 = px.bar(
                district_avg,
                x="price_billion",
                y="district",
                orientation="h",
                custom_data=["record_count"],
                color_discrete_sequence=[TEAL]
            )

            fig2.update_traces(
                marker_line_width=0,
                text=[
                    f"{format_number(value, 2)} tỷ"
                    for value in district_avg["price_billion"]
                ],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "Khu vực: %{y}"
                    "<br>Giá trung bình: %{x:.2f} tỷ"
                    "<br>Số bản ghi: %{customdata[0]:,}"
                    "<extra></extra>"
                )
            )

            style_chart(fig2)

            fig2.update_layout(
                bargap=0.35,
                xaxis_title="Giá trung bình (tỷ VND)",
                yaxis_title=""
            )

            fig2.update_xaxes(
                showgrid=True,
                gridcolor="#EDF1F0",
                zeroline=False,
                range=[
                    0,
                    district_avg["price_billion"].max() * 1.35
                ]
            )

            fig2.update_yaxes(
                showgrid=False,
                categoryorder="array",
                categoryarray=(
                    district_avg["district"].tolist()
                )
            )

            st.plotly_chart(
                fig2,
                width="stretch",
                theme=None,
                config={
                    "displayModeBar": False
                }
            )



# =====================================================
# 13. THÔNG TIN HỆ THỐNG
# =====================================================

st.markdown(
    """
<div class="hp-information">
<div style="font-size:17px; font-weight:700; margin-bottom:8px;">
Hiểu dữ liệu. Định giá tự tin hơn.
</div>
<div style="font-size:13px; color:#526F69; line-height:1.7;">
Hệ thống ứng dụng Python, Machine Learning và SQLite để phân tích
và dự đoán giá nhà. Dữ liệu phản ánh giá rao bán, không phải giá
giao dịch thực tế. Kết quả dự đoán chỉ mang tính tham khảo.
</div>
</div>
""",
    unsafe_allow_html=True
)



# =====================================================
# 14. FOOTER
# =====================================================

st.markdown("""
    <div class="footer">
        HOUSE PRICE &nbsp; / &nbsp;
        Hệ thống dự đoán giá nhà
        <span style="float:right;">
            Python · Machine Learning · SQLite
        </span>
    </div>
""", unsafe_allow_html=True)
