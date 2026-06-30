"""
Candidate merge engine for the candidate data transformer pipeline.

Combines multiple ``Candidate`` objects representing the same person (from
different sources) into a single, deduplicated, authoritative record.
"""

from __future__ import annotations

import uuid
from typing import Generator, Iterable

from src.models import Candidate, ContactLinks, Provenance, Skill


class CandidateMerger:
    """Merge a list of same-person Candidates into one authoritative record.

    Merge policy
    ------------
    Scalar strings (full_name, location, headline)
        First non-empty value across all sources.
    Emails / phones
        Ordered union — duplicates removed, original order preserved.
    Skills
        Merged by name.  A duplicate skill raises its confidence by 0.1
        (capped at 1.0) and merges the sources lists.
    Experience / Education
        Concatenated; exact duplicates (by field values) removed.
    Links
        First non-empty value per field (github / linkedin / portfolio).
    Provenance
        All records from all sources appended as-is.
    overall_confidence
        Heuristic: 0.5 base + up to 0.3 for multiple sources + up to 0.2
        for field coverage.  Clamped to 1.0.
    candidate_id
        Always generated fresh via ``uuid.uuid4()``.
    """

    def merge(self, candidates: list[Candidate]) -> Candidate:
        """Merge ``candidates`` into a single ``Candidate``.

        Args:
            candidates: One or more ``Candidate`` objects for the same person.

        Returns:
            A new ``Candidate`` with a generated ``candidate_id``.

        Raises:
            ValueError: If ``candidates`` is empty.
        """
        if not candidates:
            raise ValueError("Cannot merge an empty list of candidates.")

        full_name = self._first_str(c.full_name for c in candidates)
        location  = self._first_str(c.location  for c in candidates)
        headline  = self._first_str(c.headline  for c in candidates)

        emails = self._ordered_union(e for c in candidates for e in c.emails)
        phones = self._ordered_union(p for c in candidates for p in c.phones)

        links      = self._merge_links(candidates)
        skills     = self._merge_skills(candidates)
        experience = self._merge_dedup(c.experience for c in candidates)
        education  = self._merge_dedup(c.education  for c in candidates)

        provenance: list[Provenance] = [p for c in candidates for p in c.provenance]

        merged = Candidate(
            candidate_id=str(uuid.uuid4()),
            full_name=full_name,
            location=location,
            headline=headline,
            emails=emails,
            phones=phones,
            links=links,
            skills=skills,
            experience=experience,
            education=education,
            provenance=provenance,
        )
        merged.overall_confidence = self._compute_confidence(candidates, merged)
        return merged

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _first_str(values: Iterable[str | None]) -> str | None:
        """Return the first non-empty string from an iterable."""
        return next((v for v in values if v and v.strip()), None)

    @staticmethod
    def _ordered_union(values: Iterable[str]) -> list[str]:
        """Deduplicate while preserving first-seen insertion order."""
        return list(dict.fromkeys(values))

    @staticmethod
    def _merge_links(candidates: list[Candidate]) -> ContactLinks:
        """Return a ContactLinks built from the first non-empty value per field."""
        return ContactLinks(
            github=next(
                (c.links.github for c in candidates if c.links.github), None
            ),
            linkedin=next(
                (c.links.linkedin for c in candidates if c.links.linkedin), None
            ),
            portfolio=next(
                (c.links.portfolio for c in candidates if c.links.portfolio), None
            ),
        )

    @staticmethod
    def _merge_skills(candidates: list[Candidate]) -> list[Skill]:
        """Merge skills by name; boost confidence and combine sources on collision."""
        merged: dict[str, Skill] = {}
        for candidate in candidates:
            for skill in candidate.skills:
                if skill.name not in merged:
                    merged[skill.name] = Skill(
                        name=skill.name,
                        confidence=skill.confidence,
                        sources=list(skill.sources),
                    )
                else:
                    existing = merged[skill.name]
                    merged[skill.name] = Skill(
                        name=skill.name,
                        confidence=min(
                            1.0,
                            max(existing.confidence, skill.confidence) + 0.1,
                        ),
                        sources=list(
                            dict.fromkeys(existing.sources + skill.sources)
                        ),
                    )
        return list(merged.values())

    @staticmethod
    def _merge_dedup(groups: Iterable[list]) -> list:
        """Concatenate model lists, dropping exact duplicates by field values."""
        seen: set[str] = set()
        result = []
        for item in (item for group in groups for item in group):
            key = str(item.model_dump())
            if key not in seen:
                seen.add(key)
                result.append(item)
        return result

    @staticmethod
    def _compute_confidence(
        candidates: list[Candidate], merged: Candidate
    ) -> float:
        """Heuristic confidence score in [0.0, 1.0].

        * Base: 0.5
        * Source bonus: +0.1 per extra source beyond the first, capped at 0.3
        * Field bonus: fraction of 9 key fields populated × 0.2
        """
        source_bonus = min(0.3, (len(candidates) - 1) * 0.1)

        populated = sum([
            bool(merged.full_name),
            bool(merged.emails),
            bool(merged.phones),
            bool(merged.location),
            bool(merged.headline),
            bool(
                merged.links.github
                or merged.links.linkedin
                or merged.links.portfolio
            ),
            bool(merged.skills),
            bool(merged.experience),
            bool(merged.education),
        ])
        field_bonus = (populated / 9) * 0.2

        return min(1.0, 0.5 + source_bonus + field_bonus)
