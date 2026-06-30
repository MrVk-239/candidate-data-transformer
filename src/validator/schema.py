"""
Candidate validator / normalizer for the candidate data transformer pipeline.

Applies the four normalizers to a Candidate and returns a cleaned copy.
Invalid emails and phones are removed; skill names and dates are normalized.
The input Candidate is never mutated.
"""

from __future__ import annotations

from src.models import Candidate, Education, Experience, Skill
from src.normalizers.date import DateNormalizer
from src.normalizers.email import EmailNormalizer
from src.normalizers.phone import PhoneNormalizer
from src.normalizers.skills import SkillNormalizer


class CandidateValidator:
    """Normalize and clean a Candidate using the four normalizer classes.

    * Emails — lowercased, stripped, regex-validated; invalid ones removed.
    * Phones — parsed via ``phonenumbers``; invalid ones removed; valid ones
      returned in E.164 format.
    * Skills — aliases resolved (e.g. ``"py"`` → ``"Python"``).
    * Dates — normalized to ``YYYY-MM`` or ``YYYY``; invalid dates set to ``None``.
    """

    def __init__(self) -> None:
        self._email = EmailNormalizer()
        self._phone = PhoneNormalizer()
        self._date  = DateNormalizer()
        self._skill = SkillNormalizer()

    def validate(self, candidate: Candidate) -> Candidate:
        """Return a cleaned copy of ``candidate``.

        Args:
            candidate: The raw merged candidate to validate.

        Returns:
            A new ``Candidate`` with normalized / filtered field values.
        """
        clean_emails = [
            n for e in candidate.emails
            if (n := self._email.normalize(e)) is not None
        ]
        clean_phones = [
            n for p in candidate.phones
            if (n := self._phone.normalize(p)) is not None
        ]
        clean_skills = [
            s.model_copy(update={"name": self._skill.normalize(s.name)})
            for s in candidate.skills
        ]
        clean_experience = [self._clean_experience(e) for e in candidate.experience]
        clean_education  = [self._clean_education(e)  for e in candidate.education]

        return candidate.model_copy(update={
            "emails":     clean_emails,
            "phones":     clean_phones,
            "skills":     clean_skills,
            "experience": clean_experience,
            "education":  clean_education,
        })

    def _clean_experience(self, exp: Experience) -> Experience:
        return exp.model_copy(update={
            "start_date": self._date.normalize(exp.start_date) if exp.start_date else None,
            "end_date":   self._date.normalize(exp.end_date)   if exp.end_date   else None,
        })

    def _clean_education(self, edu: Education) -> Education:
        return edu.model_copy(update={
            "start_date": self._date.normalize(edu.start_date) if edu.start_date else None,
            "end_date":   self._date.normalize(edu.end_date)   if edu.end_date   else None,
        })
