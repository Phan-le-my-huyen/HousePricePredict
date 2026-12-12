# Báo cáo đánh giá mô hình Machine Learning

## 1. Thiết lập huấn luyện

- Tổng số bản ghi: 45,145
- Tập Train: 36,152
- Tập Test: 8,993
- Phương pháp chia: GroupShuffleSplit.
- Tỷ lệ chia mục tiêu: 80/20.
- Random state: 42.
- Cross-Validation: GroupKFold, 5 folds.
- Số nhóm Train: 31,498
- Số nhóm Test: 7,875
- Số nhóm trùng Train/Test: 0
- Biến mục tiêu: price (VND).
- Đặc trưng: area, bedrooms, bathrooms, floors, frontage_width, tong_so_phong, dien_tich_san, district, ward.

## 2. Kết quả Cross-Validation

| Mô hình | CV RMSE (tỷ VND) |
|---|---:|
| LinearRegression | 72.370 |
| DecisionTreeRegressor | 16.511 |
| RandomForestRegressor | 15.170 |

## 3. Mô hình được lựa chọn

- Mô hình: RandomForestRegressor.
- Tiêu chí: CV RMSE thấp nhất trên tập Train.

## 4. Kết quả trên tập Test

| Chỉ số | Kết quả |
|---|---:|
| MAE (tỷ VND) | 4.822 |
| RMSE (tỷ VND) | 14.302 |
| R² | 0.7524 |

## 5. Nhận xét

Tập Test chỉ được sử dụng để đánh giá mô hình đã được lựa chọn bằng Cross-Validation.

Các bản ghi có đặc trưng giống nhau được đưa vào cùng một nhóm để hạn chế rò rỉ dữ liệu.

Do dữ liệu không có mã định danh bất động sản, chưa thể loại trừ hoàn toàn các tin đăng lại.

Giá dự đoán chỉ mang tính tham khảo, không phải giá giao dịch thực tế.
