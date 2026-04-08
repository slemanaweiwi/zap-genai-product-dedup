import json
import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def rule_verify(a: Dict[str, str], b: Dict[str, str]) -> bool:
    # Guardrails: variant mismatch should not merge
    if a["storage"] and b["storage"] and a["storage"] != b["storage"]:
        return False
    # Precision-first: do not merge explicit-storage with missing-storage.
    # This prevents transitive bridges that can collapse 128GB and 256GB clusters.
    if bool(a["storage"]) != bool(b["storage"]):
        return False
    if a["ultra"] != b["ultra"]:
        return False
    if a.get("variant_tier", "") != b.get("variant_tier", ""):
        return False
    # Core alignment
    if a["brand"] and b["brand"] and a["brand"] != b["brand"]:
        return False
    if a["model_number"] and b["model_number"] and a["model_number"] != b["model_number"]:
        return False
    return True


def _openai_same_product(
    name_a: str,
    name_b: str,
    attrs_a: Dict[str, str],
    attrs_b: Dict[str, str],
) -> bool:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    client = OpenAI()
    system = (
        "You validate whether two product listings refer to the exact same sellable variant "
        "for an e-commerce catalog deduplication task. "
        "Respond with JSON only: {\"same_product\": boolean, \"reason\": string}. "
        "Be conservative: if unsure, set same_product to false."
    )
    user = (
        f"Listing A: {name_a!r}\n"
        f"Extracted attributes A: {attrs_a!r}\n\n"
        f"Listing B: {name_b!r}\n"
        f"Extracted attributes B: {attrs_b!r}\n\n"
        "Same product means same brand, same model line, same generation/model number, "
        "and same variant (storage tier, Ultra vs non-Ultra, etc.)."
    )
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        timeout=30.0,
    )
    raw = response.choices[0].message.content or "{}"
    data: Dict[str, Any] = json.loads(raw)
    return bool(data.get("same_product"))


def llm_verify(name_a: str, name_b: str, attrs_a: Dict[str, str], attrs_b: Dict[str, str]) -> bool:
    """
    If deterministic rules reject the pair, never merge (no LLM override).
    If rules accept and OPENAI_API_KEY is set, ask the model to confirm (reduces fuzzy false positives).
    If no key or API error, fall back to rule-only result.
    """
    if not rule_verify(attrs_a, attrs_b):
        return False
    if not os.getenv("OPENAI_API_KEY"):
        return True
    try:
        return _openai_same_product(name_a, name_b, attrs_a, attrs_b)
    except Exception:
        return True
