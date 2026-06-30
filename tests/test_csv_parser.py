"""
Tests for src.parsers.csv_parser.CSVParser.

Each test writes a temporary CSV file via pytest's ``tmp_path`` fixture
so there are no side-effects on the real sample data.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.parsers.csv_parser import CSVParser

HEADERS = ["name", "email", "phone", "location", "headline", "skills"]


def write_csv(path: Path, rows: list[dict]) -> Path:
    """Write a CSV file with HEADERS and return its path."""
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    return path


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_valid_csv_returns_candidates(tmp_path: Path) -> None:
    """A well-formed CSV row produces a matching Candidate."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [
            {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "555-1234",
                "location": "Austin TX",
                "headline": "Backend Engineer",
                "skills": "Python,Docker",
            }
        ],
    )

    candidates = CSVParser(csv_file).parse()

    assert len(candidates) == 1
    c = candidates[0]
    assert c.full_name == "John Doe"
    assert c.emails == ["john@example.com"]
    assert c.phones == ["555-1234"]
    assert c.location == "Austin TX"
    assert c.headline == "Backend Engineer"
    assert [s.name for s in c.skills] == ["Python", "Docker"]


def test_provenance_populated(tmp_path: Path) -> None:
    """Every populated field generates a Provenance record."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [
            {
                "name": "Jane Smith",
                "email": "jane@example.com",
                "phone": "555-9999",
                "location": "New York",
                "headline": "ML Engineer",
                "skills": "Python",
            }
        ],
    )

    c = CSVParser(csv_file).parse()[0]

    field_names = {p.field_name for p in c.provenance}
    assert "full_name" in field_names
    assert "emails" in field_names
    assert "phones" in field_names
    assert "location" in field_names
    assert "headline" in field_names
    assert "skills[Python]" in field_names
    assert all(p.source == "csv" for p in c.provenance)


def test_skill_provenance_uses_qualified_name(tmp_path: Path) -> None:
    """Each skill provenance entry uses the ``skills[<name>]`` format."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [{"name": "Dev", "email": "", "phone": "", "location": "", "headline": "", "skills": "Go,Rust"}],
    )

    c = CSVParser(csv_file).parse()[0]
    skill_provenance = [p.field_name for p in c.provenance if p.field_name.startswith("skills")]

    assert "skills[Go]" in skill_provenance
    assert "skills[Rust]" in skill_provenance


# ---------------------------------------------------------------------------
# Missing optional fields
# ---------------------------------------------------------------------------

def test_missing_email_produces_empty_list(tmp_path: Path) -> None:
    """A row with no email value yields ``emails == []``."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [{"name": "Alex", "email": "", "phone": "555-0000", "location": "", "headline": "", "skills": ""}],
    )

    c = CSVParser(csv_file).parse()[0]

    assert c.emails == []


def test_missing_phone_produces_empty_list(tmp_path: Path) -> None:
    """A row with no phone value yields ``phones == []``."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [{"name": "Alex", "email": "alex@example.com", "phone": "", "location": "", "headline": "", "skills": ""}],
    )

    c = CSVParser(csv_file).parse()[0]

    assert c.phones == []


# ---------------------------------------------------------------------------
# Empty rows
# ---------------------------------------------------------------------------

def test_empty_rows_are_skipped(tmp_path: Path) -> None:
    """Rows where every cell is blank are not converted to Candidates."""
    csv_file = write_csv(
        tmp_path / "candidates.csv",
        [
            {"name": "Real Person", "email": "real@example.com", "phone": "123", "location": "NYC", "headline": "Dev", "skills": "Python"},
            {"name": "", "email": "", "phone": "", "location": "", "headline": "", "skills": ""},
        ],
    )

    candidates = CSVParser(csv_file).parse()

    assert len(candidates) == 1
    assert candidates[0].full_name == "Real Person"


# ---------------------------------------------------------------------------
# Error cases
# ---------------------------------------------------------------------------

def test_missing_file_raises_file_not_found(tmp_path: Path) -> None:
    """Passing a non-existent path raises ``FileNotFoundError``."""
    with pytest.raises(FileNotFoundError, match="CSV file not found"):
        CSVParser(tmp_path / "ghost.csv").parse()


def test_missing_required_header_raises_value_error(tmp_path: Path) -> None:
    """A CSV that omits a required column raises ``ValueError``."""
    bad_csv = tmp_path / "bad.csv"
    # Write a CSV without the 'skills' column.
    with bad_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["name", "email", "phone", "location", "headline"])
        writer.writeheader()
        writer.writerow({"name": "X", "email": "x@x.com", "phone": "1", "location": "NYC", "headline": "Dev"})

    with pytest.raises(ValueError, match="missing required columns"):
        CSVParser(bad_csv).parse()
