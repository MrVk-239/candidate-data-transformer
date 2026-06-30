"""Tests for src.normalizers.date.DateNormalizer."""

from __future__ import annotations

import pytest

from src.normalizers.date import DateNormalizer


@pytest.fixture
def normalizer() -> DateNormalizer:
    return DateNormalizer()


# ---------------------------------------------------------------------------
# YYYY-MM (already normalized)
# ---------------------------------------------------------------------------

def test_iso_year_month_passthrough(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("2024-01") == "2024-01"


def test_iso_year_month_december(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("2023-12") == "2023-12"


# ---------------------------------------------------------------------------
# MM/YYYY
# ---------------------------------------------------------------------------

def test_mm_yyyy_slash(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("01/2024") == "2024-01"


def test_mm_yyyy_single_digit_month(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("3/2022") == "2022-03"


# ---------------------------------------------------------------------------
# Abbreviated month name
# ---------------------------------------------------------------------------

def test_abbreviated_month_name(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("Jan 2024") == "2024-01"


def test_abbreviated_month_name_december(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("Dec 2019") == "2019-12"


# ---------------------------------------------------------------------------
# Full month name
# ---------------------------------------------------------------------------

def test_full_month_name(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("January 2024") == "2024-01"


def test_full_month_name_june(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("June 2021") == "2021-06"


# ---------------------------------------------------------------------------
# Year only
# ---------------------------------------------------------------------------

def test_year_only(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("2024") == "2024"


def test_year_only_early(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("2000") == "2000"


# ---------------------------------------------------------------------------
# Invalid / empty inputs
# ---------------------------------------------------------------------------

def test_empty_string_returns_none(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("") is None


def test_whitespace_only_returns_none(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("   ") is None


def test_garbage_string_returns_none(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("not-a-date") is None


def test_partial_garbage_returns_none(normalizer: DateNormalizer) -> None:
    assert normalizer.normalize("Octember 2024") is None
