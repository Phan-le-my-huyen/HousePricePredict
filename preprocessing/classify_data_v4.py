import re
import json
import pandas as pd
from preprocessing import normalize_text, fingerprint, INTERMEDIATE, OUT, save_clean_data
from pathlib import Path

RENT_KEYWORDS = ['cho thue', 'can cho thue', 'nha cho thue', 'cho thue nha', 'cho thue nguyen can', 'cho thue mat bang', 'cho thue dai han', 'gia thue', 'cho thue phong', 'thue nha', 'cho thue can ho', 'dang cho thue']
OUT_SCOPE_KEYWORDS = ['dat nen', 'ban dat', 'quy dat', 'khach san', 'toa nha van phong', 'building van phong', 'nha xuong', 'nha kho', 'truong hoc', 'benh vien', 'can ho chung cu', 'ban can ho', 'can ho dich vu', 'mat bang kinh doanh', 'cho thue mat bang']
STRONG_SALE_KEYWORDS = ['ban nha', 'ban can nha', 'ban gap', 'can ban', 'chu can ban', 'chu nha can ban', 'chinh chu ban', 'chinh chu gui ban', 'chu gui ban', 'gui ban nha', 'ky gui ban nha', 'nha ban', 'gia ban', 'gia chao ban', 'rao ban', 'dang ban', 'nhuong lai can nha', 'nhuong lai nha', 'can nhuong lai nha', 'ban mat tien', 'ban nha pho', 'ban nha hem', 'ban nha rieng', 'ban nha nguyen can', 'ban biet thu', 'ket tien ban', 'ban nhanh', 'ban can goc', 'ban bat dong san', 'sang nhuong nha', 'ban nha dang cho thue']

def compile_terms(terms):
    return re.compile(r"\b(?:" + "|".join(re.escape(t) for t in terms) + r")\b")

SALE = compile_terms(STRONG_SALE_KEYWORDS)
RENT = compile_terms(RENT_KEYWORDS)
SCOPE = compile_terms(OUT_SCOPE_KEYWORDS)
RENT_START = re.compile(r"^(?:chinh chu |can |gap )*cho thue\b")
SCOPE_START = re.compile(r"^(?:(?:ban|can ban|chuyen nhuong|sang nhuong|cho thue) )?(?:dat|lo dat|can ho|chung cu|khach san|hotel|nha kho|nha xuong|mat bang|toa nha van phong|cao oc|van phong)\b")

# Commercial cues in the title are review signals, not automatic proof.
COMMERCIAL = compile_terms(["toa nha", "building", "cao oc", "khach san", "hotel",
    "can ho dich vu", "chdv", "van phong", "nha kho", "nha xuong", "mat bang kinh doanh",
    "nha tro", "phong tro", "hop dong thue", "hd thue", "hdt"])
OBJECT = re.compile(r"\b(?:ban|chuyen nhuong|sang nhuong)\s+(?:gap\s+)?(?:toa nha|building|cao oc|khach san|hotel|can ho dich vu|chdv|nha kho|nha xuong|nha tro|mat bang|van phong|can ho chung cu|dat nen)\b")
HOUSING = re.compile(r"\b(?:nha|biet thu|villa)\b")
STRUCTURE = re.compile(r"\b(?:\d+\s*(?:tang|lau|pn|phong ngu|wc|m2)|nha pho|nha rieng|biet thu|so hong|so do|hoan cong|vao o|ket cau|nha moi|nha dep)\b")
NEAR = re.compile(r"\b(?:gan|canh|doi dien|sat|ke ben)\s+(?:[\w]+\s+){0,2}$")

def commercial_title(t):
    return any(not NEAR.search(t[:m.start()]) for m in COMMERCIAL.finditer(t))

def classify_listing(title, description):
    from review_and_clean import extract_prices
    t, d = normalize_text(title), normalize_text(description)
    sale_t, sale_d = bool(SALE.search(t)), bool(SALE.search(d))
    if SCOPE_START.search(t) or OBJECT.search(t):
        return "LOAI", "Title explicitly offers out-of-scope property"
    if RENT_START.search(t):
        return ("KIEM_TRA", "Rental title; sale intent uncertain") if sale_t or sale_d else ("LOAI", "Rental listing")
    if commercial_title(t) or OBJECT.search(d):
        return "KIEM_TRA", "Commercial or rental-contract signal; confirm property type"
    if SCOPE.search(t):
        return "KIEM_TRA", "Title contains out-of-scope terms; context uncertain"
    if RENT.search(t) and not sale_t:
        return "KIEM_TRA", "Rental signal in title without clear sale signal"
    if sale_t or (sale_d and not RENT.search(t)):
        return "NHA_O", "Explicit sale signal and source type Nha"
    if HOUSING.search(t) and STRUCTURE.search(t+" "+d) and not RENT.search(t+" "+d):
        prices = extract_prices(title) or extract_prices(description)
        if len(prices)==1:
            return "NHA_O", "Housing and structure signals plus one text price; inferred sale"
    return "KIEM_TRA", "Insufficient sale evidence"


def classify_data(df):
    df = df.copy()
    decisions = json.loads(Path(__file__).with_name("legacy_decisions.json").read_text(encoding="utf-8"))
    lookup = {}
    for item in decisions:
        lookup.setdefault(item["row_id"], []).append(item)
    rows = []
    for row in df.to_dict("records"):
        label, reason = classify_listing(row.get("name"), row.get("description"))
        manual = []
        for item in lookup.get(row["row_id"], []):
            if fingerprint(row) == item["fingerprint"]:
                manual.append(item)
        labels = {i["decision"] for i in manual if i["decision"] != "PRICE_REVIEW"}
        if len(labels) > 1:
            label, reason = "KIEM_TRA", "Conflicting legacy review decisions"
        elif labels & {"LOAI", "CHDV", "KIEM_TRA"}:
            label, reason = next(iter(labels)), "Matched legacy manual review"
        elif "NHA_O" in labels and label != "NHA_O":
            label, reason = "KIEM_TRA", "Legacy housing label conflicts with automatic rule"
        suggested = next((i["suggested_price"] for i in manual if i["decision"] == "PRICE_REVIEW"), None)
        rows.append((label, reason, suggested, bool(manual)))
    df[["classification", "classification_reason", "legacy_price_suggestion", "legacy_match"]] = pd.DataFrame(rows, index=df.index)
    return df

def main():
    df = classify_data(pd.read_csv(INTERMEDIATE, low_memory=False))
    save_clean_data(df, OUT / "classified_data.csv")
    print(df["classification"].value_counts())

if __name__ == "__main__":
    main()
