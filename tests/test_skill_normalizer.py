"""Tests for src.normalizers.skills.SkillNormalizer."""

from __future__ import annotations

import pytest

from src.normalizers.skills import SkillNormalizer


@pytest.fixture
def normalizer() -> SkillNormalizer:
    return SkillNormalizer()


# ---------------------------------------------------------------------------
# Known aliases
# ---------------------------------------------------------------------------

def test_cpp_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("cpp") == "C++"


def test_cplusplus_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("cplusplus") == "C++"


def test_py_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("py") == "Python"


def test_node_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("node") == "Node.js"


def test_js_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("js") == "JavaScript"


# ---------------------------------------------------------------------------
# Case-insensitive lookup
# ---------------------------------------------------------------------------

def test_alias_uppercase(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("CPP") == "C++"


def test_alias_mixed_case(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("Py") == "Python"


def test_alias_all_caps_js(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("JS") == "JavaScript"


# ---------------------------------------------------------------------------
# Unknown skills — returned as-is (stripped)
# ---------------------------------------------------------------------------

def test_unknown_skill_returned_unchanged(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("Docker") == "Docker"


def test_unknown_skill_whitespace_stripped(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("  Kubernetes  ") == "Kubernetes"


def test_canonical_name_unchanged(normalizer: SkillNormalizer) -> None:
    """Already-canonical names like 'Python' should pass through."""
    assert normalizer.normalize("Python") == "Python"
