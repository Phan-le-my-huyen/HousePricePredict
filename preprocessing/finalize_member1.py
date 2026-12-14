import argparse
import json
import hashlib
import numpy as np
import pandas as pd
from pathlib import Path
from preprocessing import normalize_text, ROOT, RAW_FILE, OUT, REPORTS, load_data, inspect_data, clean_data, save_clean_data
from classify_data_v4 import classify_data
from review_and_clean import review_data, LIMITS

RENAME = {"province_name":"province", "district_name":"district", "ward_name":"ward",
          "street_name":"street", "property_type_name":"house_type",
          "bedroom_count":"bedrooms","bathroom_count":"bathrooms","floor_count":"floors"}
FEATURES = ["area","district","ward","bedrooms","bathrooms","floors","frontage_width"]
BASE_FEATURES = ["area","district"]
CONTEXT = ["province","house_type","street"]
EXPECTED_RAW_SHA256 = "e3fe7e7af9b4b4d01f6a93a3d9ba9dde49f7fc828eaa785a653d35d9d6a42e13"

def deduplicate_reposts(df):
    df = df.copy()
    selected = df.loc[df.eligible]
    # Only strong matches: same complete text, location, structured price and area.
    key = pd.DataFrame(index=selected.index)
    for c in ["name","description","district_name","ward_name","street_name"]:
        key[c] = selected[c].map(normalize_text)
    key["price"] = selected.price
    key["area"] = selected.area
    valid = key.name.ne("") & key.description.ne("") & key.district_name.ne("")
    duplicates = key.loc[valid].duplicated(keep="first")
    drop_idx = duplicates.index[duplicates]
    df.loc[drop_idx,"review_reason"] = "Repeated listing: matching text, location, price and area"
    df.loc[drop_idx,"eligible"] = False
    return df

def finalize(df):
    selected = df.loc[df.eligible].copy().rename(columns=RENAME)
    selected["province"] = "TP. Hồ Chí Minh"
    selected["house_type"] = "Nhà"
    for c in ["district","ward","street"]:
        selected[c] = selected[c].astype("string").str.normalize("NFC").str.replace(r"\s+", " ", regex=True).str.strip().replace("", pd.NA)
    selected["district"] = selected["district"].str.replace(r"^(\d{1,2})$", r"Quận \1", regex=True)
    # Preserve historical names in source; do not infer present administrative boundaries.
    for c in ["bedrooms","bathrooms","floors"]:
        n = pd.to_numeric(selected[c], errors="coerce")
        selected[c] = n.where(n.between(1, 30) & n.mod(1).eq(0)).astype("Int64")
    n = pd.to_numeric(selected["frontage_width"], errors="coerce")
    selected["frontage_width"] = n.where(n.gt(0) & n.le(100))
    # Output has no text, price derivatives, raw IDs or price suggestions.
    out = selected[["price"] + FEATURES + CONTEXT].copy()
    # Do not drop identical model features: distinct listings can share them.
    assert len(out) > 0 and out.price.gt(0).all() and out.area.gt(0).all()
    assert np.isfinite(out[["price","area"]]).all().all()
    return out

def report(final, reviewed, stats, mode, inspection, raw_hash):
    REPORTS.mkdir(exist_ok=True)
    units = {"price":"VND","area":"m²","bedrooms":"phòng","bathrooms":"phòng",
             "floors":"tầng","frontage_width":"m"}
    descriptions = {"price":"Giá rao bán, không phải giá giao dịch", "area":"Diện tích theo tin đăng",
                    "district":"Quận/huyện theo nguồn", "ward":"Phường/xã theo nguồn", "street":"Tên đường",
                    "bedrooms":"Số phòng ngủ", "bathrooms":"Số phòng vệ sinh", "floors":"Số tầng",
                    "frontage_width":"Chiều rộng mặt tiền", "province":"Tỉnh/thành theo phạm vi",
                    "house_type":"Nhóm loại nhà theo nguồn"}
    dictionary = []
    for c in final:
        nonnull = final[c].dropna()
        dictionary.append({"ten_cot":c,"mo_ta":descriptions[c],"don_vi":units.get(c,"—"),
          "kieu_du_lieu":str(final[c].dtype),"vi_du":str(nonnull.iloc[0]) if len(nonnull) else "",
          "so_gia_tri_thieu":int(final[c].isna().sum()),"ty_le_thieu_%":round(final[c].isna().mean()*100,2),
          "vai_tro":"y" if c=="price" else "X de xuat" if c in FEATURES else "Hien thi/phan tich",
          "quyet_dinh":"Giữ; không điền thiếu trước khi chia train/test"})
    pd.DataFrame(dictionary).to_csv(REPORTS/"data_dictionary.csv",index=False,encoding="utf-8-sig")
    classification = reviewed.classification.value_counts().to_dict()
    reason_counts = reviewed.loc[~reviewed.eligible,"review_reason"].str.split("; ").explode().value_counts().to_dict()
    lines = ["# Báo cáo chất lượng dữ liệu – Thành viên 1","",
       "## 1. Nguồn và phạm vi",
       "- TiniX AI, Vietnam Real Estates: https://huggingface.co/datasets/tinixai/vietnam-real-estates",
       "- Giấy phép công bố CC BY-NC 4.0; kiểm tra trang nguồn ngày 05/12/2026.",
       "- Parquet cục bộ là một phần dữ liệu; chưa xác định shard/commit tải xuống.",
       "- Giá rao bán VND, diện tích m², phạm vi TP.HCM theo nhãn nguồn, nhóm Nhà.",
       "- SHA256 Parquet tham chiếu: "+raw_hash,
       "- Chế độ chạy: "+mode,"","## 2. Thống kê trước/sau"]
    lines += [f"- {k}: {v}" for k,v in stats.items()]
    lines += [f"- Phân loại {k}: {v}" for k,v in classification.items()]
    repeated = reviewed.review_reason.str.contains("Repeated listing:", regex=False, na=False).sum()
    lines += [f"- Tin đăng lại tách ở bước cuối: {repeated}.",
              f"- Giữ cuối: {len(final)} dòng, {len(final.columns)} cột.",
              f"- Dòng trùng trên toàn bộ cột đầu ra: {final.duplicated().sum()} (không đủ căn cứ kết luận cùng căn nhà; TV2 nên chia nhóm để tránh leakage).",
              f"- Tách không dùng ở bước rà soát: {len(reviewed)-len(final)} dòng.",
              "- Lý do cảnh báo có thể trùng trên cùng một tin:"]
    lines += [f"  - {k or 'Không có cảnh báo số; loại theo phân loại'}: {v}" for k,v in reason_counts.items()]
    lines += ["","## 3. Quy tắc và giới hạn",
      "- Từ khóa bán/thuê và loại hình chỉ là heuristic; chưa có tập nhãn độc lập để đo độ chính xác.",
      "- Tin chưa chắc chắn tách riêng; không tự động sửa giá, kể cả đề xuất thủ công cũ.",
      "- Ngưỡng rà soát được chọn thận trọng, không phải quy luật thị trường: "+str(LIMITS),
      "- Phòng/tầng ngoài khoảng 1–30 hoặc không nguyên và mặt tiền ngoài (0,100] được chuyển thiếu; không điền giá trị.",
      "- Bỏ bản ghi trùng toàn bộ ở bước đầu; sau rà soát tách tin có cùng tiêu đề, mô tả, địa điểm, giá và diện tích. Không xóa chỉ vì X giống nhau.",
      "- Mô hình cơ sở đề xuất: area, district; thử thêm các đặc trưng tùy tỷ lệ thiếu, đặc biệt cân nhắc floors.",
      "- Các tín hiệu thương mại hoặc hợp đồng thuê được tách rà soát; suy luận bán từ nhà, kết cấu và giá trong văn bản chỉ là quy tắc, không phải nhãn đã xác minh.",
      "- Tập sạch có thiên lệch do chọn tin có dấu hiệu bán rõ và các ngưỡng; không đại diện toàn thị trường.",
      "- Không dùng tiêu đề, mô tả, giá/m², giá gợi ý hoặc ID làm X.",
      "- TV2 fit imputation/encoding trên train; cân nhắc nhóm tin đăng lại để giảm leakage.",
      "","## 4. Đầu ra",
      "- y: price; X đề xuất: "+", ".join(FEATURES),
      "- Cột hiển thị: "+", ".join(CONTEXT),
      "- Khoảng giá: "+str(final.price.min())+" – "+str(final.price.max())+" VND.",
      "- Khoảng diện tích: "+str(final.area.min())+" – "+str(final.area.max())+" m².",
      "- Chi tiết thiếu và ví dụ: reports/data_dictionary.csv.",
      "- Mẫu rà soát phân tầng: reports/review_sample.csv; điền nhãn thủ công và ghi chú trước khi kết luận chất lượng.",
      "- Địa danh giữ theo nguồn, không tự quy đổi địa giới hành chính mới.",
      "- Dấu chấm/phẩy trong giá tỷ được hiểu là dấu thập phân theo quy ước thử nghiệm; trường hợp mơ hồ cần xác minh.",
      "- Dữ liệu gốc không bị ghi đè; chỉ chia sẻ theo giấy phép.",
      "- Cần nhóm xác nhận phạm vi và tên cột; kiểm tra thủ công mẫu giữ/loại trước nghiệm thu."]
    if inspection:
        lines += ["","## 5. Khảo sát dữ liệu gốc","```json",json.dumps(inspection,ensure_ascii=False,indent=2),"```"]
    (REPORTS/"data_quality_report_auto.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (REPORTS/"model_contract.json").write_text(json.dumps({"target":"price","unit":"VND",
        "features":FEATURES,"baseline_features":BASE_FEATURES,"context":CONTEXT,"rows":len(final),"mode":mode},ensure_ascii=False,indent=2),encoding="utf-8")

def export_review_sample(reviewed):
    # Random within each audit stratum, for manual QA, not a representative estimate of accuracy.
    audit = reviewed.copy()
    audit["audit_group"] = np.select(
        [audit.eligible & audit.classification_reason.str.startswith("Housing and structure"),
         audit.eligible,
         audit.review_reason.str.contains("Repeated listing:", regex=False, na=False),
         audit.classification.eq("KIEM_TRA"),
         audit.classification.isin(["LOAI", "CHDV"])],
        ["kept_inferred", "kept_explicit", "repost", "uncertain_scope", "out_of_scope"],
        default="held_quality")
    parts = [g.sample(n=min(20,len(g)),random_state=42) for _,g in audit.groupby("audit_group")]
    sample = pd.concat(parts, ignore_index=True)
    sample = sample[["audit_group","row_id","name","description","price","area",
                     "classification","classification_reason","review_reason","eligible"]].copy()
    sample["manual_label"] = ""
    sample["manual_note"] = ""
    save_clean_data(sample, REPORTS/"review_sample.csv")

def run(snapshot=None, raw_path=RAW_FILE):
    if snapshot:
        df = pd.read_csv(snapshot, low_memory=False)
        inspection = None
        stats = {"preprocessed_rows":len(df),"raw_rows":"Chưa chạy lại Parquet",
                 "scope_rows":"Chưa chạy lại Parquet","invalid_price_area":"Chưa tính lại",
                 "exact_duplicates":"Chưa tính lại"}
        mode = "Kiểm thử trên CSV trung gian phục hồi; chưa xác nhận chạy từ Parquet"
        raw_hash = "Chưa kiểm tra trực tiếp; mã tham chiếu: " + EXPECTED_RAW_SHA256
    else:
        raw_hash = hashlib.file_digest(open(raw_path,"rb"),"sha256").hexdigest()
        raw = load_data(raw_path)
        inspection = inspect_data(raw)
        df, stats, rejected = clean_data(raw, return_audit=True)
        save_clean_data(rejected,OUT/"preprocessing_rejected.csv")
        mode = "Chạy từ Parquet gốc"
    save_clean_data(df,OUT/"preprocessed_data.csv")
    classified = classify_data(df)
    reviewed = deduplicate_reposts(review_data(classified))
    final = finalize(reviewed)
    # Separate classification and review; every preprocessed record is accounted for.
    save_clean_data(classified, OUT/"classified_data.csv")
    save_clean_data(reviewed, OUT/"reviewed_data.csv")
    save_clean_data(reviewed.loc[~reviewed.eligible], OUT/"tin_can_kiem_tra.csv")
    save_clean_data(reviewed.loc[reviewed.classification.isin(["LOAI","CHDV"])], OUT/"tin_ngoai_pham_vi.csv")
    save_clean_data(reviewed.loc[reviewed.classification.eq("CHDV")], OUT/"chdv.csv")
    save_clean_data(reviewed.loc[reviewed.classification.eq("NHA_O")], OUT/"nha_o.csv")
    save_clean_data(final, OUT/"cleaned_data.csv")
    save_clean_data(reviewed[["row_id","classification","classification_reason","review_reason","price_check_status","legacy_match","eligible"]], REPORTS/"review_manifest.csv")
    (REPORTS/"preprocessing_stats.json").write_text(json.dumps({"inspection":inspection, **stats}, ensure_ascii=False,indent=2),encoding="utf-8")
    export_review_sample(reviewed)
    report(final,reviewed,stats,mode,inspection,raw_hash)
    print(f"Preprocessed: {len(df)}; final: {len(final)}; held: {len(df)-len(final)}")
    return final, reviewed

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot",type=Path,help="Optional existing intermediate CSV for testing only")
    args = parser.parse_args()
    run(args.snapshot)
