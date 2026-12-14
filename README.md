
# 🏡 HousePricePredict

**Ứng dụng dự đoán giá nhà tại Thành phố Hồ Chí Minh sử dụng Machine Learning**

![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-Web_App-FF4B4B)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-Random_Forest-168B73)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![Purpose](https://img.shields.io/badge/Purpose-Education-blue)

---

## Danh sách các mục

1. [Giới thiệu đề tài](#1-giới-thiệu-đề-tài)
2. [Thông tin đồ án](#2-thông-tin-đồ-án)
3. [Thành viên và phân công](#3-thành-viên-và-phân-công)
4. [Mục tiêu và phạm vi](#4-mục-tiêu-và-phạm-vi)
5. [Công nghệ sử dụng](#5-công-nghệ-sử-dụng)
6. [Nguồn dữ liệu và tiền xử lý](#6-nguồn-dữ-liệu-và-tiền-xử-lý)
7. [Kiến trúc hệ thống](#7-kiến-trúc-hệ-thống)
8. [Mô hình Machine Learning](#8-mô-hình-machine-learning)
9. [Cơ sở dữ liệu](#9-cơ-sở-dữ-liệu)
10. [Chức năng ứng dụng](#10-chức-năng-ứng-dụng)
11. [Cấu trúc thư mục](#11-cấu-trúc-thư-mục)
12. [Hướng dẫn cài đặt](#12-hướng-dẫn-cài-đặt)
13. [Kiểm thử hệ thống](#13-kiểm-thử-hệ-thống)
14. [Tái tạo dữ liệu và mô hình](#14-tái-tạo-dữ-liệu-và-mô-hình)
15. [Hạn chế và hướng phát triển](#15-hạn-chế-và-hướng-phát-triển)
16. [Tài liệu dự án](#16-tài-liệu-dự-án)
17. [Tài liệu tham khảo](#17-tài-liệu-tham-khảo)
18. [Điều khoản sử dụng](#18-điều-khoản-sử-dụng)

---

## 1. Giới thiệu đề tài

HousePricePredict là ứng dụng được xây dựng bằng Python,
kết hợp tiền xử lý dữ liệu, phân tích dữ liệu,
Machine Learning, cơ sở dữ liệu SQLite và giao diện Streamlit.

Ứng dụng hỗ trợ người dùng:

- Tra cứu thông tin bất động sản.
- Quản lý dữ liệu nhà ở.
- Phân tích và trực quan hóa dữ liệu.
- Ước tính giá rao bán nhà dựa trên các đặc điểm đầu vào.
- Lưu trữ và tra cứu lịch sử dự đoán.

Dự án được thực hiện trong khuôn khổ đồ án cuối kỳ
môn Lập trình Python, phục vụ mục đích học tập
và nghiên cứu.

## 2. Thông tin đồ án

| Nội dung | Thông tin |
|---|---|
| Trường | Đại học Sư phạm Thành phố Hồ Chí Minh |
| Khoa | Công nghệ thông tin |
| Mã lớp học phần | 2611COMP180402 |
| Nhóm thực hiện | PYTHON |
| Giảng viên hướng dẫn | ThS. Lương Trần Hy Hiến |
| Đề tài | Ứng dụng dự đoán giá nhà sử dụng Machine Learning |

## 3. Thành viên và phân công

| STT | Thành viên | Vai trò | Nhiệm vụ chính |
|---|---|---|---|
| 1 | Phan Lê Mỹ Huyền | Data Processing | Thu thập, khảo sát, tiền xử lý và làm sạch dữ liệu |
| 2 | Nguyễn Kim Thùy Hương | Machine Learning | Xây dựng, huấn luyện và đánh giá mô hình |
| 3 | Nguyễn Thị Anh Thu | Database | Thiết kế SQLite, CRUD và lưu trữ lịch sử |
| 4 | Lê Thị Thanh Ngân | UI & Integration | Xây dựng giao diện, trực quan hóa và tích hợp hệ thống |

Các thành viên phối hợp thực hiện tích hợp, kiểm thử,
rà soát mã nguồn và hoàn thiện sản phẩm chung.

## 4. Mục tiêu và phạm vi

### 4.1. Mục tiêu

- Xây dựng quy trình xử lý dữ liệu bất động sản thực tế.
- Khảo sát, phân loại và làm sạch dữ liệu.
- Phân tích các đặc điểm của dữ liệu nhà ở.
- Thử nghiệm và so sánh các thuật toán hồi quy.
- Xây dựng mô hình dự đoán giá rao bán nhà.
- Quản lý dữ liệu bằng SQLite.
- Hỗ trợ thêm, sửa, xóa, tìm kiếm và lọc dữ liệu.
- Lưu trữ lịch sử dự đoán.
- Xây dựng giao diện trực quan, dễ sử dụng.

### 4.2. Phạm vi

- Khu vực: Thành phố Hồ Chí Minh theo địa danh
  trong nguồn dữ liệu.
- Đối tượng: Nhà ở, ưu tiên nhà riêng và nhà phố.
- Đơn vị giá: Việt Nam đồng (VND).
- Đơn vị diện tích: Mét vuông (m²).

Dự án không tập trung vào đất nền, căn hộ chung cư,
căn hộ dịch vụ, nhà xưởng, bất động sản thương mại
chuyên dụng và các tin chỉ cho thuê.

Giá được sử dụng trong dự án là giá rao bán,
không phải giá giao dịch thực tế.

## 5. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python 3.12 | Ngôn ngữ lập trình chính |
| Pandas | Xử lý và phân tích dữ liệu |
| NumPy | Tính toán và xử lý dữ liệu số |
| PyArrow | Đọc dữ liệu Parquet |
| Scikit-learn 1.6.1 | Huấn luyện và đánh giá mô hình |
| Joblib | Lưu trữ và tải mô hình |
| SQLite | Quản lý dữ liệu và lịch sử dự đoán |
| Streamlit | Xây dựng giao diện ứng dụng |
| Plotly | Trực quan hóa dữ liệu tương tác |
| HTML/CSS | Tùy chỉnh giao diện |
| Unittest | Kiểm thử mã nguồn |
| Git/GitHub | Quản lý phiên bản và làm việc nhóm |

## 6. Nguồn dữ liệu và tiền xử lý

### 6.1. Nguồn dữ liệu

- Tên bộ dữ liệu: Vietnam Real Estates.
- Đơn vị cung cấp: TiniX AI.
- Nền tảng: Hugging Face.
- Định dạng dữ liệu gốc: Parquet.
- Giấy phép được công bố: CC BY-NC 4.0.
- Ngày kiểm tra thông tin giấy phép: 05/12/2026.

Nguồn dữ liệu:

https://huggingface.co/datasets/tinixai/vietnam-real-estates

Nhóm sử dụng một phần của bộ dữ liệu được công bố
để thực hiện đề tài.

Dữ liệu gốc được lưu riêng, không ghi đè trong
quá trình tiền xử lý.

### 6.2. Quy trình tiền xử lý

Quy trình xử lý dữ liệu bao gồm:

1. Khảo sát cấu trúc và đặc điểm dữ liệu gốc.
2. Lọc dữ liệu theo khu vực và phạm vi đề tài.
3. Chuẩn hóa giá và diện tích.
4. Kiểm tra các giá trị không hợp lệ.
5. Phân loại dữ liệu nhà ở.
6. Rà soát các trường hợp bất thường.
7. Xử lý dữ liệu trùng lặp.
8. Xuất dữ liệu sạch và báo cáo chất lượng.

### 6.3. Kết quả tiền xử lý dữ liệu V2

| Giai đoạn | Số bản ghi |
|---|---:|
| Dữ liệu gốc | 350.075 |
| Dữ liệu ngoài phạm vi sơ bộ | 272.604 |
| Dữ liệu thuộc phạm vi sơ bộ | 77.471 |
| Dữ liệu có giá hoặc diện tích không hợp lệ | 2.146 |
| Dữ liệu sau tiền xử lý sơ bộ | 75.325 |
| Dữ liệu tách riêng ở bước rà soát | 30.180 |
| Dữ liệu sạch cuối cùng | 45.145 |

Dữ liệu sạch ban đầu gồm 45.145 bản ghi
và 11 thuộc tính.

Đường dẫn dữ liệu:

```text
data/processed/cleaned_data.csv
```

Các thao tác quản lý dữ liệu trong ứng dụng
có thể làm thay đổi số bản ghi trong SQLite,
nhưng không ghi đè lên file dữ liệu huấn luyện.

### 6.4. Các thuộc tính dữ liệu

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

### 6.5. Chất lượng dữ liệu

Một số thuộc tính có tỷ lệ thiếu tương đối cao,
đặc biệt là số tầng, mặt tiền và số phòng.

Các giá trị thiếu của thuộc tính không bắt buộc
được giữ lại và xử lý phù hợp trong pipeline
Machine Learning.

Các bản ghi có cùng giá trị thuộc tính không
nhất thiết đại diện cho cùng một bất động sản.

Báo cáo chi tiết:

- [Báo cáo chất lượng dữ liệu](reports/data_quality_report.md)
- [Từ điển dữ liệu](reports/data_dictionary.csv)
- [Thống kê tiền xử lý](reports/preprocessing_stats.json)

## 7. Kiến trúc hệ thống

```mermaid
flowchart TD
    A[Dữ liệu Parquet gốc] --> B[Tiền xử lý dữ liệu]
    B --> C[Dữ liệu sạch V2]

    C --> D[Pipeline Machine Learning]
    D --> E[Huấn luyện và đánh giá]
    E --> F[Saved Model]

    C --> G[SQLite Database]

    G --> H[Quản lý dữ liệu]
    G --> I[Phân tích dữ liệu]
    G --> J[Tổng quan]

    F --> K[Dự đoán giá nhà]
    C --> K

    K --> L[Lưu lịch sử dự đoán]
    L --> G

    H --> M[Streamlit UI]
    I --> M
    J --> M
    K --> M
    G --> N[Tra cứu lịch sử]
    N --> M

    M --> O[Người dùng]
```

Hệ thống được tổ chức thành bốn thành phần chính:

| Thành phần | Chức năng |
|---|---|
| Data Processing | Khảo sát, làm sạch và chuẩn hóa dữ liệu |
| Machine Learning | Huấn luyện, đánh giá và dự đoán |
| Database | Lưu trữ dữ liệu và lịch sử |
| UI & Integration | Giao diện và tích hợp chức năng |

Dữ liệu quản lý và phân tích được đọc trực tiếp
từ SQLite để đảm bảo tính đồng nhất.

File CSV sạch được sử dụng để huấn luyện mô hình,
khởi tạo cơ sở dữ liệu và cung cấp danh sách
khu vực tham khảo cho form dự đoán.

## 8. Mô hình Machine Learning

### 8.1. Các thuật toán thử nghiệm

Nhóm thực hiện thử nghiệm ba thuật toán hồi quy:

- Linear Regression.
- Decision Tree Regressor.
- Random Forest Regressor.

### 8.2. Đặc trưng đầu vào

Mô hình sử dụng 9 đặc trưng:

| Đặc trưng | Ý nghĩa |
|---|---|
| area | Diện tích |
| bedrooms | Số phòng ngủ |
| bathrooms | Số phòng vệ sinh |
| floors | Số tầng |
| frontage_width | Chiều rộng mặt tiền |
| tong_so_phong | Tổng số phòng ngủ và phòng vệ sinh |
| dien_tich_san | Diện tích sàn ước tính |
| district | Quận/huyện |
| ward | Phường/xã |

Hai đặc trưng `tong_so_phong` và `dien_tich_san`
được tạo từ các thuộc tính đầu vào tương ứng.

Giá nhà không được sử dụng làm đặc trưng đầu vào
để dự đoán chính giá nhà.

### 8.3. Pipeline huấn luyện

Quy trình huấn luyện bao gồm:

- Chuẩn hóa dữ liệu đầu vào.
- Tạo các đặc trưng bổ sung.
- Xử lý giá trị thiếu.
- Mã hóa các thuộc tính phân loại.
- Áp dụng biến đổi log1p cho biến mục tiêu.
- Huấn luyện và đánh giá mô hình bằng pipeline.
- Chuyển kết quả dự đoán về đơn vị VND.

Quy trình chuẩn bị đặc trưng được sử dụng thống nhất
giữa huấn luyện và dự đoán.

### 8.4. Phương pháp đánh giá

Để giảm nguy cơ rò rỉ dữ liệu giữa tập huấn luyện
và tập kiểm thử, nhóm sử dụng GroupShuffleSplit.

Các bản ghi có cùng bộ 9 đặc trưng đầu vào
được đưa vào cùng một nhóm.

| Nội dung | Giá trị |
|---|---:|
| Tổng số bản ghi | 45.145 |
| Tập huấn luyện | 36.152 |
| Tập kiểm thử | 8.993 |
| Random state | 42 |
| Số nhóm trùng giữa Train và Test | 0 |
| Cross-validation | GroupKFold |
| Số fold | 5 |

Mô hình được lựa chọn dựa trên RMSE trung bình
của cross-validation trên tập huấn luyện.

Tập kiểm thử chỉ được sử dụng để đánh giá
mô hình đã được lựa chọn.

### 8.5. Kết quả lựa chọn mô hình

| Mô hình | CV RMSE (tỷ VND) |
|---|---:|
| Linear Regression | 72,370 |
| Decision Tree Regressor | 16,511 |
| **Random Forest Regressor** | **15,170** |

Random Forest Regressor được lựa chọn vì có
CV RMSE thấp nhất trong ba thuật toán thử nghiệm.

### 8.6. Kết quả đánh giá trên tập Test

| Chỉ số | Kết quả |
|---|---:|
| Mô hình | Random Forest Regressor |
| MAE | 4,822 tỷ VND |
| RMSE | 14,302 tỷ VND |
| R² | 0,7524 |

Kết quả được ghi nhận trong lần huấn luyện
và đánh giá ngày 12/12/2026.

MAE thể hiện sai số tuyệt đối trung bình.

RMSE nhấn mạnh các trường hợp có sai số lớn.

R² phản ánh mức độ mô hình giải thích
sự biến thiên của biến mục tiêu trên tập kiểm thử.
R² không phải tỷ lệ dự đoán chính xác.

Mặc dù Random Forest đạt kết quả tốt nhất trong
lần thử nghiệm này, sai số tuyệt đối vẫn còn lớn.
Kết quả chỉ phù hợp với mục đích tham khảo.

Phương pháp chia nhóm giúp hạn chế sự trùng lặp
của bộ đặc trưng giữa Train và Test,
nhưng không đảm bảo loại bỏ toàn bộ các tin đăng
khác nhau của cùng một bất động sản.

### 8.7. Mô hình đã lưu

```text
machine_learning/saved_model.joblib
```

File mô hình chứa pipeline đã huấn luyện,
tên mô hình và thông tin đặc trưng đầu vào.

Báo cáo đánh giá:

- [Model Evaluation CSV](reports/model_evaluation.csv)
- [Model Evaluation Report](reports/model_evaluation.md)

## 9. Cơ sở dữ liệu

Ứng dụng sử dụng SQLite để lưu trữ dữ liệu
nhà ở và lịch sử dự đoán.

### 9.1. Các bảng dữ liệu

| Bảng | Chức năng |
|---|---|
| houses | Lưu thông tin bất động sản |
| prediction_history | Lưu kết quả và thông tin đầu vào dự đoán |
| app_metadata | Lưu thông tin trạng thái khởi tạo dữ liệu |

### 9.2. Quan hệ dữ liệu

```mermaid
erDiagram
    HOUSES o|--o{ PREDICTION_HISTORY : references

    HOUSES {
        integer id PK
        real area
        text province
        text district
        text ward
        text street
        text house_type
        integer bedrooms
        integer bathrooms
        integer floors
        real frontage_width
        real price
        text created_at
    }

    PREDICTION_HISTORY {
        integer id PK
        integer house_id FK
        real area
        text province
        text district
        text ward
        text street
        text house_type
        integer bedrooms
        integer bathrooms
        integer floors
        real frontage_width
        real predicted_price
        text model_name
        text created_at
    }

    APP_METADATA {
        text key PK
        text value
    }
```

Một kết quả dự đoán có thể không liên kết
với bản ghi nhà ở có sẵn.

### 9.3. Chức năng cơ sở dữ liệu

- Khởi tạo bảng dữ liệu tự động.
- Nhập dữ liệu sạch từ CSV.
- Kiểm soát việc nhập dữ liệu lặp lại.
- Thêm, đọc, cập nhật và xóa bản ghi.
- Tìm kiếm và lọc dữ liệu.
- Kiểm tra tính hợp lệ của dữ liệu đầu vào.
- Lưu trữ và truy xuất lịch sử dự đoán.
- Sử dụng khóa ngoại và chỉ mục.
- Hỗ trợ cập nhật cấu trúc cơ sở dữ liệu cũ.

File SQLite được tạo trong quá trình chạy:

```text
database/price_prediction.db
```

File này chứa dữ liệu sử dụng cục bộ
và không cần đưa vào các commit mới.

## 10. Chức năng ứng dụng

Ứng dụng gồm 5 trang chức năng.

### 10.1. Tổng quan

- Hiển thị tổng số bản ghi.
- Hiển thị giá rao bán trung bình.
- Hiển thị giá rao bán trung vị.
- Hiển thị diện tích trung bình.
- Biểu đồ phân bố giá rao bán.
- Biểu đồ giá trung bình theo khu vực.
- Điều hướng nhanh đến trang dự đoán.

### 10.2. Quản lý dữ liệu

- Tra cứu danh sách bất động sản.
- Lọc theo quận/huyện và loại nhà.
- Tìm kiếm theo tên đường hoặc ID.
- Lọc theo khoảng giá và diện tích.
- Phân trang dữ liệu.
- Thêm, sửa và xóa dữ liệu.
- Xác nhận trước khi xóa.
- Xuất kết quả lọc sang CSV.
- Thống kê giá trị thiếu và dòng trùng thuộc tính.

### 10.3. Phân tích dữ liệu

- Thống kê giá và diện tích.
- Lọc dữ liệu theo khu vực và loại nhà.
- Biểu đồ phân bố giá.
- Biểu đồ mối quan hệ diện tích và giá.
- So sánh giá trung bình theo khu vực.
- Thống kê số lượng bản ghi theo khu vực.
- So sánh giá theo loại nhà.
- Bảng thống kê chi tiết.

### 10.4. Dự đoán giá nhà

- Nhập thông tin bất động sản.
- Lựa chọn khu vực và phường/xã.
- Kiểm tra các giá trị đầu vào.
- Dự đoán giá bằng mô hình Machine Learning.
- Hiển thị kết quả theo VND và tỷ VND.
- Hiển thị thông tin bất động sản đã dự đoán.
- Lưu lịch sử vào SQLite.
- Điều hướng đến trang lịch sử dự đoán.

### 10.5. Lịch sử dự đoán

- Hiển thị danh sách kết quả đã lưu.
- Thống kê lịch sử dự đoán.
- Tìm kiếm theo địa chỉ.
- Lọc theo mô hình.
- Phân trang kết quả.
- Hiển thị thời gian theo giờ Việt Nam.
- Xuất lịch sử sang CSV.

### 10.6. Thiết kế giao diện

Giao diện sử dụng Streamlit kết hợp HTML/CSS,
với bảng màu xanh ngọc và trắng.

Theme dùng chung được quản lý tại:

```text
.streamlit/config.toml
views/ui_theme.py
```

Các trang được tích hợp thông qua thanh điều hướng
bên trái của ứng dụng.

## 11. Cấu trúc thư mục

```text
HousePricePredict/
├── .streamlit/
│   └── config.toml
│
├── data/
│   ├── raw/
│   │   └── house_raw.parquet
│   └── processed/
│       └── cleaned_data.csv
│
├── preprocessing/
│   ├── preprocessing.py
│   ├── classify_data.py
│   ├── classify_data_v4.py
│   ├── review_and_clean.py
│   ├── finalize_member1.py
│   ├── inspect_data.py
│   ├── inspect_anomalies.py
│   ├── test_member1.py
│   ├── download_data.py
│   └── legacy_decisions.json
│
├── machine_learning/
│   ├── __init__.py
│   ├── train_model.py
│   ├── predict.py
│   ├── evaluate_model.py
│   ├── pipeline_components.py
│   └── saved_model.joblib
│
├── database/
│   ├── database.py
│   ├── schema.sql
│   └── price_prediction.db
│
├── views/
│   ├── data_management.py
│   ├── data_analysis.py
│   ├── price_prediction.py
│   ├── prediction_history.py
│   └── ui_theme.py
│
├── test/
│   ├── test_database.py
│   ├── test_prediction.py
│   └── test_ml_training.py
│
├── reports/
│   ├── data_dictionary.csv
│   ├── data_inspection.txt
│   ├── data_quality_report.md
│   ├── model_contract.json
│   ├── preprocessing_stats.json
│   ├── model_evaluation.csv
│   └── model_evaluation.md
│
├── app.py
├── requirements.txt
├── README_MEMBER1.md
├── README.md
└── .gitignore
```

Cấu trúc trên mô tả các thành phần chính khi
chạy dự án cục bộ.

File dữ liệu gốc, các dữ liệu trung gian,
môi trường ảo và cơ sở dữ liệu phát sinh khi chạy
có thể không được lưu trong kho mã nguồn.

## 12. Hướng dẫn cài đặt

### 12.1. Yêu cầu môi trường

- Python 3.12.
- Git.
- Visual Studio Code hoặc IDE tương đương.
- Trình duyệt web.

Khuyến nghị sử dụng cùng phiên bản Scikit-learn
với môi trường đã huấn luyện mô hình.

### 12.2. Tải mã nguồn

```powershell
git clone https://github.com/Phan-le-my-huyen/HousePricePredict.git
cd HousePricePredict
```

### 12.3. Tạo môi trường ảo

```powershell
py -3.12 -m venv .venv
```

Kích hoạt môi trường ảo trên Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu PowerShell chặn việc kích hoạt:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 12.4. Cài đặt thư viện

```powershell
python -m pip install -r requirements.txt
```

Kiểm tra thư viện:

```powershell
python -m pip check
```

### 12.5. Chuẩn bị dữ liệu và mô hình

Đảm bảo có hai file:

```text
data/processed/cleaned_data.csv
machine_learning/saved_model.joblib
```

Nếu file dữ liệu sạch không có trong kho mã nguồn,
cần nhận file từ nhóm theo phương thức chia sẻ
được phép hoặc tái tạo theo hướng dẫn thành viên 1.

Nếu chưa có file mô hình, thực hiện huấn luyện
theo hướng dẫn tại mục 14.

### 12.6. Chạy ứng dụng

```powershell
python -m streamlit run app.py
```

Địa chỉ mặc định:

```text
http://localhost:8501
```

Nếu cổng mặc định đang được sử dụng,
Streamlit có thể chọn một cổng khác.

Trong lần khởi động đầu tiên, ứng dụng sẽ
khởi tạo SQLite và nhập dữ liệu sạch.

## 13. Kiểm thử hệ thống

### 13.1. Kiểm thử tiền xử lý

```powershell
python preprocessing/test_member1.py
```

### 13.2. Kiểm thử Machine Learning

```powershell
python test/test_ml_training.py
python test/test_prediction.py
```

### 13.3. Kiểm thử cơ sở dữ liệu

```powershell
python test/test_database.py
```

### 13.4. Chạy bộ kiểm thử

```powershell
python -m unittest discover -s test -p "test_*.py" -v
```

### 13.5. Kết quả kiểm thử đã ghi nhận

| Nhóm kiểm thử | Số bài kiểm thử thành công |
|---|---:|
| Tiền xử lý dữ liệu | 6/6 |
| Huấn luyện Machine Learning | 6/6 |
| Chức năng dự đoán | 11/11 |
| Cơ sở dữ liệu | 23/23 |
| Tổng cộng | 46/46 |

Đây là kết quả kiểm thử mô-đun đã ghi nhận
trong quá trình phát triển.

Cần chạy lại các bài kiểm thử sau khi thay đổi
mã nguồn hoặc môi trường thực thi.

### 13.6. Kiểm thử tích hợp

Các chức năng cần kiểm tra trước khi bàn giao:

- Khởi động ứng dụng.
- Điều hướng giữa 5 trang.
- Đọc và hiển thị dữ liệu SQLite.
- Tìm kiếm và lọc dữ liệu.
- Thêm, sửa và xóa bản ghi kiểm thử.
- Xuất dữ liệu CSV.
- Dự đoán giá nhà.
- Kiểm tra dữ liệu đầu vào không hợp lệ.
- Lưu và truy xuất lịch sử dự đoán.
- Kiểm tra dữ liệu sau khi khởi động lại.

## 14. Tái tạo dữ liệu và mô hình

### 14.1. Tái tạo dữ liệu sạch

Chỉ thực hiện khi cần thiết.

**Bước 1: Tải dữ liệu gốc.**

Script tải shard đầu tiên (`shard_0000.parquet`,
khoảng 170 MB, 350.075 bản ghi) từ Hugging Face:

```powershell
python preprocessing/download_data.py
```

Kết quả:

```text
data/raw/house_raw.parquet
```

Thư mục `data/raw/` không được đưa lên kho mã nguồn
do dung lượng lớn và ràng buộc giấy phép CC BY-NC 4.0.

**Bước 2: Chạy quy trình tiền xử lý.**

Cần sao lưu các dữ liệu và báo cáo
trước khi chạy lại quy trình tiền xử lý.

```powershell
python preprocessing/finalize_member1.py
```

Kết quả đã ghi nhận:

```text
Preprocessed: 75325; final: 45145; held: 30180
```

Dữ liệu sạch `data/processed/cleaned_data.csv` sau khi
chạy lại từ dữ liệu tải mới trùng khớp với bản đã lưu
trong kho mã nguồn.

Báo cáo chất lượng dữ liệu tự sinh được ghi tại
`reports/data_quality_report_auto.md`, không ghi đè
báo cáo `reports/data_quality_report.md`.

Tham khảo:

[Hướng dẫn thành viên 1](README_MEMBER1.md)

### 14.2. Huấn luyện lại mô hình

```powershell
python -m machine_learning.train_model
```

Quá trình huấn luyện tạo hoặc cập nhật:

```text
machine_learning/saved_model.joblib
reports/model_evaluation.csv
reports/model_evaluation.md
```

### 14.3. Xem kết quả đánh giá

```powershell
python -m machine_learning.evaluate_model
```

Không cần huấn luyện lại mô hình nếu chỉ sử dụng
ứng dụng và đã có file mô hình tương thích.

Việc huấn luyện lại không tự động cập nhật
các bản ghi hiện có trong SQLite.

## 15. Hạn chế và hướng phát triển

### 15.1. Hạn chế

- Dữ liệu phản ánh giá rao bán, không phải
  giá giao dịch thực tế.
- Phạm vi dữ liệu giới hạn tại Thành phố Hồ Chí Minh.
- Một số thuộc tính có tỷ lệ thiếu cao.
- Chưa phản ánh đầy đủ biến động theo thời gian
  của thị trường bất động sản.
- Các quy tắc phân loại có thể còn sai sót.
- Có thể tồn tại nhiều tin đăng về cùng một căn nhà.
- Sai số dự đoán còn lớn, đặc biệt với các
  bất động sản có đặc điểm khác biệt.
- Mô hình chưa được đánh giá trên một nguồn
  dữ liệu độc lập hoàn toàn.
- Ứng dụng chưa có hệ thống phân quyền người dùng.

### 15.2. Hướng phát triển

- Bổ sung và cập nhật nguồn dữ liệu.
- Cải thiện khả năng xử lý dữ liệu thiếu.
- Nhận diện và loại bỏ tin đăng trùng lặp.
- Bổ sung đặc trưng vị trí và tiện ích xung quanh.
- Tối ưu hóa mô hình Machine Learning.
- Nghiên cứu phương pháp định lượng độ bất định.
- Bổ sung xác thực và phân quyền người dùng.
- Nghiên cứu triển khai ứng dụng trực tuyến.
- Xây dựng kiểm thử tích hợp tự động.

## 16. Tài liệu dự án

| Tài liệu | Đường dẫn |
|---|---|
| Hướng dẫn tiền xử lý | [README_MEMBER1.md](README_MEMBER1.md) |
| Báo cáo chất lượng dữ liệu | [data_quality_report.md](reports/data_quality_report.md) |
| Từ điển dữ liệu | [data_dictionary.csv](reports/data_dictionary.csv) |
| Thống kê tiền xử lý | [preprocessing_stats.json](reports/preprocessing_stats.json) |
| Khảo sát dữ liệu | [data_inspection.txt](reports/data_inspection.txt) |
| Quy ước dữ liệu mô hình | [model_contract.json](reports/model_contract.json) |
| Báo cáo đánh giá mô hình | [model_evaluation.md](reports/model_evaluation.md) |
| Kết quả đánh giá | [model_evaluation.csv](reports/model_evaluation.csv) |

## 17. Tài liệu tham khảo

- [Vietnam Real Estates Dataset](https://huggingface.co/datasets/tinixai/vietnam-real-estates)
- [Python Documentation](https://docs.python.org/3/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Plotly Documentation](https://plotly.com/python/)
- [Git Documentation](https://git-scm.com/doc)

## 18. Điều khoản sử dụng

Dự án được thực hiện với mục đích học tập
và nghiên cứu.

Việc sử dụng và chia sẻ bộ dữ liệu phải tuân thủ
giấy phép CC BY-NC 4.0 được công bố tại nguồn dữ liệu
và các quy định liên quan đến bảo vệ thông tin cá nhân.

Giấy phép dữ liệu không mặc nhiên là giấy phép
của toàn bộ mã nguồn ứng dụng.

Kết quả dự đoán chỉ mang tính tham khảo,
không phải giá giao dịch thực tế và không thay thế
cho hoạt động thẩm định giá chuyên nghiệp.

---

<div align="center">

**HousePricePredict – Nhóm PYTHON**

Khoa Công nghệ thông tin

Trường Đại học Sư phạm Thành phố Hồ Chí Minh

</div>
