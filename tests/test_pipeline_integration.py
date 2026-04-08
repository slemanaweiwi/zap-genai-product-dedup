import os
from pathlib import Path

import pytest

from main import run_pipeline


FIXTURE_CSV = Path(__file__).resolve().parents[1] / "data" / "input_products.csv"


def test_run_pipeline_sample_csv(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    out_csv = tmp_path / "out.csv"
    out = run_pipeline(str(FIXTURE_CSV), str(out_csv))

    assert out_csv.is_file()
    assert len(out) == 7

    by_name = out.set_index("canonical_product_name")
    assert by_name.loc["Samsung Galaxy S23", "min_price"] == 2800.0
    assert by_name.loc["Samsung Galaxy S23", "offer_count"] == 3
    assert by_name.loc["Samsung Galaxy S23 128GB", "min_price"] == 2950.0
    assert by_name.loc["Samsung Galaxy S23 256GB", "min_price"] == 3350.0
    assert by_name.loc["Samsung S23 Ultra", "min_price"] == 4200.0
    assert by_name.loc["Apple iPhone 14 128GB", "min_price"] == 3500.0
    assert by_name.loc["Apple iPhone14 256GB", "min_price"] == 3990.0
    assert by_name.loc["Xiaomi Redmi Note 13", "min_price"] == 1180.0


def test_min_price_is_minimum_of_cluster_rows(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    csv = tmp_path / "tiny.csv"
    csv.write_text(
        "id,product_name,price\n"
        "1,Samsung Galaxy S23,100\n"
        "2,Samsung S23,50\n",
        encoding="utf-8",
    )
    out = run_pipeline(str(csv), str(tmp_path / "o.csv"))
    assert len(out) == 1
    assert float(out.iloc[0]["min_price"]) == 50.0
