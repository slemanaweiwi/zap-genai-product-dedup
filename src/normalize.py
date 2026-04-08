import re
from typing import Dict, Set


HE_TO_EN = {
    "סמסונג": "samsung",
    "גלקסי": "galaxy",
    "אייפון": "iphone",
    "שיאומי": "xiaomi",
    "רדמי": "redmi",
    "נוט": "note",
    "גיגה": "gb",
}

STOPWORDS = {"the", "new", "phone", "smartphone"}
VARIANT_TOKENS = ("ultra", "pro", "plus", "max", "fe")


def normalize_text(text: str) -> str:
    t = text.lower().strip()
    for he, en in HE_TO_EN.items():
        t = t.replace(he, en)
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    # normalize separated number + gb (e.g. 128 gb -> 128gb)
    t = re.sub(r"\b(\d+)\s+gb\b", r"\1gb", t)
    return t


def extract_attrs(normalized_name: str) -> Dict[str, str]:
    tokens = normalized_name.split()
    token_set: Set[str] = set(tokens)
    brand = ""
    for b in ("samsung", "apple", "xiaomi"):
        if b in token_set:
            brand = b
            break

    model_number = ""
    # First try standalone numbers, then fallback to attached patterns (s23, iphone14, note13).
    m = re.search(r"\b(\d{1,3})\b", normalized_name)
    if not m:
        m = re.search(r"[a-z]+(\d{1,3})\b", normalized_name)
    if m:
        model_number = m.group(1)

    storage = ""
    m = re.search(r"\b(\d{2,4}gb)\b", normalized_name)
    if m:
        storage = m.group(1)

    ultra = "ultra" if "ultra" in token_set else ""
    variant_tier = ""
    for tier in VARIANT_TOKENS:
        if tier in token_set:
            variant_tier = tier
            break
    model_family = ""
    for f in ("galaxy", "iphone", "redmi", "note"):
        if f in token_set:
            model_family = f
            break

    clean_tokens = [t for t in tokens if t not in STOPWORDS]
    return {
        "brand": brand,
        "model_family": model_family,
        "model_number": model_number,
        "storage": storage,
        "ultra": ultra,
        "variant_tier": variant_tier,
        "normalized": " ".join(clean_tokens),
    }
