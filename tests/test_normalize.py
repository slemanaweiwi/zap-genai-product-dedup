from normalize import extract_attrs, normalize_text


def test_normalize_hebrew_samsung_s23():
    t = normalize_text("סמסונג גלקסי S23")
    assert "samsung" in t
    assert "galaxy" in t
    assert "s23" in t or "23" in t


def test_extract_attrs_samsung_with_storage():
    n = normalize_text("Samsung Galaxy S23 128GB")
    a = extract_attrs(n)
    assert a["brand"] == "samsung"
    assert a["storage"] == "128gb"
    assert a["ultra"] == ""


def test_extract_attrs_ultra():
    n = normalize_text("Samsung S23 Ultra")
    a = extract_attrs(n)
    assert a["ultra"] == "ultra"
    assert a["variant_tier"] == "ultra"
    assert a["model_number"] == "23"


def test_normalize_iphone_hebrew_gb():
    n = normalize_text("אייפון 14 128 גיגה")
    assert "iphone" in n
    assert "128gb" in n


def test_extract_model_number_from_attached_token():
    n = normalize_text("Apple iPhone14 256GB")
    a = extract_attrs(n)
    assert a["model_number"] == "14"
