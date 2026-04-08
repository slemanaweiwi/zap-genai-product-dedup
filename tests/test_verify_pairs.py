from types import SimpleNamespace
from unittest.mock import patch

from normalize import extract_attrs, normalize_text
from verify_pairs import llm_verify, rule_verify


def _attrs(name: str):
    return extract_attrs(normalize_text(name))


def test_rule_verify_same_product_no_storage_both():
    a = _attrs("Samsung Galaxy S23")
    b = _attrs("סמסונג גלקסי S23")
    assert rule_verify(a, b) is True


def test_rule_verify_different_storage():
    a = _attrs("Samsung Galaxy S23 128GB")
    b = _attrs("Samsung Galaxy S23 256GB")
    assert rule_verify(a, b) is False


def test_rule_verify_no_bridge_missing_vs_explicit_storage():
    a = _attrs("Samsung Galaxy S23")
    b = _attrs("Samsung Galaxy S23 128GB")
    assert rule_verify(a, b) is False


def test_rule_verify_ultra_vs_non_ultra():
    a = _attrs("Samsung S23")
    b = _attrs("Samsung S23 Ultra")
    assert rule_verify(a, b) is False


def test_rule_verify_fe_vs_base():
    a = _attrs("Samsung Galaxy S23")
    b = _attrs("Samsung Galaxy S23 FE")
    assert rule_verify(a, b) is False


def test_rule_verify_note13_vs_note13pro():
    a = _attrs("Xiaomi Redmi Note 13")
    b = _attrs("Xiaomi Redmi Note 13 Pro")
    assert rule_verify(a, b) is False


def test_llm_verify_without_api_key_uses_rules(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    a = _attrs("Samsung S23")
    b = _attrs("Samsung Galaxy S23")
    assert llm_verify("x", "y", a, b) is rule_verify(a, b)


def _fake_openai_response(same_product: bool):
    content = '{"same_product": %s, "reason": "test"}' % str(same_product).lower()
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
    )


def test_llm_verify_with_api_key_calls_openai_when_rules_pass(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    a = _attrs("Samsung S23")
    b = _attrs("Samsung Galaxy S23")
    with patch("verify_pairs.OpenAI") as mock_cls:
        mock_cls.return_value.chat.completions.create.return_value = _fake_openai_response(True)
        assert llm_verify("Samsung S23", "Samsung Galaxy S23", a, b) is True
        assert mock_cls.return_value.chat.completions.create.called


def test_llm_verify_openai_can_reject_pair(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    a = _attrs("Samsung S23")
    b = _attrs("Samsung Galaxy S23")
    with patch("verify_pairs.OpenAI") as mock_cls:
        mock_cls.return_value.chat.completions.create.return_value = _fake_openai_response(False)
        assert llm_verify("a", "b", a, b) is False


def test_llm_verify_skips_openai_when_rules_fail(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    a = _attrs("Samsung Galaxy S23 128GB")
    b = _attrs("Samsung Galaxy S23 256GB")
    with patch("verify_pairs.OpenAI") as mock_cls:
        assert llm_verify("a", "b", a, b) is False
        mock_cls.assert_not_called()
