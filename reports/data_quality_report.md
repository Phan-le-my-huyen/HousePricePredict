# BÁO CÁO CHẤT LƯỢNG DỮ LIỆU – Phan Lê Mỹ Huyền (TV1)

**Đề tài:** Ứng dụng dự đoán giá nhà bằng Machine Learning   
**Phiên bản xử lý:** V2
## Nhiệm vụ
Thu thập, khảo sát, chuẩn hóa, phân loại và làm sạch dữ liệu nhà ở phục vụ mô hình Machine Learning dự đoán giá nhà.


## 1. Nguồn dữ liệu và phạm vi nghiên cứu

### 1.1. Thông tin nguồn dữ liệu

- Tên bộ dữ liệu: Vietnam Real Estates.
- Đơn vị cung cấp: TiniX AI.
- Nền tảng cung cấp: Hugging Face.
- Đường dẫn: https://huggingface.co/datasets/tinixai/vietnam-real-estates
- Giấy phép được công bố: CC BY-NC 4.0.
- Ngày kiểm tra trang nguồn: 05/12/2026.
- Định dạng dữ liệu gốc: Parquet.
- File dữ liệu gốc: `data/raw/house_raw.parquet`.
- File Parquet cục bộ là một phần của bộ dữ liệu được công bố. Chưa xác định được shard hoặc commit cụ thể tại thời điểm tải xuống.

Mã SHA256 tham chiếu của file dữ liệu gốc:

`e3fe7e7af9b4b4d01f6a93a3d9ba9dde49f7fc828eaa785a653d35d9d6a42e13`

Dữ liệu gốc được lưu riêng và không bị ghi đè trong quá trình tiền xử lý.

### 1.2. Phạm vi nghiên cứu

- Khu vực nghiên cứu: Thành phố Hồ Chí Minh theo nhãn địa danh của nguồn dữ liệu.
- Đối tượng nghiên cứu: Nhà ở thuộc nhóm Nhà, ưu tiên nhà riêng và nhà phố.
- Mục tiêu: Dự đoán giá rao bán nhà dựa trên các đặc điểm của bất động sản.
- Đơn vị giá: Việt Nam đồng (VND).
- Đơn vị diện tích: Mét vuông (m²).
- Giai đoạn tin đăng ghi nhận trong dữ liệu trung gian: Từ ngày 01/06/2025 đến ngày 30/07/2025.
- Chế độ thực hiện: Chạy quy trình tiền xử lý trực tiếp từ file Parquet gốc.

Không đưa đất nền, căn hộ chung cư, căn hộ dịch vụ, nhà xưởng, mặt bằng thương mại, bất động sản thương mại chuyên dụng và các tin chỉ cho thuê vào tập dữ liệu huấn luyện chính thức.

Giá trong bộ dữ liệu là giá rao bán, không phải giá giao dịch thực tế.

## 2. Khảo sát dữ liệu gốc

### 2.1. Thống kê tổng quan

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số bản ghi | 350.075 |
| Tổng số thuộc tính | 19 |
| Số tỉnh/thành theo dữ liệu nguồn | 63 |
| Số dòng trùng hoàn toàn trong dữ liệu gốc | 2 |
| Giá nhỏ nhất | 300.000 VND |
| Giá lớn nhất | 881.020.000.000.000 VND |
| Diện tích nhỏ nhất | 1 m² |
| Diện tích lớn nhất | 24.000.000 m² |

Kết quả khảo sát cho thấy dữ liệu gốc chứa nhiều loại hình bất động sản khác nhau, có giá trị thiếu và các giá trị bất thường. Do đó, cần lọc phạm vi nghiên cứu, chuẩn hóa và làm sạch trước khi sử dụng cho Machine Learning.

### 2.2. Thống kê giá trị thiếu trong dữ liệu gốc

| Tên thuộc tính | Số giá trị thiếu |
|---|---:|
| name | 0 |
| description | 0 |
| property_type_name | 0 |
| province_name | 0 |
| district_name | 6.120 |
| ward_name | 50.452 |
| street_name | 141.575 |
| project_name | 260.613 |
| price | 13.055 |
| area | 0 |
| floor_count | 288.824 |
| frontage_width | 160.355 |
| house_depth | 337.973 |
| road_width | 309.457 |
| bedroom_count | 173.143 |
| bathroom_count | 184.590 |
| house_direction | 236.776 |
| balcony_direction | 295.071 |
| published_at | 0 |

Một số thuộc tính như số tầng, chiều sâu nhà, chiều rộng đường, hướng nhà và hướng ban công có tỷ lệ thiếu cao. Vì vậy, cần cân nhắc mức độ hữu ích của từng thuộc tính trước khi lựa chọn làm đặc trưng đầu vào cho mô hình.

## 3. Quy trình tiền xử lý dữ liệu

### 3.1. Đọc và khảo sát dữ liệu

Sử dụng Python, Pandas, NumPy và PyArrow để thực hiện:

- Đọc dữ liệu từ file Parquet.
- Kiểm tra kích thước bộ dữ liệu.
- Kiểm tra tên cột và kiểu dữ liệu.
- Thống kê giá trị thiếu.
- Phát hiện dữ liệu trùng lặp.
- Khảo sát khoảng giá và diện tích.
- Xác định phạm vi địa lý và loại hình bất động sản.

### 3.2. Lọc phạm vi nghiên cứu

Từ 350.075 tin đăng bất động sản, thực hiện lọc các bản ghi thuộc Thành phố Hồ Chí Minh và nhóm Nhà.

Kết quả:

| Nội dung | Số bản ghi |
|---|---:|
| Dữ liệu gốc | 350.075 |
| Dữ liệu thuộc phạm vi nghiên cứu sơ bộ | 77.471 |
| Dữ liệu ngoài phạm vi nghiên cứu sơ bộ | 272.604 |

Việc lọc phạm vi giúp tập trung dữ liệu vào đối tượng nghiên cứu, hạn chế ảnh hưởng của sự khác biệt giữa các thị trường bất động sản và các loại hình tài sản.

### 3.3. Chuẩn hóa dữ liệu

Các công việc chuẩn hóa bao gồm:

- Chuyển giá bán và diện tích về kiểu dữ liệu số.
- Thống nhất đơn vị giá là VND.
- Thống nhất đơn vị diện tích là m².
- Chuẩn hóa tên các cột phục vụ bàn giao.
- Xử lý khoảng trắng và định dạng văn bản.
- Kiểm tra các thuộc tính số phòng ngủ, số phòng vệ sinh, số tầng và chiều rộng mặt tiền.
- Giữ địa danh theo dữ liệu nguồn, không tự động quy đổi theo địa giới hành chính mới.

### 3.4. Xử lý dữ liệu thiếu

Đối với các thuộc tính bắt buộc:

- Không giữ bản ghi thiếu giá bán hoặc diện tích.
- Không giữ bản ghi có giá bán hoặc diện tích không hợp lệ, nhỏ hơn hoặc bằng 0.
- Không tự động điền giá trị cho biến mục tiêu `price`.

Đối với các thuộc tính bổ sung như số phòng ngủ, số phòng vệ sinh, số tầng và chiều rộng mặt tiền:

- Giữ giá trị thiếu khi chưa có đủ căn cứ để bổ sung.
- Không tự động thay thế bằng giá trị trung bình hoặc trung vị trong giai đoạn này.
- Các giá trị số phòng và số tầng không nguyên hoặc nằm ngoài khoảng từ 1 đến 30 được chuyển thành giá trị thiếu.
- Chiều rộng mặt tiền nhỏ hơn hoặc bằng 0 hoặc lớn hơn 100 m được chuyển thành giá trị thiếu.

Việc điền giá trị thiếu phục vụ huấn luyện sẽ được thực hiện trong Pipeline của thành viên 2 và chỉ được học từ tập dữ liệu train nhằm hạn chế rò rỉ dữ liệu.

### 3.5. Phân loại tin đăng

Sau khi làm sạch sơ bộ, sử dụng các quy tắc dựa trên tiêu đề, nội dung mô tả, loại hình bất động sản, giá bán, kết cấu và ngữ cảnh bán hoặc cho thuê để phân loại dữ liệu.

Các nhóm phân loại:

| Nhãn | Ý nghĩa |
|---|---|
| NHA_O | Tin có dấu hiệu phù hợp với phạm vi nhà ở rao bán |
| KIEM_TRA | Tin chưa đủ căn cứ xác định phạm vi |
| LOAI | Tin ngoài phạm vi nghiên cứu |
| CHDV | Tin căn hộ dịch vụ |

Các trường hợp có dấu hiệu khai thác thương mại, hợp đồng cho thuê, loại hình không rõ ràng hoặc thông tin mâu thuẫn được tách riêng để rà soát.

Phương pháp phân loại sử dụng quy tắc heuristic, không phải mô hình phân loại đã được đánh giá bằng bộ nhãn độc lập.

### 3.6. Kiểm tra giá bán

Tiến hành đối chiếu giá có cấu trúc với thông tin giá xuất hiện trong tiêu đề và nội dung mô tả.

Chương trình hỗ trợ một số cách viết giá phổ biến trong tin đăng bất động sản Việt Nam, ví dụ:

| Cách viết | Giá trị quy đổi |
|---|---:|
| 7 tỷ 7 | 7.700.000.000 VND |
| 5 tỷ 600 | 5.600.000.000 VND |
| 4ty4 | 4.400.000.000 VND |
| 6tỷ59 | 6.590.000.000 VND |
| 12,880 tỷ | 12.880.000.000 VND |
| 5 tỷ 600 triệu | 5.600.000.000 VND |

Dấu chấm và dấu phẩy trong cách viết giá theo tỷ được xử lý theo quy ước thử nghiệm của chương trình. Những trường hợp mơ hồ cần được xác minh thêm.

Không tự động thay đổi giá bán chỉ dựa trên một giá trị trích xuất từ văn bản hoặc các đề xuất sửa giá cũ chưa được xác minh.

### 3.7. Xử lý dữ liệu bất thường

Các ngưỡng sàng lọc được sử dụng:

| Thuộc tính | Ngưỡng nhỏ nhất | Ngưỡng lớn nhất |
|---|---:|---:|
| Giá bán | 100.000.000 VND | 1.000.000.000.000 VND |
| Diện tích | 10 m² | 1.000 m² |
| Giá trên mỗi m² | 1.000.000 VND/m² | 2.000.000.000 VND/m² |

Các bản ghi nằm ngoài khoảng trên được chuyển sang nhóm cần rà soát.

Các ngưỡng này được lựa chọn theo hướng thận trọng nhằm hạn chế ảnh hưởng của dữ liệu cực đoan trong phạm vi nghiên cứu. Đây không phải giới hạn tuyệt đối của thị trường bất động sản.

### 3.8. Xử lý dữ liệu trùng lặp

Quá trình xử lý dữ liệu trùng lặp được thực hiện tại hai giai đoạn:

**Giai đoạn 1 – Tiền xử lý sơ bộ**

- Phát hiện 2 dòng trùng hoàn toàn trong toàn bộ dữ liệu gốc.
- Không phát hiện dòng trùng hoàn toàn trong phạm vi dữ liệu được chọn tại bước tiền xử lý.

**Giai đoạn 2 – Rà soát dữ liệu**

Phát hiện tin đăng lại dựa trên sự trùng khớp của các thông tin:

- Tiêu đề.
- Nội dung mô tả.
- Địa điểm.
- Giá bán.
- Diện tích.

Kết quả phát hiện và tách 2.139 bản ghi có dấu hiệu đăng lại ở bước xử lý cuối.

Trong tập dữ liệu đầu ra vẫn còn 1.769 dòng lặp trên toàn bộ 11 thuộc tính. Tuy nhiên, chưa đủ căn cứ xác định tất cả các dòng này là cùng một căn nhà.

Không tự động xóa dữ liệu chỉ vì các đặc trưng đầu vào giống nhau. Thành viên 2 cần cân nhắc phương pháp chia nhóm các bản ghi tương tự khi chia tập train/test để giảm nguy cơ rò rỉ dữ liệu.

## 4. Kết quả tiền xử lý dữ liệu

### 4.1. Thống kê trước và sau xử lý

| Giai đoạn | Số bản ghi |
|---|---:|
| Dữ liệu gốc | 350.075 |
| Dữ liệu ngoài phạm vi sơ bộ | 272.604 |
| Dữ liệu thuộc phạm vi sơ bộ | 77.471 |
| Dữ liệu có giá hoặc diện tích không hợp lệ | 2.146 |
| Dòng trùng hoàn toàn tại bước tiền xử lý | 0 |
| Dữ liệu sau tiền xử lý sơ bộ | 75.325 |
| Dữ liệu sạch cuối cùng V2 | 45.145 |
| Dữ liệu tách riêng ở bước rà soát | 30.180 |

### 4.2. Kết quả phân loại trước rà soát chất lượng

| Nhãn phân loại | Số bản ghi |
|---|---:|
| NHA_O | 51.319 |
| KIEM_TRA | 20.360 |
| LOAI | 3.563 |
| CHDV | 83 |
| Tổng cộng | 75.325 |

### 4.3. Kết quả phân nhóm sau rà soát chất lượng

| Nhóm dữ liệu | Số bản ghi |
|---|---:|
| Đủ điều kiện giữ lại | 45.145 |
| Chưa xác định phạm vi | 20.360 |
| Nhà ở chưa đạt điều kiện rà soát | 6.174 |
| Ngoài phạm vi | 3.563 |
| Căn hộ dịch vụ | 83 |
| Tổng cộng | 75.325 |

Tổng số bản ghi được tách khỏi tập dữ liệu cuối cùng là 30.180.

Tỷ lệ giữ lại sau tiền xử lý sơ bộ là 59,93%.

Các bản ghi được tách riêng không đồng nghĩa với dữ liệu sai. Chúng có thể thuộc nhóm ngoài phạm vi nghiên cứu, tin đăng lại hoặc chưa đủ thông tin để xác định chất lượng.

### 4.4. Thống kê lý do cảnh báo

| Lý do | Số bản ghi |
|---|---:|
| Không có cảnh báo số nhưng bị tách theo phân loại | 22.514 |
| Giá trong tiêu đề và mô tả không khớp | 3.770 |
| Tin đăng lại có nội dung, địa điểm, giá và diện tích giống nhau | 2.139 |
| Giá trong tiêu đề có cách viết mơ hồ | 984 |
| Diện tích ngoài ngưỡng rà soát | 505 |
| Giá có cấu trúc chênh hơn 20% so với giá được đối chiếu từ văn bản | 210 |
| Giá bán ngoài ngưỡng rà soát | 123 |
| Giá trên mỗi m² ngoài ngưỡng rà soát | 123 |
| Đề xuất sửa giá cũ cần xác minh | 9 |

Lưu ý: Một bản ghi có thể xuất hiện nhiều lý do cảnh báo. Vì vậy, không cộng trực tiếp số lượng trong bảng để xác định tổng số bản ghi bị tách.

### 4.5. Thống kê dữ liệu sạch cuối cùng

| Chỉ tiêu | Kết quả |
|---|---:|
| Số bản ghi | 45.145 |
| Số thuộc tính | 11 |
| Giá nhỏ nhất | 215.000.000 VND |
| Giá lớn nhất | 850.000.000.000 VND |
| Diện tích nhỏ nhất | 10 m² |
| Diện tích lớn nhất | 1.000 m² |
| Số giá trị thiếu của giá bán | 0 |
| Số giá trị thiếu của diện tích | 0 |
| Số dòng lặp trên toàn bộ thuộc tính đầu ra | 1.769 |

### 4.6. Tỷ lệ thiếu trong dữ liệu sạch

| Thuộc tính | Tỷ lệ thiếu |
|---|---:|
| price | 0% |
| area | 0% |
| district | 1,01% |
| ward | 9,81% |
| street | 26,08% |
| bedrooms | 32,65% |
| bathrooms | 37,57% |
| frontage_width | 37,78% |
| floors | 73,26% |

Các thuộc tính có tỷ lệ thiếu cao cần được cân nhắc khi lựa chọn đặc trưng huấn luyện, đặc biệt là thuộc tính `floors`.

Thông tin chi tiết về kiểu dữ liệu, số giá trị thiếu, đơn vị và ví dụ được lưu tại `reports/data_dictionary.csv`.

## 5. Rà soát chất lượng dữ liệu sau tiền xử lý V2

### 5.1. Phương pháp rà soát

Thực hiện lấy mẫu phân tầng gồm 120 tin đăng, chia thành 6 nhóm, mỗi nhóm gồm 20 tin:

- Nhà ở có dấu hiệu bán rõ ràng.
- Nhà ở được suy luận từ nội dung.
- Chưa xác định phạm vi.
- Ngoài phạm vi.
- Có vấn đề về chất lượng dữ liệu.
- Tin đăng lại.

Việc rà soát nội dung được thực hiện với sự hỗ trợ của AI, dựa trên tiêu đề, nội dung mô tả, giá bán, diện tích và loại hình bất động sản.

Các nhãn đánh giá và lý do được ghi vào hai cột `manual_label` và `manual_note`.

Kết quả này là đánh giá dựa trên nội dung tin đăng, chưa phải kết quả xác minh độc lập ngoài thực tế.

### 5.2. Kết quả rà soát mẫu

| Nhãn đánh giá | Số lượng | Tỷ lệ |
|---|---:|---:|
| Nhà ở (NHA_O) | 67 | 55,83% |
| Cần xác minh (KIEM_TRA) | 31 | 25,83% |
| Ngoài phạm vi (LOAI) | 13 | 10,83% |
| Căn hộ dịch vụ (CHDV) | 9 | 7,50% |
| Tổng cộng | 120 | 100% |

Tổng tỷ lệ thành phần có thể chênh lệch 0,01 điểm phần trăm do làm tròn.

### 5.3. So sánh kết quả rà soát với quy tắc phân loại

| Nhóm dữ liệu mẫu         | NHA_O | KIEM_TRA | LOAI | CHDV |
|--------------------------|-------|----------|------|------|
| Nhà ở có dấu hiệu bán rõ | 16    | 4        | 0    | 0    |
| Nhà ở được suy luận      | 18    | 2        | 0    | 0    |
| Chưa xác định phạm vi    | 6     | 12       | 1    | 1    |
| Ngoài phạm vi            | 0     | 1        | 11   | 8    |
| Có vấn đề chất lượng     | 12    | 7        | 1    | 0    |
| Tin đăng lại             | 15    | 5        | 0    | 0    |
| Tổng cộng                | 67    | 31       | 13   | 9    |

Trong 40 tin mẫu thuộc nhóm được giữ lại:

- 34 tin có nội dung phù hợp với phạm vi nhà ở.
- 6 tin cần xác minh thêm về công năng, địa điểm hoặc thông tin liên quan.

Trong 80 tin mẫu thuộc các nhóm được tách riêng, có 33 tin mang đặc điểm nhà ở. Tuy nhiên, một số tin có vấn đề về giá, diện tích hoặc đăng lại nên chưa thể đưa trở lại tập dữ liệu sạch.

Do mẫu được lấy theo từng nhóm, kết quả rà soát không được sử dụng trực tiếp để kết luận độ chính xác của toàn bộ bộ dữ liệu.

### 5.4. Lưu trữ kết quả rà soát

- File mẫu ban đầu: `reports/review_sample.csv`.
- File kết quả rà soát có hỗ trợ AI: `reports/review_sample_da_ra_soat.csv`.
- File ghi nhận trạng thái xử lý: `reports/review_manifest.csv`.

Kết quả rà soát mẫu chưa được sử dụng để tự động thay đổi giá hoặc đưa thêm bản ghi vào dữ liệu sạch V2.

## 6. Từ điển dữ liệu và lựa chọn đặc trưng

### 6.1. Các thuộc tính đầu ra

| Tên cột       | Ý nghĩa                 | Đơn vị | Vai trò         |
|---------------|-------------------------|--------|-----------------|
| price         | Giá rao bán nhà         | VND    | Biến mục tiêu y |
| area          | Diện tích theo tin đăng | m²     | Đặc trưng X     |
| district      | Quận/huyện              | Không  | Đặc trưng X     |
| ward          | Phường/xã               | Không  | Đặc trưng X     |
| bedrooms      | Số phòng ngủ            | Phòng  | Đặc trưng X     |
| bathrooms     | Số phòng vệ sinh        | Phòng  | Đặc trưng X     |
| floors        | Số tầng                 | Tầng   | Đặc trưng thử nghiệm |
| frontage_width| Chiều rộng mặt tiền     | m      | Đặc trưng X     |
| province      | Tỉnh/thành phố          | Không  | Hiển thị        |
| house_type    | Loại nhà                | Không  | Hiển thị        |
| street        | Tên đường               | Không  | Phân tích và hiển thị|

### 6.2. Biến mục tiêu

Biến mục tiêu được sử dụng để dự đoán là:

`y = price`

Đơn vị giá dự đoán là VND.

### 6.3. Đặc trưng đầu vào đề xuất

Mô hình cơ sở có thể bắt đầu với hai đặc trưng:

- area
- district

Sau đó thử nghiệm mở rộng với các đặc trưng:

- ward
- bedrooms
- bathrooms
- frontage_width
- floors

Cần đánh giá mức độ hữu ích của từng đặc trưng dựa trên dữ liệu thực tế và kết quả huấn luyện.

Do thuộc tính `floors` có tỷ lệ thiếu 73,26%, không bắt buộc sử dụng trong mô hình ban đầu.

### 6.4. Phòng tránh rò rỉ dữ liệu

Không sử dụng các thuộc tính sau làm biến đầu vào cho mô hình cơ sở:

- Giá bán gốc hoặc các bản sao của giá bán.
- Giá trên mỗi m² được tính từ giá mục tiêu.
- Giá đề xuất hoặc giá gợi ý.
- Tiêu đề và nội dung mô tả chứa thông tin giá bán.
- Mã định danh bản ghi.

Thành viên phụ trách Machine Learning cần thực hiện điền giá trị thiếu, mã hóa dữ liệu phân loại và các bước tiền xử lý phục vụ huấn luyện trong Pipeline, chỉ fit trên tập train.

Cần lưu ý các tin đăng tương tự hoặc có khả năng đăng lại khi chia tập huấn luyện và kiểm thử.

## 7. Mã nguồn và kiểm thử chương trình

### 7.1. Các file mã nguồn chính

| File | Chức năng |
|---|---|
| preprocessing/preprocessing.py | Đọc, khảo sát, chuẩn hóa và làm sạch sơ bộ |
| preprocessing/classify_data_v4.py | Phân loại tin đăng theo phạm vi nghiên cứu |
| preprocessing/review_and_clean.py | Kiểm tra giá, diện tích và chất lượng dữ liệu |
| preprocessing/finalize_member1.py | Điều phối quy trình và tạo đầu ra cuối cùng |
| preprocessing/test_member1.py | Kiểm thử các chức năng xử lý |
| preprocessing/legacy_decisions.json | Lưu các quyết định rà soát trước đó |

Các hàm tiền xử lý chính:

- `load_data()`
- `inspect_data()`
- `clean_data()`
- `save_clean_data()`

### 7.2. Kết quả kiểm thử

Lệnh thực hiện kiểm thử:

`py preprocessing/test_member1.py`

Kết quả:

```
......
----------------------------------------------------------------------
Ran 6 tests in 0.074s

OK
```

Tổng số bài kiểm thử: 6.

Số bài kiểm thử thành công: 6.

Số bài kiểm thử thất bại: 0.

### 7.3. Kết quả chạy toàn bộ quy trình

Lệnh thực hiện:

`py preprocessing/finalize_member1.py`

Kết quả:

```
Preprocessed: 75325; final: 45145; held: 30180
```

Quy trình V2 đã được chạy thành công từ dữ liệu Parquet gốc trên máy thực hiện đồ án.

Việc vượt qua các bài kiểm thử xác nhận các trường hợp được kiểm thử hoạt động đúng theo kỳ vọng, không đồng nghĩa với việc tất cả tin đăng đều được phân loại chính xác.

## 8. Sản phẩm bàn giao

| File | Nội dung |
|---|---|
| data/raw/house_raw.parquet | Dữ liệu gốc được giữ nguyên |
| data/processed/cleaned_data.csv | Dữ liệu sạch V2 gồm 45.145 dòng và 11 cột|
| preprocessing/preprocessing.py | Mã nguồn tiền xử lý |
| preprocessing/classify_data_v4.py | Mã nguồn phân loại |
| preprocessing/review_and_clean.py | Mã nguồn rà soát chất lượng |
| preprocessing/finalize_member1.py | Quy trình tạo dữ liệu cuối cùng |
| preprocessing/test_member1.py | Mã nguồn kiểm thử |
| preprocessing/legacy_decisions.json | Các quyết định rà soát trước đó |
| reports/data_dictionary.csv | Từ điển dữ liệu |
| reports/data_quality_report.md | Báo cáo chất lượng dữ liệu |
| reports/model_contract.json | Quy ước dữ liệu phục vụ Machine Learning |
| reports/preprocessing_stats.json | Thống kê quá trình tiền xử lý |
| reports/review_manifest.csv | Kết quả xử lý từng bản ghi |
| reports/review_sample.csv | Mẫu dữ liệu phục vụ rà soát |
| reports/review_sample_da_ra_soat.csv | Kết quả rà soát 120 tin mẫu |
| README_MEMBER1.md | Hướng dẫn sử dụng và bàn giao |
| requirements_member1.txt | Danh sách thư viện cần thiết |

Các dữ liệu trung gian và báo cáo phiên bản cũ được giữ để phục vụ đối chiếu, kiểm tra và giải thích quá trình thực hiện.

Dữ liệu gốc và các file có nội dung thông tin liên hệ chỉ được chia sẻ khi phù hợp với giấy phép và quy định bảo vệ thông tin cá nhân.

## 9. Hạn chế của bộ dữ liệu

Mặc dù đã thực hiện các bước tiền xử lý, bộ dữ liệu vẫn tồn tại một số hạn chế:

- Giá nhà được thu thập từ tin đăng, không phải giá giao dịch thực tế.
- Dữ liệu chỉ tập trung vào Thành phố Hồ Chí Minh theo nhãn địa lý của nguồn.
- Các tin đăng được ghi nhận trong dữ liệu trung gian thuộc giai đoạn 01/06/2025 đến 30/07/2025, không phản ánh đầy đủ thị trường tại thời điểm hiện tại.
- Phương pháp phân loại dựa trên quy tắc và nội dung tin đăng nên vẫn có khả năng giữ nhầm hoặc loại nhầm.
- Kết quả rà soát 120 tin mẫu có sự hỗ trợ của AI, chưa được xác minh độc lập ngoài thực tế.
- Diện tích được sử dụng theo nguồn tin đăng, có thể chưa phân biệt nhất quán giữa diện tích đất và diện tích sử dụng.
- Một số thuộc tính như số tầng, số phòng ngủ, số phòng vệ sinh và chiều rộng mặt tiền có tỷ lệ thiếu cao.
- Vẫn có các bản ghi mang đặc trưng giống nhau nhưng chưa đủ căn cứ xác định cùng một căn nhà.
- Các ngưỡng kiểm tra giá và diện tích là quy tắc sàng lọc thử nghiệm, không phải giới hạn tuyệt đối của thị trường.
- Tập dữ liệu cuối cùng có thể tồn tại thiên lệch do quá trình lọc phạm vi, lựa chọn tin đăng và loại bỏ dữ liệu bất thường.
- Chưa xác định được shard hoặc commit cụ thể của bộ dữ liệu tải xuống.

Do đó, kết quả dự đoán của ứng dụng chỉ nên được sử dụng với mục đích học tập và tham khảo, không thay thế hoạt động thẩm định giá bất động sản.

## 10. Kết luận
Phan Lê Mỹ Huyền đã thực hiện các công việc chính gồm:

- Tìm kiếm và ghi nhận nguồn dữ liệu.
- Lưu trữ và bảo toàn dữ liệu gốc.
- Khảo sát cấu trúc và chất lượng dữ liệu.
- Xây dựng quy trình chuẩn hóa và làm sạch dữ liệu.
- Phân loại tin đăng theo phạm vi nghiên cứu.
- Xử lý dữ liệu thiếu, dữ liệu bất thường và tin đăng lại.
- Xây dựng từ điển dữ liệu.
- Xác định biến mục tiêu và các đặc trưng đề xuất.
- Kiểm thử mã nguồn tiền xử lý.
- Rà soát 120 tin đăng mẫu với sự hỗ trợ của AI.
- Chuẩn bị dữ liệu và tài liệu phục vụ bàn giao.

Từ 350.075 bản ghi ban đầu, quy trình lọc phạm vi và tiền xử lý tạo ra 75.325 bản ghi trung gian. Sau khi phân loại, kiểm tra chất lượng và xử lý tin đăng lại, tập dữ liệu V2 còn 45.145 bản ghi với 11 thuộc tính.

Toàn bộ 6 bài kiểm thử đã đạt yêu cầu. File `cleaned_data.csv` đã được tạo thành công từ dữ liệu Parquet gốc, có giá bán và diện tích ở dạng số, không có giá trị thiếu hoặc không dương trong hai thuộc tính này.

Bộ dữ liệu V2 đủ điều kiện về mặt kỹ thuật để thành viên 2 bắt đầu thử nghiệm các mô hình Machine Learning và thành viên 4 chuẩn bị tích hợp dữ liệu vào giao diện ứng dụng.

Trước khi nghiệm thu chính thức, nhóm cần thống nhất phạm vi dữ liệu, quy ước tên cột, danh sách đặc trưng, ngưỡng sàng lọc và chấp nhận các hạn chế được trình bày trong báo cáo.

Dữ liệu dự đoán chỉ phục vụ mục đích học tập và cung cấp mức giá tham khảo.