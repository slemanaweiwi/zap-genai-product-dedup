from itertools import combinations
from typing import Dict, List, Tuple

from rapidfuzz import fuzz


def compatible_block(a: Dict[str, str], b: Dict[str, str]) -> bool:
    # Block by brand when available
    if a["brand"] and b["brand"] and a["brand"] != b["brand"]:
        return False
    # If both have model number, it must match
    if a["model_number"] and b["model_number"] and a["model_number"] != b["model_number"]:
        return False
    return True


def generate_candidate_pairs(attrs: List[Dict[str, str]], threshold: int = 74) -> List[Tuple[int, int, int]]:
    pairs: List[Tuple[int, int, int]] = []
    for i, j in combinations(range(len(attrs)), 2):
        a = attrs[i]
        b = attrs[j]
        if not compatible_block(a, b):
            continue
        score = fuzz.token_set_ratio(a["normalized"], b["normalized"])
        if score >= threshold:
            pairs.append((i, j, score))
    return pairs
