"""Tests for src.merger.merge.CandidateMerger."""

from __future__ import annotations

import uuid

import pytest

from src.merger.merge import CandidateMerger
from src.models import Candidate, ContactLinks, Education, Experience, Provenance, Skill


def make_candidate(**kwargs) -> Candidate:
    """Return a minimal Candidate with sensible defaults for testing."""
    defaults: dict = {
        "full_name": "Test User",
        "emails": [],
        "phones": [],
        "skills": [],
        "provenance": [],
    }
    defaults.update(kwargs)
    return Candidate(**defaults)


@pytest.fixture
def merger() -> CandidateMerger:
    return CandidateMerger()


# ---------------------------------------------------------------------------
# Emails
# ---------------------------------------------------------------------------

def test_duplicate_emails_removed(merger: CandidateMerger) -> None:
    """Shared email appears once; unique emails from both sources are kept."""
    a = make_candidate(emails=["shared@example.com", "only_a@example.com"])
    b = make_candidate(emails=["shared@example.com", "only_b@example.com"])

    merged = merger.merge([a, b])

    assert merged.emails.count("shared@example.com") == 1
    assert "only_a@example.com" in merged.emails
    assert "only_b@example.com" in merged.emails
    assert len(merged.emails) == 3


def test_email_order_preserved(merger: CandidateMerger) -> None:
    """First-seen order is preserved across sources."""
    a = make_candidate(emails=["first@example.com"])
    b = make_candidate(emails=["second@example.com"])

    merged = merger.merge([a, b])

    assert merged.emails == ["first@example.com", "second@example.com"]


# ---------------------------------------------------------------------------
# Phones
# ---------------------------------------------------------------------------

def test_duplicate_phones_removed(merger: CandidateMerger) -> None:
    """Shared phone number appears exactly once."""
    a = make_candidate(phones=["555-1234", "555-9999"])
    b = make_candidate(phones=["555-1234", "555-0000"])

    merged = merger.merge([a, b])

    assert merged.phones.count("555-1234") == 1
    assert len(merged.phones) == 3


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_duplicate_skill_deduplicated(merger: CandidateMerger) -> None:
    """A skill present in both sources appears once in the merged result."""
    a = make_candidate(skills=[Skill(name="Python", confidence=0.5, sources=["csv"])])
    b = make_candidate(skills=[Skill(name="Python", confidence=0.5, sources=["github"])])

    merged = merger.merge([a, b])

    python_skills = [s for s in merged.skills if s.name == "Python"]
    assert len(python_skills) == 1


def test_duplicate_skill_confidence_increases(merger: CandidateMerger) -> None:
    """Confidence is boosted when the same skill appears in multiple sources."""
    a = make_candidate(skills=[Skill(name="Python", confidence=0.5, sources=["csv"])])
    b = make_candidate(skills=[Skill(name="Python", confidence=0.5, sources=["github"])])

    merged = merger.merge([a, b])

    python = next(s for s in merged.skills if s.name == "Python")
    assert python.confidence > 0.5


def test_duplicate_skill_sources_combined(merger: CandidateMerger) -> None:
    """Sources from both occurrences of the skill are merged."""
    a = make_candidate(skills=[Skill(name="Docker", confidence=0.6, sources=["csv"])])
    b = make_candidate(skills=[Skill(name="Docker", confidence=0.4, sources=["github"])])

    merged = merger.merge([a, b])

    docker = next(s for s in merged.skills if s.name == "Docker")
    assert "csv" in docker.sources
    assert "github" in docker.sources


def test_unique_skills_from_each_source_kept(merger: CandidateMerger) -> None:
    """Skills unique to each source are all present in the merged result."""
    a = make_candidate(skills=[Skill(name="Python")])
    b = make_candidate(skills=[Skill(name="Go")])

    merged = merger.merge([a, b])

    names = {s.name for s in merged.skills}
    assert names == {"Python", "Go"}


# ---------------------------------------------------------------------------
# Confidence
# ---------------------------------------------------------------------------

def test_confidence_increases_with_more_sources(merger: CandidateMerger) -> None:
    """Merging two sources yields higher confidence than a single source."""
    a = make_candidate()

    single = merger.merge([a])
    double = merger.merge([a, a])

    assert double.overall_confidence > single.overall_confidence


def test_confidence_clamped_to_one(merger: CandidateMerger) -> None:
    """Confidence never exceeds 1.0 regardless of how many sources are merged."""
    candidates = [
        make_candidate(
            emails=["x@x.com"],
            phones=["555-0000"],
            location="NYC",
            headline="Engineer",
            links=ContactLinks(github="https://github.com/x"),
            skills=[Skill(name="Python")],
        )
        for _ in range(10)
    ]

    merged = merger.merge(candidates)

    assert merged.overall_confidence <= 1.0


def test_more_populated_fields_raise_confidence(merger: CandidateMerger) -> None:
    """A candidate with more populated fields has higher confidence."""
    sparse = make_candidate()
    rich = make_candidate(
        emails=["r@r.com"],
        phones=["555-1111"],
        location="Austin",
        headline="Dev",
        skills=[Skill(name="Python")],
    )

    assert merger.merge([rich]).overall_confidence > merger.merge([sparse]).overall_confidence


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------

def test_provenance_merged_from_all_sources(merger: CandidateMerger) -> None:
    """Provenance records from every source are present in the merged result."""
    p1 = Provenance(field_name="full_name", source="csv",    raw_value="John")
    p2 = Provenance(field_name="full_name", source="github", raw_value="John Doe")

    a = make_candidate(provenance=[p1])
    b = make_candidate(provenance=[p2])

    merged = merger.merge([a, b])

    assert len(merged.provenance) == 2
    sources = {p.source for p in merged.provenance}
    assert sources == {"csv", "github"}


def test_provenance_count_matches_sum(merger: CandidateMerger) -> None:
    """Total provenance count equals the sum of individual provenance counts."""
    p1 = Provenance(field_name="emails", source="csv",    raw_value="a@a.com")
    p2 = Provenance(field_name="emails", source="github", raw_value="a@a.com")
    p3 = Provenance(field_name="phones", source="csv",    raw_value="555-0000")

    a = make_candidate(provenance=[p1, p3])
    b = make_candidate(provenance=[p2])

    merged = merger.merge([a, b])

    assert len(merged.provenance) == 3


# ---------------------------------------------------------------------------
# candidate_id
# ---------------------------------------------------------------------------

def test_candidate_id_is_generated(merger: CandidateMerger) -> None:
    """Merged candidate always receives a non-None candidate_id."""
    merged = merger.merge([make_candidate()])

    assert merged.candidate_id is not None


def test_candidate_id_is_valid_uuid(merger: CandidateMerger) -> None:
    """Generated candidate_id parses as a valid UUID4."""
    merged = merger.merge([make_candidate()])

    parsed = uuid.UUID(merged.candidate_id, version=4)
    assert str(parsed) == merged.candidate_id


def test_candidate_id_unique_per_merge(merger: CandidateMerger) -> None:
    """Each merge call produces a different candidate_id."""
    a = make_candidate()

    id1 = merger.merge([a]).candidate_id
    id2 = merger.merge([a]).candidate_id

    assert id1 != id2


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_empty_list_raises_value_error(merger: CandidateMerger) -> None:
    with pytest.raises(ValueError, match="empty"):
        merger.merge([])


def test_single_candidate_passthrough(merger: CandidateMerger) -> None:
    """A single-element list merges cleanly with a new candidate_id."""
    a = make_candidate(emails=["solo@example.com"])

    merged = merger.merge([a])

    assert merged.emails == ["solo@example.com"]
    assert merged.candidate_id is not None


def test_first_non_empty_string_wins(merger: CandidateMerger) -> None:
    """Scalar string fields take the first non-empty value across sources."""
    a = make_candidate(full_name=None,    location=None)
    b = make_candidate(full_name="Alice", location="NYC")
    c = make_candidate(full_name="Bob",   location="LA")

    merged = merger.merge([a, b, c])

    assert merged.full_name == "Alice"
    assert merged.location == "NYC"


def test_experience_exact_duplicates_removed(merger: CandidateMerger) -> None:
    """Identical Experience entries appear only once after merging."""
    exp = Experience(company="Acme", title="Engineer", start_date="2020-01")
    a = make_candidate()
    a.experience = [exp]
    b = make_candidate()
    b.experience = [exp]

    merged = merger.merge([a, b])

    assert len(merged.experience) == 1


def test_education_exact_duplicates_removed(merger: CandidateMerger) -> None:
    """Identical Education entries appear only once after merging."""
    edu = Education(institution="MIT", degree="B.Sc.", field="CS")
    a = make_candidate()
    a.education = [edu]
    b = make_candidate()
    b.education = [edu]

    merged = merger.merge([a, b])

    assert len(merged.education) == 1
