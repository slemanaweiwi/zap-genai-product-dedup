import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from project-root `.env` (if present) before reading OPENAI_*.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import pandas as pd

from aggregate import aggregate_clusters
from cluster import build_clusters
from match_candidates import generate_candidate_pairs
from normalize import extract_attrs, normalize_text
from verify_pairs import llm_verify


def run_pipeline(input_csv: str, output_csv: str) -> pd.DataFrame:
    df = pd.read_csv(input_csv)
    required_cols = {"id", "product_name", "price"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    normalized_names = [normalize_text(str(x)) for x in df["product_name"]]
    attrs = [extract_attrs(x) for x in normalized_names]

    candidate_pairs = generate_candidate_pairs(attrs)
    accepted = []
    for i, j, _score in candidate_pairs:
        if llm_verify(df.iloc[i]["product_name"], df.iloc[j]["product_name"], attrs[i], attrs[j]):
            accepted.append((i, j))

    clusters = build_clusters(len(df), accepted)
    out = aggregate_clusters(df, clusters)

    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    out.to_csv(output_csv, index=False)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Product deduplication and min-price pipeline.")
    parser.add_argument("--input", default="data/input_products.csv", help="Input CSV path")
    parser.add_argument("--output", default="output/deduped_products.csv", help="Output CSV path")
    args = parser.parse_args()

    out = run_pipeline(args.input, args.output)
    print(f"Done. Wrote {len(out)} unified products to: {args.output}")
    print(out.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
