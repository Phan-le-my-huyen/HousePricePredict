from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
EVAL_CSV_PATH = BASE_DIR / "reports" / "model_evaluation.csv"


def show_evaluation_report():
    if not EVAL_CSV_PATH.exists():
        print("Chưa tìm thấy file reports/model_evaluation.csv.")
        return
    df = pd.read_csv(EVAL_CSV_PATH)
    print("=== BẢNG SO SÁNH HIỆU NĂNG MÔ HÌNH ===")
    print(df.to_string(index=False))


if __name__ == "__main__":
    show_evaluation_report()