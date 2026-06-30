"""Tests for src.normalizers.email.EmailNormalizer."""

from __future__ import annotations

import pytest

from src.normalizers.email import EmailNormalizer


@pytest.fixture
def normalizer() -> EmailNormalizer:
    return EmailNormalizer()


# ---------------------------------------------------------------------------
# Valid emails
# ---------------------------------------------------------------------------

def test_already_valid_lowercase(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("jane@example.com") == "jane@example.com"


def test_uppercase_is_lowercased(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("Jane@Example.COM") == "jane@example.com"


def test_leading_trailing_whitespace_stripped(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("  user@domain.org  ") == "user@domain.org"


def test_subdomain_address(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("user@mail.example.co.uk") == "user@mail.example.co.uk"


def test_plus_addressing(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("user+tag@example.com") == "user+tag@example.com"


# ---------------------------------------------------------------------------
# Invalid / empty inputs
# ---------------------------------------------------------------------------

def test_empty_string_returns_none(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("") is None


def test_whitespace_only_returns_none(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("   ") is None


def test_missing_at_sign_returns_none(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("notanemail.com") is None


def test_missing_tld_returns_none(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("user@domain") is None


def test_missing_domain_returns_none(normalizer: EmailNormalizer) -> None:
    assert normalizer.normalize("user@.com") is None
