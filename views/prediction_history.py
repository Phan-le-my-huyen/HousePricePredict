
import streamlit as st
import pandas as pd


def render_prediction_history():

    st.markdown("""
        <style>
        .history-title {
            color: #183D3D;
            font-size: 30px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .history-description {
            color: #819391;
            font-size: 14px;
            margin-bottom: 25px;
        }

        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid #E5ECEA;
            padding: 18px;
            border-radius: 12px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="history-title">LỊCH SỬ DỰ ĐOÁN</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="history-description">'
        'Theo dõi và tra cứu các kết quả dự đoán giá nhà'
        '</div>',
        unsafe_allow_html=True
    )

    # Khởi tạo lịch sử tạm thời
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []

    history = st.session_state["prediction_history"]

    # Thống kê
    st.subheader("Thống kê lịch sử")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Tổng số dự đoán", len(history))

    if history:
        df = pd.DataFrame(history)

        prices = pd.to_numeric(
            df["predicted_price"], errors="coerce"
        ).dropna()

        with col2:
            average = prices.mean() if not prices.empty else 0
            st.metric(
                "Giá dự đoán trung bình",
                f"{average / 1e9:.2f} tỷ"
            )

        with col3:
            highest = prices.max() if not prices.empty else 0
            st.metric(
                "Giá dự đoán cao nhất",
                f"{highest / 1e9:.2f} tỷ"
            )

        st.divider()

        # Tìm kiếm
        st.subheader("Tra cứu lịch sử")

        search = st.text_input(
            "Tìm kiếm theo quận hoặc đường",
            placeholder="Nhập thông tin cần tìm..."
        )

        filtered = df.copy()

        if search.strip():
            searchable = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search.strip(),
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = filtered[searchable]

        st.write(
            f"Tìm thấy {len(filtered):,} kết quả"
        )

        # Hiển thị bảng
        st.subheader("Danh sách dự đoán")

        display = filtered.copy()

        if "predicted_price" in display.columns:
            display["predicted_price"] = (
                pd.to_numeric(
                    display["predicted_price"],
                    errors="coerce"
                ) / 1e9
            ).round(2)

        display = display.rename(columns={
            "created_at": "Thời gian",
            "district": "Quận",
            "ward": "Phường",
            "street": "Đường",
            "area": "Diện tích (m²)",
            "bedrooms": "Phòng ngủ",
            "bathrooms": "Phòng tắm",
            "predicted_price": "Giá dự đoán (tỷ)"
        })

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

        # Xuất lịch sử
        csv = filtered.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "Tải lịch sử dự đoán",
            data=csv,
            file_name="prediction_history.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Chưa có lịch sử dự đoán. "
            "Hãy thực hiện dự đoán giá nhà để lưu kết quả."
        )
