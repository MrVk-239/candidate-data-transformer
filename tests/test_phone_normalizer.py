"""Tests for src.normalizers.phone.PhoneNormalizer."""

from __future__ import annotations

import pytest

from src.normalizers.phone import PhoneNormalizer


@pytest.fixture
def normalizer() -> PhoneNormalizer:
    return PhoneNormalizer()


# ---------------------------------------------------------------------------
# Valid numbers
# ---------------------------------------------------------------------------

def test_us_local_format(normalizer: PhoneNormalizer) -> None:
    """US number with parentheses and dashes → E.164."""
    assert normalizer.normalize("(415) 555-0100") == "+14155550100"


def test_us_with_country_code(normalizer: PhoneNormalizer) -> None:
    """Number with explicit +1 country code → E.164."""
    assert normalizer.normalize("+1 212-555-0199") == "+12125550199"


def test_us_digits_only(normalizer: PhoneNormalizer) -> None:
    """10 raw digits → E.164."""
    assert normalizer.normalize("2025550142") == "+12025550142"


def test_us_dashes(normalizer: PhoneNormalizer) -> None:
    """Dash-separated 10-digit number → E.164."""
    assert normalizer.normalize("800-555-0100") == "+18005550100"


# ---------------------------------------------------------------------------
# Invalid / empty inputs
# ---------------------------------------------------------------------------

def test_empty_string_returns_none(normalizer: PhoneNormalizer) -> None:
    assert normalizer.normalize("") is None


def test_whitespace_only_returns_none(normalizer: PhoneNormalizer) -> None:
    assert normalizer.normalize("   ") is None


def test_non_numeric_garbage_returns_none(normalizer: PhoneNormalizer) -> None:
    assert normalizer.normalize("not-a-phone") is None


def test_too_short_returns_none(normalizer: PhoneNormalizer) -> None:
    """A number too short to be valid → None."""
    assert normalizer.normalize("1234") is None
