"""
Tests for src.parsers.github_parser.GitHubParser.

Each test writes a temporary plain-text profile file via pytest's
``tmp_path`` fixture so there are no side-effects on the real sample data.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.parsers.github_parser import GitHubParser


def write_profile(path: Path, content: str) -> Path:
    """Write a plain-text profile file and return its path."""
    path.write_text(content, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_normal_profile(tmp_path: Path) -> None:
    """A complete profile populates all expected Candidate fields."""
    profile = write_profile(
        tmp_path / "profile.txt",
        """\
Name: Sarah Chen

Headline: Full Stack Engineer

Location: Seattle, WA

Skills:
TypeScript
React
Docker

GitHub:
https://github.com/sarahchen
""",
    )

    c = GitHubParser(profile).parse()

    assert c.full_name == "Sarah Chen"
    assert c.headline == "Full Stack Engineer"
    assert c.location == "Seattle, WA"
    assert c.links.github == "https://github.com/sarahchen"
    assert [s.name for s in c.skills] == ["TypeScript", "React", "Docker"]
    assert all(p.source == "github" for p in c.provenance)


# ---------------------------------------------------------------------------
# Missing optional fields
# ---------------------------------------------------------------------------

def test_missing_location(tmp_path: Path) -> None:
    """A profile without a Location field yields ``location=None``."""
    profile = write_profile(
        tmp_path / "profile.txt",
        """\
Name: Alex Brown

Headline: Backend Engineer

Skills:
Python

GitHub:
https://github.com/alexbrown
""",
    )

    c = GitHubParser(profile).parse()

    assert c.location is None
    assert c.full_name == "Alex Brown"
    assert not any(p.field_name == "location" for p in c.provenance)


def test_missing_skills(tmp_path: Path) -> None:
    """A profile without a Skills section yields an empty skills list."""
    profile = write_profile(
        tmp_path / "profile.txt",
        """\
Name: Jordan Lee

Headline: DevOps Engineer

Location: Austin, TX

GitHub:
https://github.com/jordanlee
""",
    )

    c = GitHubParser(profile).parse()

    assert c.skills == []
    assert not any(p.field_name.startswith("skills") for p in c.provenance)


# ---------------------------------------------------------------------------
# GitHub URL
# ---------------------------------------------------------------------------

def test_github_url_parsing(tmp_path: Path) -> None:
    """The GitHub URL (which contains colons) is parsed correctly."""
    profile = write_profile(
        tmp_path / "profile.txt",
        """\
Name: Test User

GitHub:
https://github.com/testuser
""",
    )

    c = GitHubParser(profile).parse()

    assert c.links.github == "https://github.com/testuser"

    github_prov = [p for p in c.provenance if p.field_name == "links.github"]
    assert len(github_prov) == 1
    assert github_prov[0].raw_value == "https://github.com/testuser"
    assert github_prov[0].source == "github"
