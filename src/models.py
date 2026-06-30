"""
Pydantic v2 models for the candidate data transformer pipeline.

These models represent a normalized candidate profile assembled from one or
more raw sources (resume, LinkedIn scrape, job-board API, etc.).
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ContactLinks(BaseModel):
    """External profile URLs attached to a candidate."""

    github: Optional[str] = None
    linkedin: Optional[str] = None
    portfolio: Optional[str] = None


class Skill(BaseModel):
    """A single skill extracted from one or more sources.

    Attributes:
        name: Human-readable skill label (e.g. "Python", "Kubernetes").
        confidence: Normalized score in [0.0, 1.0] reflecting extraction
            certainty across all contributing sources.
        sources: Identifiers of the raw documents or API fields that
            mentioned this skill (e.g. "resume:skills", "linkedin:summary").
    """

    name: str
    confidence: float = 0.0
    sources: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    """A single work-history entry.

    Attributes:
        start_date: ISO-8601 date string (e.g. "2020-01"). None if unavailable.
        end_date: ISO-8601 date string. None indicates a current/ongoing role.
    """

    company: str
    title: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class Education(BaseModel):
    """A single educational credential.

    Attributes:
        start_date: ISO-8601 date string for enrolment. None if unavailable.
        end_date: ISO-8601 date string for graduation. None if unavailable.
    """

    institution: str
    degree: Optional[str] = None
    field: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class Provenance(BaseModel):
    """Audit record linking a normalized field back to its raw origin.

    Keeping one entry per transformed field lets consumers trace where every
    piece of data came from and what it looked like before normalization.

    Attributes:
        field_name: Dotted path of the Candidate field this record describes,
            e.g. "full_name" or "skills[0].name".
        source: Identifier of the originating document or API call.
        raw_value: The field value exactly as it appeared before transformation.
    """

    field_name: str
    source: str
    raw_value: str
    normalized_value: Optional[str] = None


class Candidate(BaseModel):
    """Fully normalized candidate profile produced by the transformer.

    Attributes:
        candidate_id: Stable unique identifier for this candidate record.
        full_name: Normalized display name.
        emails: Deduplicated list of email addresses.
        phones: Deduplicated list of phone numbers in E.164 or raw form.
        location: Free-text location string (e.g. "San Francisco, CA").
        headline: Short professional summary or job title.
        links: Structured external profile URLs.
        skills: Extracted and deduplicated skills with confidence scores.
        experience: Chronologically ordered work-history entries.
        education: Educational credentials, most recent first.
        provenance: Audit trail mapping normalized fields to raw source values.
        overall_confidence: Aggregate confidence score in [0.0, 1.0] rolled up
            from individual extraction scores and source coverage.
    """

    candidate_id: Optional[str] = None
    full_name: Optional[str] = None
    emails: list[str] = Field(default_factory=list)
    phones: list[str] = Field(default_factory=list)
    location: Optional[str] = None
    headline: Optional[str] = None
    links: ContactLinks = Field(default_factory=ContactLinks)
    skills: list[Skill] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)
    overall_confidence: float = 0.0
