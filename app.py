from views.data_management import render as render_data_management
from views.data_analysis import render_data_analysis
from views.price_prediction import render_price_prediction
from views.prediction_history import render_prediction_history
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. CAU HINH UNG DUNG
# =====================================================

st.set_page_config(
    page_title="House Price Predict",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_data.csv"

# Mau giao dien
DARK = "#173B40"
DARK_HOVER = "#20565A"
TEAL = "#168B73"
TEAL_LIGHT = "#E7F4EF"
BG = "#F5F7F8"
TEXT = "#20383A"
MUTED = "#89999B"


# =====================================================
# 2. CSS - THIET KE GIAO DIEN
# =====================================================

st.markdown("""
<style>
/* Nen tong the */
.stApp {
    background-color: #F5F7F8;
    color: #20383A;
    font-family: Arial, sans-serif;
}

/* Header mac dinh */
header[data-testid="stHeader"] {
    background-color: #F5F7F8;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #173B40;
    min-width: 230px;
}

section[data-testid="stSidebar"] > div {
    background-color: #173B40;
}

/* Mau chu mac dinh trong Sidebar */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
    color: #E9F3F1;
}

/* Logo */
.brand {
    font-size: 23px;
    font-weight: 800;
    color: #FFFFFF !important;
    margin-top: 8px;
    margin-bottom: 2px;
}

.brand-sub {
    font-size: 11px;
    color: #A8C3C0 !important;
    margin-bottom: 30px;
}

.menu-label {
    color: #9AB8B5 !important;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 18px;
    margin-bottom: 10px;
}

/* Radio menu */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: transparent;
    border-radius: 9px;
    padding: 10px 12px;
    border: 1px solid transparent;
    transition: 0.2s;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: #20565A;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background-color: #286B61;
    border: 1px solid #3B8276;
}

/* An cham radio */
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none;
}

/* Tieu de trang */
.main-heading {
    font-size: 29px;
    font-weight: 800;
    color: #20383A;
    margin-top: 8px;
    margin-bottom: 12px;
    line-height: 1.4;
    display: block;
    overflow: visible;
}

.sub-heading {
    color: #849395;
    font-size: 13px;
    margin-bottom: 25px;
}

/* Tieu de section */
.section-heading {
    font-size: 17px;
    font-weight: 700;
    color: #20383A;
    margin-top: 15px;
    margin-bottom: 12px;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E7ECEB;
    border-radius: 12px;
    padding: 17px 18px;
    min-height: 105px;
    box-shadow: 0 2px 7px rgba(20, 55, 50, 0.025);
}

div[data-testid="stMetricLabel"] {
    color: #829092;
    font-size: 12px;
}

div[data-testid="stMetricValue"] {
    color: #20383A;
    font-size: 25px;
    font-weight: 750;
}

/* Chart containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #E8EDEC;
    border-radius: 12px;
}

/* Buttons */
.stButton > button {
    background-color: #168B73;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton > button:hover {
    background-color: #116D5B;
    color: #FFFFFF;
}

/* Footer */
.footer {
    color: #9AA8A8;
    font-size: 10px;
    margin-top: 15px;
    padding-top: 10px;
}

/* Khoang cach noi dung chinh */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 1.5rem !important;
    max-width: 1500px;
}

/* Khong de noi dung Markdown bi cat */
.stMarkdown,
.stMarkdownContainer {
    overflow: visible;
}

/* Dieu chinh tren man hinh nho */
@media (max-width: 900px) {
    .main-heading {
        font-size: 24px;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. DOC DU LIEU
# =====================================================

@st.cache_data
def load_data():
    """Doc du lieu da lam sach tu file CSV."""
    if not DATA_PATH.exists():
        return pd.DataFrame()

    try:
        data = pd.read_csv(DATA_PATH)
    except Exception as error:
        st.error(f"Không thể đọc dữ liệu: {error}")
        return pd.DataFrame()

    numeric_columns = [
        "price", "area", "bedrooms",
        "bathrooms", "floors", "frontage_width"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    return data


df = load_data()


# =====================================================
# 4. THANH DIEU HUONG BEN TRAI
# =====================================================

def go_to_prediction():
    st.session_state["menu_page"] = "Dự đoán giá nhà"


with st.sidebar:
    
    st.markdown(
        '<div class="brand">🏡 HOUSE PRICE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-sub">Hệ thống dự đoán giá nhà</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="menu-label">KHÔNG GIAN LÀM VIỆC</div>',
        unsafe_allow_html=True
    )

    menu_items = [
        "Tổng quan",
        "Quản lý dữ liệu",
        "Phân tích dữ liệu",
        "Dự đoán giá nhà",
        "Lịch sử dự đoán"
    ]

    selected_page = st.radio(
        "Điều hướng",
        menu_items,
        key="menu_page",
        label_visibility="collapsed",
        format_func=lambda x: {
            "Tổng quan": "▦  Tổng quan",
            "Quản lý dữ liệu": "▤  Quản lý dữ liệu",
            "Phân tích dữ liệu": "⌁  Phân tích dữ liệu",
            "Dự đoán giá nhà": "⚒  Dự đoán giá nhà",
            "Lịch sử dự đoán": "◷  Lịch sử dự đoán"
        }[x]
    )

    st.markdown("---")

    st.markdown(
        '<div class="menu-label">THÔNG TIN HỆ THỐNG</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="
            color: #B9D0CC;
            font-size: 12px;
            line-height: 2;
            padding: 2px 0 10px 0;
        ">
            <div>Đề tài: <b style="color:#E9F3F1;">Dự đoán giá nhà</b></div>
            <div>Công nghệ: <b style="color:#E9F3F1;">Python</b></div>
            <div><b style="color:#E9F3F1;">Machine Learning</b></div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Khong tao st.success/st.info hay khung trang thai o cuoi Sidebar.
    # Muc thong tin he thong la noi dung cuoi cung cua Sidebar.


# =====================================================
# 5. KIEM TRA DU LIEU
# =====================================================

if df.empty:
    st.error(
        "Không thể tải dữ liệu. "
        "Vui lòng kiểm tra file data/processed/cleaned_data.csv."
    )
    st.stop()

required_columns = ["price", "area"]

if not all(col in df.columns for col in required_columns):
    st.error("Dữ liệu không có đủ cột price và area.")
    st.stop()


# =====================================================
# 6. CAC TRANG CHUC NANG
# =====================================================

# TRANG QUAN LY DU LIEU
if selected_page == "Quản lý dữ liệu":

    render_data_management()
    st.stop()


# TRANG PHAN TICH DU LIEU
elif selected_page == "Phân tích dữ liệu":

    render_data_analysis()
    st.stop()



# TRANG DU DOAN GIA NHA
elif selected_page == "Dự đoán giá nhà":
    render_price_prediction()
    st.stop()


# TRANG LICH SU DU DOAN
elif selected_page == "Lịch sử dự đoán":
    render_prediction_history()

    st.stop()


if selected_page != "Tổng quan":
    st.markdown(
        '<div class="main-heading">HOUSE PRICE PREDICT</div>',
        unsafe_allow_html=True
    )

    st.info(
        f"Trang {selected_page} đang được xây dựng. "
        "Các chức năng sẽ được tích hợp ở giai đoạn tiếp theo."
    )

    if selected_page == "Quản lý dữ liệu":
        st.subheader("Xem trước dữ liệu nhà ở")
        st.dataframe(df.head(100), use_container_width=True)

    elif selected_page == "Phân tích dữ liệu":
        st.subheader("Thông tin bộ dữ liệu")
        st.write(f"Tổng số bản ghi: {len(df):,}")
        st.write(f"Số thuộc tính: {len(df.columns)}")
        st.dataframe(
            df.describe(include="all").T,
            use_container_width=True
        )

    elif selected_page == "Dự đoán giá nhà":
        st.subheader("Dự đoán giá nhà")
        st.write(
            "Khu vực này sẽ được kết nối với mô hình Machine Learning "
            "sau khi hoàn thành phần tích hợp mô hình."
        )

    elif selected_page == "Lịch sử dự đoán":
        st.subheader("Lịch sử dự đoán")
        st.write(
            "Lịch sử dự đoán sẽ được hiển thị tại đây "
            "sau khi chức năng dự đoán được tích hợp."
        )

    st.stop()


# =====================================================
# 7. TINH TOAN CAC CHI SO
# =====================================================

valid_price = df["price"].dropna()
valid_area = df["area"].dropna()

valid_price = valid_price[valid_price > 0]
valid_area = valid_area[valid_area > 0]

total_houses = len(df)

avg_price = (
    valid_price.mean() / 1_000_000_000
    if not valid_price.empty else 0
)

median_price = (
    valid_price.median() / 1_000_000_000
    if not valid_price.empty else 0
)

avg_area = (
    valid_area.mean()
    if not valid_area.empty else 0
)


# =====================================================
# 8. HEADER
# =====================================================

top_left, top_right = st.columns([5, 1])

    

with top_right:
    st.markdown(
        '<div style="text-align:right;'
        'color:#168B73;font-size:11px;'
        'background:#E7F4EF;padding:8px;'
        'border-radius:20px;">'
        '● Hệ thống hoạt động'
        '</div>',
        unsafe_allow_html=True
    )

st.write("")

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.markdown(
        '<div class="main-heading">Tổng quan hệ thống</div>',
        unsafe_allow_html=True
    )

with header_col2:
    st.button(
        "Dự đoán giá nhà →",
        use_container_width=True,
        on_click=go_to_prediction
    )

st.markdown(
    '<div class="section-heading">Chỉ số tổng quan</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div style="text-align:right;font-size:9px;'
    'color:#A0ACAC;">TOÀN BỘ DỮ LIỆU</div>',
    unsafe_allow_html=True
)


# =====================================================
# 9. CAC THE THONG KE
# =====================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Tổng số căn nhà", f"{total_houses:,} căn")

with col2:
    st.metric("Giá nhà trung bình", f"{avg_price:,.2f} tỷ")

with col3:
    st.metric("Giá nhà trung vị", f"{median_price:,.2f} tỷ")

with col4:
    st.metric("Diện tích trung bình", f"{avg_area:,.2f} m²")


# =====================================================
# 10. BIEU DO PHAN TICH
# =====================================================

st.markdown(
    '<div class="section-heading">Phân tích giá nhà</div>',
    unsafe_allow_html=True
)

chart1, chart2 = st.columns(2)


# -----------------------------------------------------
# Bieu do 1: Phan bo gia nha
# -----------------------------------------------------

with chart1:
    with st.container(border=True):
        st.markdown("**Phân bố giá nhà**")
        st.caption("Số lượng căn nhà theo khoảng giá")

        price_billion = valid_price / 1_000_000_000

        bins = [
            0, 20, 40, 60, 80, 100, 120, 140,
            float("inf")
        ]

        labels = [
            "0–20", "20–40", "40–60", "60–80",
            "80–100", "100–120", "120–140", "140+"
        ]

        price_groups = pd.cut(
            price_billion,
            bins=bins,
            labels=labels,
            right=False
        )

        distribution = (
            price_groups.value_counts(sort=False)
            .reindex(labels, fill_value=0)
            .rename_axis("Khoảng giá")
            .reset_index(name="Số lượng")
        )

        fig1 = px.bar(
            distribution,
            x="Khoảng giá",
            y="Số lượng",
            color_discrete_sequence=[TEAL]
        )

        fig1.update_traces(
            marker_line_width=0,
            hovertemplate=(
                "Khoảng giá: %{x} tỷ đồng"
                "<br>Số căn nhà: %{y:,}"
                "<extra></extra>"
            )
        )

        fig1.update_layout(
            height=280,
            template="plotly_white",
            showlegend=False,
            margin=dict(l=15, r=15, t=15, b=15),
            xaxis_title="Giá nhà (tỷ đồng)",
            yaxis_title="Số lượng căn nhà",
            font=dict(family="Arial", size=10, color=TEXT),
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        fig1.update_xaxes(showgrid=False)
        fig1.update_yaxes(
            gridcolor="#EDF1F0",
            zeroline=False
        )

        st.plotly_chart(
            fig1,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# -----------------------------------------------------
# Bieu do 2: Gia trung binh theo quan
# -----------------------------------------------------

with chart2:
    with st.container(border=True):
        st.markdown("**Giá nhà trung bình theo quận**")
        st.caption("So sánh giá nhà giữa các khu vực")

        if "district" in df.columns:
            district_data = df[["district", "price"]].dropna()
            district_data = district_data[district_data["price"] > 0]

            district_avg = (
                district_data.groupby("district")
                .agg(
                    average_price=("price", "mean"),
                    number_of_houses=("price", "count")
                )
                .sort_values("average_price", ascending=False)
                .head(5)
                .reset_index()
            )

            district_avg["price_billion"] = (
                district_avg["average_price"] / 1_000_000_000
            )

            district_avg = district_avg.sort_values(
                "price_billion",
                ascending=True
            )

            if not district_avg.empty:
                fig2 = px.bar(
                    district_avg,
                    x="price_billion",
                    y="district",
                    orientation="h",
                    color_discrete_sequence=[TEAL]
                )

                fig2.update_traces(
                    marker_line_width=0,
                    hovertemplate=(
                        "%{y}"
                        "<br>Giá trung bình: %{x:.2f} tỷ"
                        "<extra></extra>"
                    )
                )

                fig2.update_layout(
                    height=280,
                    template="plotly_white",
                    showlegend=False,
                    margin=dict(l=10, r=15, t=15, b=15),
                    xaxis_title="Giá trung bình (tỷ đồng)",
                    yaxis_title="",
                    font=dict(family="Arial", size=10, color=TEXT),
                    plot_bgcolor="white",
                    paper_bgcolor="white"
                )

                fig2.update_xaxes(
                    showgrid=False,
                    showticklabels=False,
                    zeroline=False
                )

                fig2.update_yaxes(
                    showgrid=False,
                    categoryorder="array",
                    categoryarray=district_avg["district"].tolist()
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )
            else:
                st.info("Không có dữ liệu quận/huyện hợp lệ.")
        else:
            st.info("Không tìm thấy cột district.")


# =====================================================
# 11. KHUNG THONG TIN CUOI TRANG
# =====================================================

st.markdown(
    """
    <div style="
        background: linear-gradient(100deg, #E6F3EF, #F0F7F6);
        padding: 20px 24px;
        border-radius: 12px;
        margin-top: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 15px;
    ">
        <div>
            <div style="
                font-size: 16px;
                font-weight: 700;
                color: #24534D;
                margin-bottom: 7px;
            ">
                Hiểu dữ liệu. Định giá tự tin hơn.
            </div>

            <div style="
                font-size: 12px;
                color: #819391;
            ">
                Hệ thống dự đoán giá nhà ứng dụng
                Python và Machine Learning.
            </div>
        </div>

        <div style="
            text-align: right;
            font-size: 11px;
            color: #819391;
            line-height: 1.8;
        ">
            <b>THÔNG TIN HỆ THỐNG</b><br>
            Python &nbsp; | &nbsp; Machine Learning
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 12. FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer">
        HOUSE PRICE &nbsp; / &nbsp; Hệ thống dự đoán giá nhà
        <span style="float:right;">
            Tổng quan thị trường nhà ở
        </span>
    </div>
    """,
    unsafe_allow_html=True
)
