"""Tests for src.validator.schema.CandidateValidator."""

from __future__ import annotations

import pytest

from src.models import Candidate, Education, Experience, Skill
from src.validator.schema import CandidateValidator


@pytest.fixture
def validator() -> CandidateValidator:
    return CandidateValidator()


# ---------------------------------------------------------------------------
# Emails
# ---------------------------------------------------------------------------

def test_invalid_email_removed(validator: CandidateValidator) -> None:
    c = Candidate(emails=["valid@example.com", "not-an-email"])
    result = validator.validate(c)
    assert result.emails == ["valid@example.com"]


def test_email_normalized_to_lowercase(validator: CandidateValidator) -> None:
    c = Candidate(emails=["USER@EXAMPLE.COM"])
    result = validator.validate(c)
    assert result.emails == ["user@example.com"]


def test_email_whitespace_stripped(validator: CandidateValidator) -> None:
    c = Candidate(emails=["  user@example.com  "])
    result = validator.validate(c)
    assert result.emails == ["user@example.com"]


def test_all_invalid_emails_removed(validator: CandidateValidator) -> None:
    c = Candidate(emails=["bad", "@nope", "missing-tld@domain"])
    result = validator.validate(c)
    assert result.emails == []


# ---------------------------------------------------------------------------
# Phones
# ---------------------------------------------------------------------------

def test_invalid_phone_removed(validator: CandidateValidator) -> None:
    c = Candidate(phones=["not-a-phone", "2025550100"])
    result = validator.validate(c)
    assert "not-a-phone" not in result.phones
    assert "+12025550100" in result.phones


def test_phone_normalized_to_e164(validator: CandidateValidator) -> None:
    c = Candidate(phones=["(202) 555-0100"])
    result = validator.validate(c)
    assert result.phones == ["+12025550100"]


def test_all_invalid_phones_removed(validator: CandidateValidator) -> None:
    c = Candidate(phones=["abc", "123"])
    result = validator.validate(c)
    assert result.phones == []


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_skill_alias_normalized(validator: CandidateValidator) -> None:
    c = Candidate(skills=[Skill(name="py")])
    result = validator.validate(c)
    assert result.skills[0].name == "Python"


def test_skill_cpp_alias(validator: CandidateValidator) -> None:
    c = Candidate(skills=[Skill(name="cpp")])
    result = validator.validate(c)
    assert result.skills[0].name == "C++"


def test_skill_confidence_preserved(validator: CandidateValidator) -> None:
    c = Candidate(skills=[Skill(name="cpp", confidence=0.8, sources=["csv"])])
    result = validator.validate(c)
    assert result.skills[0].confidence == 0.8
    assert result.skills[0].sources == ["csv"]


def test_unknown_skill_unchanged(validator: CandidateValidator) -> None:
    c = Candidate(skills=[Skill(name="Kubernetes")])
    result = validator.validate(c)
    assert result.skills[0].name == "Kubernetes"


# ---------------------------------------------------------------------------
# Dates — Experience
# ---------------------------------------------------------------------------

def test_experience_start_date_normalized(validator: CandidateValidator) -> None:
    exp = Experience(company="Acme", title="Dev", start_date="Jan 2020")
    c = Candidate()
    c.experience = [exp]
    result = validator.validate(c)
    assert result.experience[0].start_date == "2020-01"


def test_experience_end_date_normalized(validator: CandidateValidator) -> None:
    exp = Experience(company="Acme", title="Dev", end_date="December 2023")
    c = Candidate()
    c.experience = [exp]
    result = validator.validate(c)
    assert result.experience[0].end_date == "2023-12"


def test_experience_none_dates_unchanged(validator: CandidateValidator) -> None:
    exp = Experience(company="Acme", title="Dev")
    c = Candidate()
    c.experience = [exp]
    result = validator.validate(c)
    assert result.experience[0].start_date is None
    assert result.experience[0].end_date is None


# ---------------------------------------------------------------------------
# Dates — Education
# ---------------------------------------------------------------------------

def test_education_dates_normalized(validator: CandidateValidator) -> None:
    edu = Education(institution="MIT", start_date="09/2016", end_date="06/2020")
    c = Candidate()
    c.education = [edu]
    result = validator.validate(c)
    assert result.education[0].start_date == "2016-09"
    assert result.education[0].end_date == "2020-06"


# ---------------------------------------------------------------------------
# Immutability
# ---------------------------------------------------------------------------

def test_original_candidate_not_mutated(validator: CandidateValidator) -> None:
    c = Candidate(emails=["USER@EXAMPLE.COM"], phones=["not-a-phone"])
    validator.validate(c)
    assert c.emails == ["USER@EXAMPLE.COM"]
    assert c.phones == ["not-a-phone"]
