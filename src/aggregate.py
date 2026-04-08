from typing import Dict, List

import pandas as pd


def choose_canonical_name(rows: pd.DataFrame) -> str:
    # Prefer the longest non-empty name (usually most descriptive)
    names = rows["product_name"].dropna().astype(str).tolist()
    if not names:
        return "unknown product"
    return sorted(names, key=len, reverse=True)[0]


def aggregate_clusters(df: pd.DataFrame, clusters: List[List[int]]) -> pd.DataFrame:
    results: List[Dict[str, str]] = []
    for cluster_id, indices in enumerate(clusters, start=1):
        rows = df.iloc[indices]
        canonical = choose_canonical_name(rows)
        min_price = float(rows["price"].min())
        results.append(
            {
                "cluster_id": cluster_id,
                "canonical_product_name": canonical,
                "offer_count": int(len(rows)),
                "min_price": min_price,
                "source_ids": ",".join(rows["id"].astype(str).tolist()),
            }
        )
    out = pd.DataFrame(results).sort_values(by=["canonical_product_name"]).reset_index(drop=True)
    return out
