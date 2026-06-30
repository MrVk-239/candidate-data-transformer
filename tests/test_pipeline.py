"""Tests for src.pipeline.CandidatePipeline."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.pipeline import CandidatePipeline

HEADERS = "name,email,phone,location,headline,skills"


def write_csv(path: Path, rows: list[str]) -> Path:
    path.write_text(HEADERS + "\n" + "\n".join(rows), encoding="utf-8")
    return path


def write_github(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Single-source runs
# ---------------------------------------------------------------------------

def test_pipeline_csv_only(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["John Doe,john@example.com,2025550100,NYC,Dev,Python"])
    result = CandidatePipeline(csv_path=csv).run()
    assert isinstance(result, dict)
    assert result["full_name"] == "John Doe"


def test_pipeline_github_only(tmp_path: Path) -> None:
    gh = write_github(tmp_path / "profile.txt", """\
Name: Sarah Chen

Headline: Engineer

Skills:
Python

GitHub:
https://github.com/sarahchen
""")
    result = CandidatePipeline(github_path=gh).run()
    assert result["full_name"] == "Sarah Chen"
    assert result["links"]["github"] == "https://github.com/sarahchen"


# ---------------------------------------------------------------------------
# Multi-source merge
# ---------------------------------------------------------------------------

def test_pipeline_csv_and_github_merged(tmp_path: Path) -> None:
    csv = write_csv(
        tmp_path / "c.csv",
        ["John Doe,john@example.com,2025550100,NYC,Dev,Python"],
    )
    gh = write_github(tmp_path / "profile.txt", """\
Name: John Doe

Headline: Backend Developer

Skills:
Python
Docker

GitHub:
https://github.com/johndoe
""")
    result = CandidatePipeline(csv_path=csv, github_path=gh).run()
    assert result["full_name"] == "John Doe"
    skill_names = [s["name"] for s in result["skills"]]
    assert "Python" in skill_names
    assert "Docker" in skill_names


def test_pipeline_skills_deduplicated(tmp_path: Path) -> None:
    """Python in both sources → appears once in merged output."""
    csv = write_csv(tmp_path / "c.csv", ["Alice,a@a.com,,,, Python"])
    gh = write_github(tmp_path / "profile.txt", """\
Name: Alice

Skills:
Python
""")
    result = CandidatePipeline(csv_path=csv, github_path=gh).run()
    python_skills = [s for s in result["skills"] if s["name"] == "Python"]
    assert len(python_skills) == 1


# ---------------------------------------------------------------------------
# Validation applied
# ---------------------------------------------------------------------------

def test_pipeline_normalizes_email(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,ALICE@EXAMPLE.COM,,,, "])
    result = CandidatePipeline(csv_path=csv).run()
    assert "alice@example.com" in result["emails"]


def test_pipeline_normalizes_phone(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,,2025550100,,, "])
    result = CandidatePipeline(csv_path=csv).run()
    assert "+12025550100" in result["phones"]


def test_pipeline_removes_invalid_email(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,not-an-email,,,, "])
    result = CandidatePipeline(csv_path=csv).run()
    assert result["emails"] == []


# ---------------------------------------------------------------------------
# Projection config
# ---------------------------------------------------------------------------

def test_pipeline_field_selection(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,a@a.com,,,, "])
    config = {"fields": ["full_name", "emails"], "exclude_confidence": True}
    result = CandidatePipeline(csv_path=csv, config=config).run()
    assert set(result.keys()) == {"full_name", "emails"}


def test_pipeline_exclude_confidence(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,a@a.com,,,, "])
    result = CandidatePipeline(csv_path=csv, config={"exclude_confidence": True}).run()
    assert "overall_confidence" not in result


# ---------------------------------------------------------------------------
# candidate_id and output shape
# ---------------------------------------------------------------------------

def test_pipeline_candidate_id_generated(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,a@a.com,,,, "])
    result = CandidatePipeline(csv_path=csv).run()
    assert result.get("candidate_id") is not None


def test_pipeline_returns_dict(tmp_path: Path) -> None:
    csv = write_csv(tmp_path / "c.csv", ["Alice,a@a.com,,,, "])
    assert isinstance(CandidatePipeline(csv_path=csv).run(), dict)


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_pipeline_no_sources_returns_empty_dict() -> None:
    assert CandidatePipeline().run() == {}
