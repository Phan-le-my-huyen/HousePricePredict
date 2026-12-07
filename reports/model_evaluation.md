# Báo cáo Đánh giá và Lựa chọn Mô hình Machine Learning

## 1. Thiết lập huấn luyện
- **Dữ liệu huấn luyện / kiểm thử:** 36,116 dòng train (80%) / 9,029 dòng test (20%), `random_state=42`.
- **Đặc trưng đầu vào (`X`):** `area, bedrooms, bathrooms, floors, frontage_width, tong_so_phong, dien_tich_san, district, ward`.
- **Biến mục tiêu (`y`):** `price` (đơn vị: VND, áp dụng biến đổi `log1p` khi huấn luyện để xử lý phân phối lệch phải).

## 2. Bảng so sánh kết quả trên tập kiểm thử (Test Set)

| Model | CV_RMSE (Tỷ VND) | Test_MAE (Tỷ VND) | Test_RMSE (Tỷ VND) | Test_R2 | Test_MAE (VND) | Test_RMSE (VND) |
| --- | --- | --- | --- | --- | --- | --- |
| LinearRegression | 63.461 | 11.354 | 107.954 | -11.383 | 11353884451.0 | 107954092092.0 |
| DecisionTreeRegressor | 16.016 | 5.626 | 18.893 | 0.6207 | 5625557605.0 | 18892935002.0 |
| RandomForestRegressor | 14.114 | 4.649 | 15.829 | 0.7338 | 4649439338.0 | 15828978374.0 |

## 3. Kết luận lựa chọn mô hình
- **Mô hình được chọn triển khai:** **RandomForestRegressor** (`Test_R2 = 0.7338`).
- **Nhận xét:** `LinearRegression` cho hệ số $R^2$ âm do quan hệ giá nhà – khu vực mang tính phi tuyến mạnh và bị ngoại suy quá đà khi nghịch đảo hàm mũ `expm1`. `RandomForestRegressor` kết hợp biến đổi `log1p(price)` và các đặc trưng tổng hợp (`tong_so_phong`, `dien_tich_san`) đạt sai số thấp nhất và ổn định nhất trên cả 5-fold Cross-Validation lẫn tập Test độc lập.