from pathlib import Path
import re
import unicodedata
import hashlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data/raw/house_raw.parquet"
OUT = ROOT / "data/processed"
REPORTS = ROOT / "reports"
INTERMEDIATE = OUT / "preprocessed_data.csv"
NUMERIC = ["price", "area", "floor_count", "frontage_width", "house_depth",
           "road_width", "bedroom_count", "bathroom_count"]

def normalize_text(value):
    if pd.isna(value):
        return ""
    text = unicodedata.normalize("NFD", str(value).casefold().replace("đ", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()

def fingerprint(row):
    # Tie legacy decisions to the actual listing, not just its row number.
    parts = [normalize_text(row.get(c)) for c in ("name", "description", "district_name")]
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()

def load_data(path=RAW_FILE):
    return pd.read_parquet(path)

def inspect_data(df):
    return {"rows": int(len(df)), "columns": int(len(df.columns)),
            "missing": df.isna().sum().astype(int).to_dict(),
            "duplicates": int(df.duplicated().sum()),
            "provinces": int(df["province_name"].nunique()),
            "price_area": {c: {"min": float(pd.to_numeric(df[c], errors="coerce").min()),
                               "max": float(pd.to_numeric(df[c], errors="coerce").max())}
                           for c in ["price", "area"]}}

def clean_data(df, return_audit=False):
    df = df.copy()
    df.columns = df.columns.str.strip()
    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names")
    required = {"name", "description", "province_name", "property_type_name",
                "district_name", "price", "area"}
    if not required.issubset(df):
        raise ValueError(f"Missing columns: {required - set(df.columns)}")
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].map(lambda x: x.strip() if isinstance(x, str) else x)
    scoped = df["province_name"].map(normalize_text).isin(
        ["ho chi minh", "tp ho chi minh", "thanh pho ho chi minh"]) & (
        df["property_type_name"].map(normalize_text) == "nha")
    n_raw = len(df)
    df = df.loc[scoped].copy()
    df.insert(0, "row_id", range(1, len(df) + 1))
    n_scope = len(df)
    df.replace(r"^\s*$", np.nan, regex=True, inplace=True)
    for c in NUMERIC:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").replace([np.inf, -np.inf], np.nan)
    invalid = df["price"].isna() | df["price"].le(0) | df["area"].isna() | df["area"].le(0)
    rejects = df.loc[invalid].copy()
    rejects["review_reason"] = "Missing/nonpositive/nonfinite price or area"
    df = df.loc[~invalid].copy()
    if "published_at" in df:
        df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce", format="mixed")
    duplicate = df.duplicated(subset=[c for c in df if c != "row_id"])
    dup = df.loc[duplicate].copy()
    dup["review_reason"] = "Duplicate normalized record"
    df = df.loc[~duplicate].copy()
    df["price_per_m2"] = df["price"] / df["area"]
    audit = {"raw_rows": n_raw, "scope_rows": n_scope, "out_of_scope_raw": n_raw-n_scope,
             "invalid_price_area": int(invalid.sum()), "exact_duplicates": int(duplicate.sum()),
             "preprocessed_rows": len(df)}
    if return_audit:
        return df, audit, pd.concat([rejects, dup], ignore_index=True)
    return df

def save_clean_data(df, path=INTERMEDIATE):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")

def main():
    import json
    raw = load_data()
    df, audit, rejects = clean_data(raw, return_audit=True)
    save_clean_data(df)
    save_clean_data(rejects, OUT / "preprocessing_rejected.csv")
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "preprocessing_stats.json").write_text(
        json.dumps({"inspection": inspect_data(raw), **audit}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(audit)

if __name__ == "__main__":
    main()
