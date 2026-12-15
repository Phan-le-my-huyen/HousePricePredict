
import streamlit as st
import pandas as pd
import plotly.express as px

from database.database import get_houses, HOUSE_COLUMNS


# ==========================================
# 1. CẤU HÌNH VÀ ĐỌC DỮ LIỆU TỪ SQLITE
# ==========================================

def load_data():
    rows = get_houses()

    df = pd.DataFrame(
        rows,
        columns=HOUSE_COLUMNS
    )

    numeric_columns = [
        "price",
        "area",
        "bedrooms",
        "bathrooms",
        "floors",
        "frontage_width"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    return df



# ==========================================
# 2. GIAO DIỆN
# ==========================================

def render_data_analysis():
    st.markdown("""
        <style>
        .analysis-title {
            color: #183D3D;
            font-size: 30px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .analysis-description {
            color: #819391;
            font-size: 14px;
            margin-bottom: 25px;
        }

        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid #E5ECEA;
            padding: 17px;
            border-radius: 12px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="analysis-title">PHÂN TÍCH DỮ LIỆU</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="analysis-description">'
        'Khám phá xu hướng và đặc điểm thị trường bất động sản'
        '</div>',
        unsafe_allow_html=True
    )

    # ======================================
    # 3. ĐỌC DỮ LIỆU
    # ======================================

    try:
        df = load_data()

    except Exception as e:
        st.error(f"Lỗi đọc dữ liệu: {e}")
        return

    required = [
        "price", "area", "district", "house_type"
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        st.error(f"Dữ liệu thiếu các cột: {missing}")
        return

    df = df.dropna(subset=["price", "area"])

    df = df[
        (df["price"] > 0) &
        (df["area"] > 0)
    ].copy()

    if df.empty:
        st.warning("Không có dữ liệu hợp lệ để phân tích.")
        return
    df["district"] = df["district"].fillna(
        "Chưa có thông tin"
    )

    df["house_type"] = df["house_type"].fillna(
        "Chưa có thông tin"
    )

    # ======================================
    # 4. BỘ LỌC
    # ======================================

    st.subheader("Bộ lọc phân tích")

    filter_col1, filter_col2 = st.columns(2)

    districts = sorted(
        df["district"].dropna().astype(str).unique()
    )

    house_types = sorted(
        df["house_type"].dropna().astype(str).unique()
    )

    with filter_col1:
        selected_districts = st.multiselect(
            "Chọn khu vực",
            districts,
            default=districts,
            key="analysis_districts"
        )

    with filter_col2:
        selected_types = st.multiselect(
            "Chọn loại nhà",
            house_types,
            default=house_types,
            key="analysis_types"
        )

    filtered_df = df[
        df["district"].astype(str).isin(selected_districts) &
        df["house_type"].astype(str).isin(selected_types)
    ].copy()

    if filtered_df.empty:
        st.warning("Không có dữ liệu phù hợp với bộ lọc.")
        return

    st.caption(
        f"Nguồn dữ liệu: SQLite | "
        f"Đang phân tích {len(filtered_df):,} bản ghi."
    )

    # ======================================
    # 5. CHỈ SỐ TỔNG QUAN
    # ======================================

    st.divider()
    st.subheader("Chỉ số thống kê")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Tổng số căn nhà",
            f"{len(filtered_df):,}"
        )

    with col2:
        st.metric(
            "Giá trung bình",
            f"{filtered_df['price'].mean() / 1e9:.2f} tỷ"
        )

    with col3:
        st.metric(
            "Giá trung vị",
            f"{filtered_df['price'].median() / 1e9:.2f} tỷ"
        )

    with col4:
        st.metric(
            "Diện tích trung bình",
            f"{filtered_df['area'].mean():.2f} m²"
        )

    # ======================================
    # 6. PHÂN BỐ GIÁ NHÀ
    # ======================================

    st.divider()
    st.subheader("1. Phân bố giá nhà")

    price_df = filtered_df.copy()
    price_df["price_billion"] = price_df["price"] / 1e9

    fig1 = px.histogram(
        price_df,
        x="price_billion",
        nbins=30,
        labels={
            "price_billion": "Giá nhà (tỷ đồng)",
            "count": "Số lượng căn nhà"
        },
        title="Phân bố giá nhà trên thị trường",
        color_discrete_sequence=["#279B80"]
    )

    fig1.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.caption(
        "Biểu đồ thể hiện số lượng căn nhà thuộc từng khoảng giá."
    )

    # ======================================
    # 7. DIỆN TÍCH VÀ GIÁ NHÀ
    # ======================================

    st.divider()
    st.subheader("2. Mối quan hệ giữa diện tích và giá nhà")

    # Lấy mẫu tối đa 3.000 bản ghi để biểu đồ chạy mượt
    scatter_df = filtered_df.sample(
        n=min(3000, len(filtered_df)),
        random_state=42
    ).copy()

    scatter_df["price_billion"] = (
        scatter_df["price"] / 1e9
    )

    fig2 = px.scatter(
        scatter_df,
        x="area",
        y="price_billion",
        hover_data=["district", "house_type"],
        labels={
            "area": "Diện tích (m²)",
            "price_billion": "Giá nhà (tỷ đồng)"
        },
        title="Mối quan hệ giữa diện tích và giá nhà",
        color_discrete_sequence=["#168C75"],
        opacity=0.6
    )

    fig2.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.caption(
        "Mỗi điểm biểu diễn một căn nhà. "
        "Biểu đồ giúp quan sát xu hướng giữa diện tích và giá bán."
    )

    # ======================================
    # 8. GIÁ NHÀ THEO QUẬN
    # ======================================

    st.divider()
    st.subheader("3. So sánh giá nhà theo khu vực")

    district_stats = (
        filtered_df.groupby("district")
        .agg(
            gia_trung_binh=("price", "mean"),
            so_luong=("price", "count")
        )
        .reset_index()
        .sort_values("gia_trung_binh", ascending=False)
        .head(15)
    )

    district_stats["gia_ty"] = (
        district_stats["gia_trung_binh"] / 1e9
    )

    fig3 = px.bar(
        district_stats.sort_values("gia_ty"),
        x="gia_ty",
        y="district",
        orientation="h",
        text="gia_ty",
        labels={
            "gia_ty": "Giá trung bình (tỷ đồng)",
            "district": "Quận"
        },
        title="Giá nhà trung bình theo quận",
        color_discrete_sequence=["#279B80"]
    )

    fig3.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside"
    )

    fig3.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )

    st.plotly_chart(fig3, use_container_width=True)

    # ======================================
    # 9. SỐ LƯỢNG TIN THEO QUẬN
    # ======================================

    st.subheader("Số lượng căn nhà theo khu vực")

    district_count = (
        filtered_df["district"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    district_count.columns = ["district", "count"]

    fig4 = px.bar(
        district_count,
        x="district",
        y="count",
        labels={
            "district": "Quận",
            "count": "Số lượng căn nhà"
        },
        title="Top 10 khu vực có nhiều dữ liệu nhà ở",
        color_discrete_sequence=["#168C75"]
    )

    fig4.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )

    st.plotly_chart(fig4, use_container_width=True)

    # ======================================
    # 10. GIÁ THEO SỐ PHÒNG NGỦ
    # ======================================

    st.divider()
    st.subheader("4. So sánh giá theo số phòng ngủ")

    bed_df = filtered_df.dropna(subset=["bedrooms"]).copy()

    if bed_df.empty:
        st.info("Không có dữ liệu số phòng ngủ để vẽ biểu đồ.")
    else:
        # Gộp các căn từ 8 phòng ngủ trở lên thành một nhóm
        bed_df["bed_group"] = bed_df["bedrooms"].clip(upper=8).astype(int)

        bed_stats = (
            bed_df.groupby("bed_group")
            .agg(
                gia_trung_vi=("price", "median"),
                so_luong=("price", "count")
            )
            .reset_index()
        )

        bed_stats["gia_ty"] = bed_stats["gia_trung_vi"] / 1e9
        bed_stats["nhom"] = bed_stats["bed_group"].astype(str)
        bed_stats.loc[
            bed_stats["bed_group"] == 8, "nhom"
        ] = "8+"

        fig5 = px.bar(
            bed_stats,
            x="nhom",
            y="gia_ty",
            text="gia_ty",
            hover_data={"so_luong": True, "nhom": False},
            labels={
                "nhom": "Số phòng ngủ",
                "gia_ty": "Giá trung vị (tỷ đồng)",
                "so_luong": "Số lượng căn"
            },
            title="Giá nhà trung vị theo số phòng ngủ",
            color_discrete_sequence=["#279B80"]
        )

        fig5.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside"
        )

        fig5.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            showlegend=False
        )
        
        fig5.update_xaxes(type="category")

        st.plotly_chart(fig5, use_container_width=True)

        st.caption(
            f"Chỉ tính {len(bed_df):,} / {len(filtered_df):,} bản ghi "
            "có thông tin số phòng ngủ. "
            "Dùng giá trung vị vì giá nhà lệch mạnh về phía giá cao. "
            "Di chuột vào cột để xem số lượng căn của từng nhóm."
        )

    # ======================================
    # 11. HEATMAP TƯƠNG QUAN
    # ======================================

    st.divider()
    st.subheader("5. Ma trận tương quan giữa các thuộc tính")

    corr_labels = {
        "price": "Giá",
        "area": "Diện tích",
        "bedrooms": "Phòng ngủ",
        "bathrooms": "Phòng vệ sinh",
        "floors": "Số tầng",
        "frontage_width": "Mặt tiền"
    }

    corr_df = filtered_df[list(corr_labels)].rename(columns=corr_labels)

    if len(corr_df) < 2:
        st.info("Chưa đủ dữ liệu để tính tương quan.")
    else:
        # Spearman ít bị ảnh hưởng bởi giá trị cực đoan hơn Pearson
        corr_matrix = corr_df.corr(method="spearman")

        fig6 = px.imshow(
            corr_matrix,
            text_auto=".2f",
            zmin=-1,
            zmax=1,
            color_continuous_scale="RdBu_r",
            aspect="auto",
            title="Hệ số tương quan Spearman"
        )

        fig6.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        st.plotly_chart(fig6, use_container_width=True)

        st.caption(
            "Giá trị gần 1: hai thuộc tính cùng tăng. "
            "Gần -1: một tăng, một giảm. Gần 0: ít liên quan. "
            "Tương quan không có nghĩa là quan hệ nhân quả. "
            "Các ô thiếu dữ liệu được bỏ qua theo từng cặp thuộc tính."
        )

    # ======================================
    # 12. BOXPLOT GIÁ THEO QUẬN
    # ======================================

    st.divider()
    st.subheader("6. Phân bố giá nhà theo quận/huyện")

    district_counts = filtered_df["district"].value_counts()

    if len(district_counts) == 0:
        st.info("Không có dữ liệu quận/huyện để vẽ biểu đồ.")
    else:
        max_districts = min(30, len(district_counts))
        top_n = st.slider(
            "Số quận/huyện hiển thị (theo số lượng tin nhiều nhất)",
            min_value=min(3, max_districts),
            max_value=max_districts,
            value=min(10, max_districts),
            key="analysis_boxplot_top_n"
        )

        top_districts = district_counts.head(top_n).index

        box_df = filtered_df[
            filtered_df["district"].isin(top_districts)
        ].copy()
        box_df["price_billion"] = box_df["price"] / 1e9

        # Sắp xếp quận theo giá trung vị để dễ so sánh
        order = (
            box_df.groupby("district")["price_billion"]
            .median()
            .sort_values(ascending=False)
            .index
            .tolist()
        )

        fig7 = px.box(
            box_df,
            x="district",
            y="price_billion",
            category_orders={"district": order},
            points=False,
            log_y=True,
            labels={
                "district": "Quận/huyện",
                "price_billion": "Giá nhà (tỷ đồng, thang log)"
            },
            title="Phân bố giá nhà theo quận/huyện",
            color_discrete_sequence=["#279B80"]
        )

        fig7.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            showlegend=False
        )

        st.plotly_chart(fig7, use_container_width=True)

        st.caption(
            "Hộp thể hiện 50% số tin ở giữa, vạch trong hộp là giá trung vị. "
            "Trục giá dùng thang log vì giá nhà chênh lệch rất lớn. "
            "Các quận được sắp xếp theo giá trung vị giảm dần."
        )

    # ======================================
    # 13. BẢNG THỐNG KÊ
    # ======================================

    st.divider()
    st.subheader("Bảng thống kê chi tiết")

    summary = (
        filtered_df.groupby("district")
        .agg(
            so_luong=("price", "count"),
            gia_trung_binh=("price", "mean"),
            gia_thap_nhat=("price", "min"),
            gia_cao_nhat=("price", "max"),
            dien_tich_tb=("area", "mean")
        )
        .reset_index()
    )

    summary["gia_trung_binh"] = (
        summary["gia_trung_binh"] / 1e9
    ).round(2)

    summary["gia_thap_nhat"] = (
        summary["gia_thap_nhat"] / 1e9
    ).round(2)

    summary["gia_cao_nhat"] = (
        summary["gia_cao_nhat"] / 1e9
    ).round(2)

    summary["dien_tich_tb"] = (
        summary["dien_tich_tb"].round(2)
    )

    summary = summary.rename(columns={
        "district": "Quận",
        "so_luong": "Số lượng căn",
        "gia_trung_binh": "Giá trung bình (tỷ)",
        "gia_thap_nhat": "Giá thấp nhất (tỷ)",
        "gia_cao_nhat": "Giá cao nhất (tỷ)",
        "dien_tich_tb": "Diện tích TB (m²)"
    })

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    st.success("Hoàn thành phân tích dữ liệu!")

