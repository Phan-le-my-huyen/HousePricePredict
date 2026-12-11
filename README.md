# HousePricePredict

## 1. Giới thiệu đề tài

**Ứng dụng dự đoán giá nhà sử dụng Machine Learning**

HousePricePredict là ứng dụng được xây dựng bằng Python, kết hợp tiền xử lý dữ liệu, phân tích và trực quan hóa, Machine Learning, cơ sở dữ liệu SQLite và giao diện Streamlit.

Ứng dụng hướng đến hỗ trợ người dùng quản lý, tra cứu, phân tích dữ liệu bất động sản và tham khảo giá rao bán nhà dựa trên các đặc điểm của bất động sản tại Thành phố Hồ Chí Minh.

Đây là sản phẩm đồ án cuối kỳ môn lập trình Python, phục vụ mục đích học tập và nghiên cứu.

## 2. Thông tin đồ án

- Trường: Đại học Sư phạm Thành phố Hồ Chí Minh.
- Khoa: Công nghệ thông tin.
- Mã lớp học phần: 2611COMP180402.
- Nhóm thực hiện: PYTHON.
- Giảng viên hướng dẫn: ThS. Lương Trần Hy Hiến.

## 3. Thành viên và phân công nhiệm vụ

| Thành viên | Vai trò | Nhiệm vụ |
|---|---|---|
| Phan Lê Mỹ Huyền | TV1 – Data Processing | Thu thập, khảo sát, tiền xử lý và làm sạch dữ liệu |
| Nguyễn Kim Thùy Hương | TV2 – Machine Learning | Xây dựng, huấn luyện và đánh giá mô hình dự đoán |
| Nguyễn Thị Anh Thu | TV3 – Database | Thiết kế SQLite, CRUD, tìm kiếm và lưu trữ lịch sử |
| Lê Thị Thanh Ngân | TV4 – UI & Integration | Xây dựng giao diện Streamlit, trực quan hóa và tích hợp hệ thống |

## 4. Mục tiêu và phạm vi

### 4.1. Mục tiêu

- Xây dựng quy trình xử lý dữ liệu bất động sản thực tế.
- Phân tích và trực quan hóa dữ liệu nhà ở.
- Huấn luyện và đánh giá các mô hình Machine Learning.
- Dự đoán giá nhà dựa trên thông tin đầu vào.
- Quản lý dữ liệu bằng SQLite.
- Hỗ trợ thêm, sửa, xóa, tìm kiếm và lọc dữ liệu.
- Lưu trữ và tra cứu lịch sử dự đoán.
- Xây dựng ứng dụng có giao diện trực quan, dễ sử dụng.

### 4.2. Phạm vi

- Khu vực: Thành phố Hồ Chí Minh theo địa danh của nguồn dữ liệu.
- Đối tượng: Nhà ở, ưu tiên nhà riêng và nhà phố.
- Giá bán: Việt Nam đồng (VND).
- Diện tích: Mét vuông (m²).

Không tập trung vào đất nền, căn hộ chung cư, căn hộ dịch vụ,
nhà xưởng, bất động sản thương mại chuyên dụng và tin chỉ cho thuê.

Giá dự đoán là giá rao bán tham khảo, không phải giá giao dịch
thực tế hoặc kết quả thẩm định giá chuyên nghiệp.

## 5. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Pandas | Xử lý và phân tích dữ liệu |
| NumPy | Xử lý dữ liệu số |
| PyArrow | Đọc dữ liệu Parquet |
| Scikit-learn | Xây dựng và đánh giá mô hình Machine Learning |
| Joblib | Lưu trữ và tải mô hình |
| SQLite | Lưu trữ và quản lý dữ liệu theo thiết kế hệ thống |
| Streamlit | Xây dựng giao diện ứng dụng |
| Matplotlib | Trực quan hóa dữ liệu |
| Seaborn | Biểu đồ thống kê |
| Plotly | Biểu đồ tương tác |
| Unittest | Kiểm thử mã nguồn |
| Git và GitHub | Quản lý phiên bản và phát triển nhóm |

## 6. Nguồn dữ liệu

- Tên bộ dữ liệu: Vietnam Real Estates.
- Đơn vị cung cấp: TiniX AI.
- Nền tảng: Hugging Face.
- Giấy phép được công bố: CC BY-NC 4.0.
- Định dạng dữ liệu gốc: Parquet.

Nguồn dữ liệu:

https://huggingface.co/datasets/tinixai/vietnam-real-estates

Nhóm sử dụng một phần của bộ dữ liệu được công bố.
Dữ liệu gốc được lưu riêng để phục vụ việc đối chiếu
và tái thực hiện quy trình tiền xử lý.

### 6.1. Kết quả tiền xử lý dữ liệu V2

| Giai đoạn | Số bản ghi |
|---|---:|
| Dữ liệu gốc | 350.075 |
| Dữ liệu ngoài phạm vi sơ bộ | 272.604 |
| Dữ liệu thuộc phạm vi sơ bộ | 77.471 |
| Dữ liệu có giá hoặc diện tích không hợp lệ | 2.146 |
| Dữ liệu sau tiền xử lý sơ bộ | 75.325 |
| Dữ liệu tách riêng ở bước rà soát | 30.180 |
| Dữ liệu sạch cuối cùng V2 | 45.145 |

Dữ liệu sạch gồm 45.145 bản ghi và 11 thuộc tính,
được lưu tại:

`data/processed/cleaned_data.csv`

### 6.2. Các thuộc tính dữ liệu

| Thuộc tính | Ý nghĩa | Đơn vị |
|---|---|---|
| price | Giá rao bán nhà | VND |
| area | Diện tích theo tin đăng | m² |
| district | Quận/huyện | |
| ward | Phường/xã | |
| bedrooms | Số phòng ngủ | Phòng |
| bathrooms | Số phòng vệ sinh | Phòng |
| floors | Số tầng | Tầng |
| frontage_width | Chiều rộng mặt tiền | m |
| province | Tỉnh/thành phố | |
| house_type | Loại nhà | |
| street | Tên đường | |

Biến mục tiêu của bài toán Machine Learning là `price`.

Các thuộc tính đầu vào được lựa chọn dựa trên
đặc điểm của bất động sản và kết quả thử nghiệm mô hình.

## 7. Quy trình hoạt động của hệ thống

```mermaid
flowchart TD
    A[Dữ liệu bất động sản gốc] --> B[Tiền xử lý dữ liệu]
    B --> C[Dữ liệu sạch V2]
    C --> D[Huấn luyện Machine Learning]
    C --> E[Cơ sở dữ liệu SQLite]
    C --> F[Phân tích và trực quan hóa]
    D --> G[Mô hình dự đoán]
    G --> H[Ứng dụng Streamlit]
    E --> H
    F --> H
    H --> I[Người dùng]
```

Sơ đồ mô tả kiến trúc mục tiêu của hệ thống,
bao gồm các thành phần đang được tích hợp.

## 8. Mô hình Machine Learning

Nhóm thực hiện thử nghiệm các thuật toán hồi quy:

- Linear Regression.
- Decision Tree Regression.
- Random Forest Regression.

Các chỉ số đánh giá:

- MAE (Mean Absolute Error).
- RMSE (Root Mean Squared Error).
- R² (Coefficient of Determination).

### Kết quả đánh giá hiện tại

| Mô hình | MAE (tỷ VND) | RMSE (tỷ VND) | R² |
|---|---:|---:|---:|
| Linear Regression | 11,354 | 107,954 | -11,383 |
| Decision Tree | 5,626 | 18,893 | 0,6207 |
| Random Forest | 4,649 | 15,829 | 0,7338 |

Random Forest đạt kết quả tốt nhất trong lần đánh giá hiện tại.

Các kết quả trên là kết quả thử nghiệm ban đầu.
Nhóm cần tiếp tục kiểm soát sự trùng lặp giữa tập train
và test, hoàn thiện phương pháp lựa chọn mô hình và
cập nhật kết quả sau khi đánh giá lại.

Mô hình đã lưu:

`machine_learning/saved_model.joblib`

Báo cáo đánh giá:

- [Model Evaluation CSV](reports/model_evaluation.csv)
- [Model Evaluation Report](reports/model_evaluation.md)

## 9. Các chức năng của ứng dụng

### Trang tổng quan

- Hiển thị thông tin chung về ứng dụng.
- Hiển thị các chỉ số thống kê dữ liệu.

### Quản lý dữ liệu

- Hiển thị danh sách dữ liệu nhà ở.
- Tìm kiếm và lọc theo các tiêu chí.
- Xuất dữ liệu CSV.
- Thêm, sửa và xóa dữ liệu thông qua SQLite
  (đang phát triển và tích hợp).

### Phân tích dữ liệu

- Thống kê giá bán và diện tích.
- Phân tích dữ liệu theo khu vực.
- Trực quan hóa các đặc điểm bất động sản.

### Dự đoán giá nhà

- Nhập các thông tin của bất động sản.
- Kiểm tra dữ liệu đầu vào.
- Sử dụng mô hình Machine Learning để dự đoán giá
  (đang tích hợp với giao diện).

### Lịch sử dự đoán

- Hiển thị thông tin lịch sử dự đoán.
- Lưu trữ lâu dài bằng SQLite
  (đang phát triển và tích hợp).

## 10. Cấu trúc thư mục hiện tại

```text
HousePricePredict/
|
|-- data/
|   |-- processed/
|       |-- cleaned_data.csv
|
|-- preprocessing/
|   |-- preprocessing.py
|   |-- classify_data.py
|   |-- classify_data_v4.py
|   |-- review_and_clean.py
|   |-- finalize_member1.py
|   |-- inspect_data.py
|   |-- inspect_anomalies.py
|   |-- test_member1.py
|   |-- legacy_decisions.json
|
|-- machine_learning/
|   |-- __init__.py
|   |-- train_model.py
|   |-- predict.py
|   |-- evaluate_model.py
|   |-- pipeline_components.py
|   |-- saved_model.joblib
|
|-- views/
|   |-- data_analysis.py
|   |-- data_management.py
|   |-- price_prediction.py
|   |-- prediction_history.py
|
|-- reports/
|   |-- data_dictionary.csv
|   |-- data_inspection.txt
|   |-- data_quality_report.md
|   |-- model_contract.json
|   |-- preprocessing_stats.json
|   |-- model_evaluation.csv
|   |-- model_evaluation.md
|
|-- app.py
|-- README.md
|-- README_MEMBER1.md
|-- requirements_member1.txt
|-- .gitignore
```

Thư mục và mã nguồn cơ sở dữ liệu sẽ được bổ sung
khi hoàn thành phần tích hợp SQLite.

## 11. Hướng dẫn cài đặt và chạy ứng dụng

### 11.1. Yêu cầu môi trường

- Python.
- Git.
- Visual Studio Code hoặc IDE tương đương.
- Trình duyệt web.

Khuyến nghị sử dụng cùng phiên bản Python và Scikit-learn
với môi trường đã huấn luyện mô hình.

### 11.2. Tải mã nguồn

Mở PowerShell và thực hiện:

```powershell
git clone https://github.com/Phan-le-my-huyen/HousePricePredict.git
cd HousePricePredict
```

### 11.3. Tạo môi trường ảo

```powershell
py -m venv .venv
```

### 11.4. Cài đặt thư viện

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements_member1.txt
```

```powershell
.\.venv\Scripts\python.exe -m pip install scikit-learn joblib streamlit matplotlib seaborn plotly
```

Các lệnh trên phục vụ chạy thử phiên bản hiện tại.

Cần kiểm tra tính tương thích của Scikit-learn với mô hình
đã lưu. Nhóm sẽ thống nhất phiên bản thư viện và bổ sung
file requirements.txt chung trước khi phát hành bản cuối.

### 11.5. Chạy ứng dụng

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Truy cập địa chỉ hiển thị trong Terminal, mặc định:

http://localhost:8501

Nếu Streamlit yêu cầu nhập email trong lần chạy đầu tiên,
có thể để trống và nhấn Enter.

Không cần tải dữ liệu Parquet hoặc huấn luyện lại mô hình
nếu chỉ sử dụng dữ liệu sạch và mô hình đã được bàn giao.

## 12. Kiểm thử

### Kiểm thử tiền xử lý dữ liệu

```powershell
.\.venv\Scripts\python.exe preprocessing/test_member1.py
```

Kết quả đã ghi nhận:

```text
Ran 6 tests

OK
```

Tổng số bài kiểm thử thành công: 6/6.

### Tái tạo dữ liệu sạch

Chỉ thực hiện khi cần tái tạo dữ liệu và đã có file:

`data/raw/house_raw.parquet`

Sao lưu các báo cáo đã chỉnh sửa trước khi chạy lại.

```powershell
.\.venv\Scripts\python.exe preprocessing/finalize_member1.py
```

Kết quả đã ghi nhận:

```text
Preprocessed: 75325; final: 45145; held: 30180
```

Kiểm thử mô hình, cơ sở dữ liệu, giao diện và tích hợp
toàn hệ thống sẽ được cập nhật theo phiên bản cuối cùng.

## 13. Tiến độ thực hiện

- [x] Thu thập và khảo sát dữ liệu.
- [x] Tiền xử lý và làm sạch dữ liệu V2.
- [x] Xây dựng từ điển và báo cáo chất lượng dữ liệu.
- [x] Kiểm thử quy trình tiền xử lý.
- [x] Xây dựng và huấn luyện các mô hình Machine Learning.
- [x] Lưu mô hình và kết quả đánh giá ban đầu.
- [x] Xây dựng giao diện Streamlit.
- [x] Xây dựng chức năng phân tích và trực quan hóa.
- [ ] Hoàn thiện phương pháp đánh giá mô hình.
- [ ] Hoàn thiện cơ sở dữ liệu SQLite và CRUD.
- [ ] Tích hợp mô hình Machine Learning vào giao diện.
- [ ] Tích hợp cơ sở dữ liệu và lịch sử dự đoán.
- [ ] Kiểm thử toàn bộ ứng dụng.
- [ ] Hoàn thiện báo cáo và slide thuyết trình.

## 14. Hạn chế và hướng phát triển

### Hạn chế

- Dữ liệu phản ánh giá rao bán, không phải giá giao dịch.
- Phạm vi dữ liệu giới hạn tại Thành phố Hồ Chí Minh.
- Một số thuộc tính có tỷ lệ thiếu cao.
- Dữ liệu chưa phản ánh đầy đủ biến động thị trường hiện tại.
- Các quy tắc phân loại vẫn có khả năng xảy ra sai sót.
- Mô hình dự đoán có thể có sai số lớn đối với các
  bất động sản nằm ngoài phân bố dữ liệu huấn luyện.

### Hướng phát triển

- Bổ sung và cập nhật dữ liệu bất động sản.
- Cải thiện chất lượng dữ liệu đầu vào.
- Tối ưu hóa mô hình Machine Learning.
- Hoàn thiện khả năng quản lý và tìm kiếm dữ liệu.
- Nâng cao trải nghiệm người dùng.
- Nghiên cứu triển khai ứng dụng trực tuyến.

## 15. Tài liệu dự án

- [Hướng dẫn thành viên 1](README_MEMBER1.md)
- [Báo cáo chất lượng dữ liệu](reports/data_quality_report.md)
- [Từ điển dữ liệu](reports/data_dictionary.csv)
- [Quy ước dữ liệu Machine Learning](reports/model_contract.json)
- [Thống kê tiền xử lý](reports/preprocessing_stats.json)
- [Báo cáo đánh giá mô hình](reports/model_evaluation.md)

## 16. Tài liệu tham khảo

- [Python Documentation](https://docs.python.org/3/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Vietnam Real Estates Dataset](https://huggingface.co/datasets/tinixai/vietnam-real-estates)

## 17. Điều khoản sử dụng

Dự án được thực hiện với mục đích học tập và nghiên cứu.

Việc sử dụng và chia sẻ bộ dữ liệu cần tuân thủ
giấy phép CC BY-NC 4.0 được công bố tại nguồn dữ liệu
và các quy định liên quan đến bảo vệ thông tin cá nhân.

Kết quả dự đoán chỉ mang tính tham khảo, không thay thế
cho hoạt động thẩm định giá bất động sản chuyên nghiệp.

---

HousePricePredict – Nhóm PYTHON

Khoa Công nghệ thông tin

Trường Đại học Sư phạm Thành phố Hồ Chí Minh