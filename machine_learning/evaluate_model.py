
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
EVAL_CSV_PATH = BASE_DIR / "reports" / "model_evaluation.csv"
EVAL_MD_PATH = BASE_DIR / "reports" / "model_evaluation.md"


def show_evaluation_report():
    if not EVAL_CSV_PATH.exists():
        print("Chưa tìm thấy file reports/model_evaluation.csv.")
        return

    df = pd.read_csv(EVAL_CSV_PATH)

    if df.empty:
        print("Báo cáo đánh giá chưa có dữ liệu.")
        return

    print("=== BẢNG SO SÁNH HIỆU NĂNG MÔ HÌNH ===")

    print(df.to_string(
        index=False,
        na_rep="N/A"
    ))

    print("\nGhi chú:")
    print("- CV RMSE được sử dụng để lựa chọn mô hình.")
    print("- Tập Test chỉ đánh giá mô hình được chọn.")
    print("- N/A: Không thực hiện đánh giá trên tập Test.")

    if EVAL_MD_PATH.exists():
        print(f"\nBáo cáo chi tiết: {EVAL_MD_PATH}")


if __name__ == "__main__":
    show_evaluation_report()
