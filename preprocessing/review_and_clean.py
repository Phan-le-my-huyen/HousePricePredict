import re
import numpy as np
import pandas as pd
from preprocessing import OUT, save_clean_data

# Conservative triage limits, not a claim about the entire market.
LIMITS = {"price_min": 100_000_000, "price_max": 1_000_000_000_000,
          "area_min": 10, "area_max": 1000, "ppm_min": 1_000_000, "ppm_max": 2_000_000_000}
# Billion expressions: decimals and common shorthand (7 ty 7, 5 ty 600).
# Do not infer ambiguous ranges, rental or per-unit prices.
PRICE = re.compile(
    r"(?<![\d.,\w])(\d{1,4}(?:[.,]\d{1,3})?)\s*(?:tỷ|tỉ|ty)"
    r"(?:\s*(\d{1,3})(?:\s*(triệu|tr)\b|(?![\w.,]))|(?![\w]))",
    re.I)
UNSAFE = re.compile(r"(?:/\s*(?:m2|m²|tháng|thang|th\b)|mỗi tháng|moi thang|trả trước|tra truoc|đặt cọc|dat coc|giá thuê|gia thue|(?:triệu|tr)\s*(?:mỗi|/)\s*th)", re.I)
RANGE = re.compile(r"\d+(?:[.,]\d+)?\s*(?:tỷ|tỉ|ty)?\s*[-–]\s*\d+(?:[.,]\d+)?\s*(?:tỷ|tỉ|ty)", re.I)

def extract_prices(text):
    if not isinstance(text, str) or UNSAFE.search(text) or RANGE.search(text):
        return []
    result = set()
    for m in PRICE.finditer(text):
        whole, tail, explicit_million = m.groups()
        # A following quantity with a unit is not a price suffix.
        if tail and not explicit_million and re.match(r"\s*(?:m[²2]?\b|tầng\b|lầu\b|phòng\b|pn\b|wc\b)", text[m.end():], re.I):
            tail = None
        if tail and ("," in whole or "." in whole):
            continue
        base = float(whole.replace(",", ".")) * 1e9
        extra = (int(tail)*1e6 if explicit_million else int(tail)*10**(9-len(tail))) if tail else 0
        result.add(round(base+extra))
    return sorted(result)

def get_matching_price(title, description):
    t, d = extract_prices(title), extract_prices(description)
    if len(t) != 1:
        return None, "Ambiguous title price" if len(t)>1 else "No clear title price"
    if not d:
        return None, "Title only; not corroborated"
    if len(d) != 1 or abs(d[0]-t[0])/max(t[0],1) > .02:
        return None, "Title and description prices conflict"
    return t[0], "Title and description agree; manual verification still required"

def review_data(df):
    df = df.copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    df["price_per_m2"] = df["price"] / df["area"]
    reasons = [[] for _ in range(len(df))]
    def flag(mask, reason):
        for i in np.flatnonzero(np.asarray(mask.fillna(True), dtype=bool)):
            reasons[i].append(reason)
    l = LIMITS
    flag(~np.isfinite(df.price) | ~df.price.between(l["price_min"],l["price_max"]), "Price outside review limits")
    flag(~np.isfinite(df.area) | ~df.area.between(l["area_min"],l["area_max"]), "Area outside review limits")
    flag(~df.price_per_m2.between(l["ppm_min"],l["ppm_max"]), "Price per m2 outside review limits")
    flag(df.legacy_price_suggestion.notna(), "Legacy price correction needs verification")
    suggestions, statuses = [], []
    for i, (title, desc, price) in enumerate(zip(df.name, df.description, df.price)):
        suggested, status = get_matching_price(title, desc)
        suggestions.append(suggested)
        statuses.append(status)
        if status in {"Ambiguous title price", "Title and description prices conflict"}:
            reasons[i].append(status)
        if suggested is not None and abs(price-suggested)/max(suggested,1) > .20:
            reasons[i].append("Structured price differs from corroborated text by >20%")
    df["text_price_suggestion"] = suggestions
    df["price_check_status"] = statuses
    df["review_reason"] = ["; ".join(x) for x in reasons]
    df["eligible"] = (df.classification == "NHA_O") & df.review_reason.eq("")
    return df

def main():
    df = review_data(pd.read_csv(OUT / "classified_data.csv", low_memory=False))
    save_clean_data(df, OUT / "reviewed_data.csv")
    print(df.eligible.value_counts())

if __name__ == "__main__":
    main()
