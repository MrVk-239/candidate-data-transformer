"""Tests for src.projection.projector.Projector."""

from __future__ import annotations

import pytest

from src.models import Candidate, Skill
from src.projection.projector import Projector


@pytest.fixture
def projector() -> Projector:
    return Projector()


def make_candidate(**kwargs) -> Candidate:
    defaults: dict = {"full_name": "Alice", "emails": ["a@a.com"], "overall_confidence": 0.75}
    defaults.update(kwargs)
    return Candidate(**defaults)


# ---------------------------------------------------------------------------
# Field selection
# ---------------------------------------------------------------------------

def test_field_selection_limits_output(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {"fields": ["full_name", "emails"]})
    assert set(result.keys()) == {"full_name", "emails"}


def test_no_config_returns_all_fields(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {})
    assert "full_name" in result
    assert "emails" in result
    assert "skills" in result
    assert "overall_confidence" in result


# ---------------------------------------------------------------------------
# Renaming
# ---------------------------------------------------------------------------

def test_field_rename(projector: Projector) -> None:
    c = make_candidate(full_name="Alice")
    result = projector.project(c, {"rename": {"full_name": "name"}})
    assert "name" in result
    assert result["name"] == "Alice"
    assert "full_name" not in result


def test_rename_multiple_fields(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {"rename": {"full_name": "name", "emails": "email_addresses"}})
    assert "name" in result
    assert "email_addresses" in result
    assert "full_name" not in result
    assert "emails" not in result


def test_rename_nonexistent_field_is_ignored(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {"rename": {"ghost_field": "new_name"}})
    assert "new_name" not in result


# ---------------------------------------------------------------------------
# Confidence
# ---------------------------------------------------------------------------

def test_exclude_confidence(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {"exclude_confidence": True})
    assert "overall_confidence" not in result


def test_include_confidence_by_default(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {})
    assert "overall_confidence" in result
    assert result["overall_confidence"] == 0.75


# ---------------------------------------------------------------------------
# Missing fields
# ---------------------------------------------------------------------------

def test_missing_field_null_by_default(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {"fields": ["full_name", "nonexistent_field"]})
    assert "nonexistent_field" in result
    assert result["nonexistent_field"] is None


def test_missing_field_explicit_null(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {
        "fields": ["full_name", "nonexistent_field"],
        "on_missing": "null",
    })
    assert result.get("nonexistent_field") is None


def test_missing_field_omitted(projector: Projector) -> None:
    c = make_candidate()
    result = projector.project(c, {
        "fields": ["full_name", "nonexistent_field"],
        "on_missing": "omit",
    })
    assert "nonexistent_field" not in result
    assert "full_name" in result


# ---------------------------------------------------------------------------
# Combined options
# ---------------------------------------------------------------------------

def test_select_rename_exclude_combined(projector: Projector) -> None:
    c = make_candidate(skills=[Skill(name="Python")])
    result = projector.project(c, {
        "fields": ["full_name", "skills", "overall_confidence"],
        "rename": {"full_name": "name"},
        "exclude_confidence": True,
    })
    assert "name" in result
    assert "full_name" not in result
    assert "skills" in result
    assert "overall_confidence" not in result
