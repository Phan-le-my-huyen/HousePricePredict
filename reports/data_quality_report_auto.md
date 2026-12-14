# Báo cáo chất lượng dữ liệu – Thành viên 1

## 1. Nguồn và phạm vi
- TiniX AI, Vietnam Real Estates: https://huggingface.co/datasets/tinixai/vietnam-real-estates
- Giấy phép công bố CC BY-NC 4.0; kiểm tra trang nguồn ngày 05/12/2026.
- Parquet cục bộ là một phần dữ liệu; chưa xác định shard/commit tải xuống.
- Giá rao bán VND, diện tích m², phạm vi TP.HCM theo nhãn nguồn, nhóm Nhà.
- SHA256 Parquet tham chiếu: e3fe7e7af9b4b4d01f6a93a3d9ba9dde49f7fc828eaa785a653d35d9d6a42e13
- Chế độ chạy: Chạy từ Parquet gốc

## 2. Thống kê trước/sau
- raw_rows: 350075
- scope_rows: 77471
- out_of_scope_raw: 272604
- invalid_price_area: 2146
- exact_duplicates: 0
- preprocessed_rows: 75325
- Phân loại NHA_O: 51319
- Phân loại KIEM_TRA: 20360
- Phân loại LOAI: 3563
- Phân loại CHDV: 83
- Tin đăng lại tách ở bước cuối: 2139.
- Giữ cuối: 45145 dòng, 11 cột.
- Dòng trùng trên toàn bộ cột đầu ra: 1769 (không đủ căn cứ kết luận cùng căn nhà; TV2 nên chia nhóm để tránh leakage).
- Tách không dùng ở bước rà soát: 30180 dòng.
- Lý do cảnh báo có thể trùng trên cùng một tin:
  - Không có cảnh báo số; loại theo phân loại: 22514
  - Title and description prices conflict: 3770
  - Repeated listing: matching text, location, price and area: 2139
  - Ambiguous title price: 984
  - Area outside review limits: 505
  - Structured price differs from corroborated text by >20%: 210
  - Price outside review limits: 123
  - Price per m2 outside review limits: 123
  - Legacy price correction needs verification: 9

## 3. Quy tắc và giới hạn
- Từ khóa bán/thuê và loại hình chỉ là heuristic; chưa có tập nhãn độc lập để đo độ chính xác.
- Tin chưa chắc chắn tách riêng; không tự động sửa giá, kể cả đề xuất thủ công cũ.
- Ngưỡng rà soát được chọn thận trọng, không phải quy luật thị trường: {'price_min': 100000000, 'price_max': 1000000000000, 'area_min': 10, 'area_max': 1000, 'ppm_min': 1000000, 'ppm_max': 2000000000}
- Phòng/tầng ngoài khoảng 1–30 hoặc không nguyên và mặt tiền ngoài (0,100] được chuyển thiếu; không điền giá trị.
- Bỏ bản ghi trùng toàn bộ ở bước đầu; sau rà soát tách tin có cùng tiêu đề, mô tả, địa điểm, giá và diện tích. Không xóa chỉ vì X giống nhau.
- Mô hình cơ sở đề xuất: area, district; thử thêm các đặc trưng tùy tỷ lệ thiếu, đặc biệt cân nhắc floors.
- Các tín hiệu thương mại hoặc hợp đồng thuê được tách rà soát; suy luận bán từ nhà, kết cấu và giá trong văn bản chỉ là quy tắc, không phải nhãn đã xác minh.
- Tập sạch có thiên lệch do chọn tin có dấu hiệu bán rõ và các ngưỡng; không đại diện toàn thị trường.
- Không dùng tiêu đề, mô tả, giá/m², giá gợi ý hoặc ID làm X.
- TV2 fit imputation/encoding trên train; cân nhắc nhóm tin đăng lại để giảm leakage.

## 4. Đầu ra
- y: price; X đề xuất: area, district, ward, bedrooms, bathrooms, floors, frontage_width
- Cột hiển thị: province, house_type, street
- Khoảng giá: 215000000.0 – 850000000000.0 VND.
- Khoảng diện tích: 10.0 – 1000.0 m².
- Chi tiết thiếu và ví dụ: reports/data_dictionary.csv.
- Mẫu rà soát phân tầng: reports/review_sample.csv; điền nhãn thủ công và ghi chú trước khi kết luận chất lượng.
- Địa danh giữ theo nguồn, không tự quy đổi địa giới hành chính mới.
- Dấu chấm/phẩy trong giá tỷ được hiểu là dấu thập phân theo quy ước thử nghiệm; trường hợp mơ hồ cần xác minh.
- Dữ liệu gốc không bị ghi đè; chỉ chia sẻ theo giấy phép.
- Cần nhóm xác nhận phạm vi và tên cột; kiểm tra thủ công mẫu giữ/loại trước nghiệm thu.

## 5. Khảo sát dữ liệu gốc
```json
{
  "rows": 350075,
  "columns": 19,
  "missing": {
    "name": 0,
    "description": 0,
    "property_type_name": 0,
    "province_name": 0,
    "district_name": 6120,
    "ward_name": 50452,
    "street_name": 141575,
    "project_name": 260613,
    "price": 13055,
    "area": 0,
    "floor_count": 288824,
    "frontage_width": 160355,
    "house_depth": 337973,
    "road_width": 309457,
    "bedroom_count": 173143,
    "bathroom_count": 184590,
    "house_direction": 236776,
    "balcony_direction": 295071,
    "published_at": 0
  },
  "duplicates": 2,
  "provinces": 63,
  "price_area": {
    "price": {
      "min": 300000.0,
      "max": 881020000000000.0
    },
    "area": {
      "min": 1.0,
      "max": 24000000.0
    }
  }
}
```
