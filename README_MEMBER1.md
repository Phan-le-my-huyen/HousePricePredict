# HousePricePredict 

## 1. Giới thiệu

Đề tài: Ứng dụng dự đoán giá nhà bằng Machine Learning.

Thành viên 1 phụ trách thu thập, khảo sát, chuẩn hóa, phân loại và làm sạch dữ liệu nhà ở để phục vụ quá trình huấn luyện mô hình, phân tích dữ liệu và tích hợp ứng dụng.

## 2. Nguồn dữ liệu

- Dataset: Vietnam Real Estates.
- Đơn vị cung cấp: TiniX AI.
- Nguồn: https://huggingface.co/datasets/tinixai/vietnam-real-estates
- Giấy phép công bố: CC BY-NC 4.0.
- Phạm vi: Nhà ở tại TP. Hồ Chí Minh theo địa danh trong dữ liệu nguồn.
- Đơn vị giá: VND.
- Đơn vị diện tích: m².

Dữ liệu gốc được lưu tại `data/raw/house_raw.parquet`.

## 3. Công nghệ sử dụng

- Python: Ngôn ngữ lập trình.
- Pandas: Đọc, khảo sát và xử lý dữ liệu.
- NumPy: Xử lý dữ liệu số.
- PyArrow: Hỗ trợ đọc dữ liệu Parquet.
- Unittest: Kiểm thử chương trình.

## 4. Cấu trúc mã nguồn

| File                                |         Chức năng                                    |
|-------------------------------------|------------------------------------------------------|
| preprocessing/preprocessing.py      | Đọc, khảo sát và tiền xử lý dữ liệu                  |
| preprocessing/classify_data_v4.py   | Phân loại tin đăng nhà ở                             |
| preprocessing/review_and_clean.py   | Rà soát giá, diện tích và dữ liệu bất thường         |
| preprocessing/finalize_member1.py   | Điều phối toàn bộ quy trình và xuất dữ liệu cuối cùng |
| preprocessing/test_member1.py       | Kiểm thử chương trình                                 |
| preprocessing/legacy_decisions.json | Lưu các quyết định rà soát trước đó                   |

## 5. Hướng dẫn cài đặt

Mở thư mục HousePricePredict trong VS Code.

Kiểm tra phiên bản Python:

```powershell
py --version
```

Cài đặt các thư viện cần thiết:

```powershell
py -m pip install -r requirements_member1.txt
```

## 6. Hướng dẫn chạy chương trình

### Kiểm thử

```powershell
py preprocessing/test_member1.py
```

Kết quả kiểm thử đã ghi nhận:

```text
Ran 6 tests
OK
```

### Chạy toàn bộ quy trình tiền xử lý

Đảm bảo file `data/raw/house_raw.parquet` tồn tại.

```powershell
py preprocessing/finalize_member1.py
```

Kết quả đã ghi nhận trên bộ dữ liệu hiện tại:

```text
Preprocessed: 75325; final: 45145; held: 30180
```

File dữ liệu cuối cùng được lưu tại:

`data/processed/cleaned_data.csv`

Lưu ý: Chương trình có thể tạo lại các báo cáo tự động. Cần sao lưu báo cáo đã bổ sung nội dung thủ công trước khi chạy lại.

## 7. Kết quả thực hiện

| Chỉ tiêu    | Kết quả |
|-------------|---------|
| Dữ liệu gốc | 350.075 dòng |
| Dữ liệu thuộc phạm vi sơ bộ | 77.471 dòng |
| Dữ liệu sau tiền xử lý sơ bộ | 75.325 dòng |
| Dữ liệu sạch V2 | 45.145 dòng |
| Dữ liệu tách riêng ở bước rà soát | 30.180 dòng |
| Số thuộc tính đầu ra | 11 |
| Tin đăng được rà soát mẫu bằng AI | 120 |
| Kiểm thử thành công | 6/6 |

## 8. Hướng dẫn sử dụng dữ liệu đầu ra

Đọc dữ liệu bằng Pandas:

```python
import pandas as pd

df = pd.read_csv("data/processed/cleaned_data.csv")

print(df.shape)
print(df.head())
```

Biến mục tiêu:

- `price`: Giá rao bán nhà, đơn vị VND.

Đặc trưng đề xuất cho mô hình cơ sở:

- `area`: Diện tích.
- `district`: Quận/huyện.

Các đặc trưng có thể thử nghiệm bổ sung:

- `ward`: Phường/xã.
- `bedrooms`: Số phòng ngủ.
- `bathrooms`: Số phòng vệ sinh.
- `frontage_width`: Chiều rộng mặt tiền.
- `floors`: Số tầng.

Cột floors có tỷ lệ thiếu cao nên cần cân nhắc trước khi sử dụng.

Thành viên 2 thực hiện lựa chọn đặc trưng, điền giá trị thiếu và mã hóa dữ liệu trong Pipeline phục vụ Machine Learning.

## 9. Tài liệu đi kèm

| File | Nội dung |
|------|---|
| reports/data_quality_report.md | Báo cáo chi tiết quá trình xử lý và chất lượng dữ liệu |
| reports/data_dictionary.csv    | Từ điển dữ liệu |
| reports/model_contract.json     | Quy ước dữ liệu phục vụ Machine Learning |
| reports/preprocessing_stats.json | Thống kê quá trình xử lý |
| reports/review_manifest.csv     | Trạng thái xử lý từng bản ghi |
| reports/review_sample.csv       | Mẫu tin đăng phục vụ rà soát |
| reports/review_sample_da_ra_soat.csv | Kết quả rà soát mẫu có hỗ trợ AI |

Các file thuộc phiên bản cũ được lưu trong thư mục `archive/`.

## 10. Lưu ý khi sử dụng

- Không chỉnh sửa trực tiếp dữ liệu gốc.
- Không sử dụng giá/m² hoặc các thuộc tính suy ra từ giá mục tiêu làm đặc trưng đầu vào.
- Cần kiểm tra các bản ghi tương tự khi chia tập train/test.
- Dữ liệu là giá rao bán, không phải giá giao dịch thực tế.
- Dữ liệu trung gian ghi nhận tin đăng từ 01/06/2025 đến 30/07/2025.
- Phương pháp phân loại dựa trên quy tắc nên vẫn có khả năng sai sót.
- Kết quả rà soát bằng AI chưa được xác minh độc lập.
- Tuân thủ giấy phép dữ liệu và quy định bảo vệ thông tin cá nhân khi chia sẻ.
- Các thành viên cần thống nhất danh sách đặc trưng và chấp nhận những hạn chế của dữ liệu trước khi tích hợp chính thức.

Kết quả dự đoán của ứng dụng chỉ phục vụ mục đích học tập và tham khảo.

Chi tiết về quy trình xử lý, các ngưỡng sàng lọc và chất lượng dữ liệu được trình bày trong `reports/data_quality_report.md`.