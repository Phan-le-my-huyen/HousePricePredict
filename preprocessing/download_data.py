"""Tải dữ liệu gốc Vietnam Real Estates (TiniX AI) từ Hugging Face.

Nhóm sử dụng shard đầu tiên của bộ dữ liệu (shard_0000.parquet,
350.075 bản ghi), khoảng 170 MB.

Kết quả: data/raw/house_raw.parquet
Chạy:    python preprocessing/download_data.py
"""
import os
import shutil
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]
OUT_FILE = ROOT / "data" / "raw" / "house_raw.parquet"
REPO_ID = "tinixai/vietnam-real-estates"
SHARD_PATTERN = "*shard_0000.parquet"
EXPECTED_ROWS = 350_075


def main():
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    print("Đang tải shard_0000 từ Hugging Face...")
    local_dir = snapshot_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        allow_patterns=[SHARD_PATTERN],
    )

    files = sorted(Path(local_dir).rglob("shard_0000.parquet"))
    if not files:
        raise SystemExit("Không tìm thấy shard_0000.parquet.")

    shutil.copyfile(files[0], OUT_FILE)

    import pyarrow.parquet as pq
    rows = pq.ParquetFile(OUT_FILE).metadata.num_rows
    print(f"Đã lưu {rows:,} dòng -> {OUT_FILE}")

    if rows != EXPECTED_ROWS:
        print(f"Cảnh báo: số dòng khác {EXPECTED_ROWS:,} "
              "trong báo cáo của nhóm.")


if __name__ == "__main__":
    main()