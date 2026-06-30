"""
CSV parser for the candidate data transformer pipeline.

Reads a recruiter-supplied CSV file and converts each row into a
``Candidate`` object with associated ``Skill`` and ``Provenance`` records.
Raw values are returned exactly as found — no normalization is applied.

Column names are declared as constants at the top of this module so that
adapting to a new CSV format only requires updating those constants.
"""

from __future__ import annotations

import csv
from pathlib import Path

from src.models import Candidate, Provenance, Skill
from src.utils.constants import CSV_SOURCE

# ---------------------------------------------------------------------------
# Column name constants — update here when the recruiter renames columns.
# ---------------------------------------------------------------------------
COL_NAME = "name"
COL_EMAIL = "email"
COL_PHONE = "phone"
COL_LOCATION = "location"
COL_HEADLINE = "headline"
COL_SKILLS = "skills"

REQUIRED_COLUMNS: frozenset[str] = frozenset(
    {COL_NAME, COL_EMAIL, COL_PHONE, COL_LOCATION, COL_HEADLINE, COL_SKILLS}
)


class CSVParser:
    """Parse a recruiter CSV file into a list of ``Candidate`` objects.

    Expected columns are declared as module-level constants (``COL_*``).
    The ``skills`` column is a comma-separated list of skill names.

    Args:
        csv_path: Path to the CSV file to parse.

    Raises:
        FileNotFoundError: If ``csv_path`` does not exist.
        ValueError: If the CSV is missing one or more required columns.
    """

    SOURCE = CSV_SOURCE

    def __init__(self, csv_path: str | Path) -> None:
        self.csv_path = Path(csv_path)

    def parse(self) -> list[Candidate]:
        """Read the CSV and return one ``Candidate`` per non-empty row.

        Returns:
            A list of ``Candidate`` instances in file order.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If required columns are absent from the header.
        """
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {self.csv_path}")

        candidates: list[Candidate] = []

        with self.csv_path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)

            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing:
                raise ValueError(
                    f"CSV is missing required columns: {sorted(missing)}"
                )

            for row in reader:
                if not any(v.strip() for v in row.values() if v):
                    continue  # skip completely empty rows
                candidates.append(self._row_to_candidate(row))

        return candidates

    def _row_to_candidate(self, row: dict[str, str]) -> Candidate:
        """Convert a single CSV row to a ``Candidate``.

        Args:
            row: Raw key/value pairs from ``csv.DictReader``.

        Returns:
            A populated ``Candidate`` instance.
        """
        provenance: list[Provenance] = []

        def track(field_name: str, raw_value: str) -> str:
            """Record provenance for a field and return the raw value."""
            provenance.append(
                Provenance(field_name=field_name, source=self.SOURCE, raw_value=raw_value)
            )
            return raw_value

        name = row.get(COL_NAME, "").strip()
        full_name = track("full_name", name) if name else None

        email = row.get(COL_EMAIL, "").strip()
        emails = [track("emails", email)] if email else []

        phone = row.get(COL_PHONE, "").strip()
        phones = [track("phones", phone)] if phone else []

        location_raw = row.get(COL_LOCATION, "").strip()
        location = track("location", location_raw) if location_raw else None

        headline_raw = row.get(COL_HEADLINE, "").strip()
        headline = track("headline", headline_raw) if headline_raw else None

        skills = self._parse_skills(row.get(COL_SKILLS, ""), provenance)

        return Candidate(
            full_name=full_name,
            emails=emails,
            phones=phones,
            location=location,
            headline=headline,
            skills=skills,
            provenance=provenance,
        )

    def _parse_skills(
        self, raw: str, provenance: list[Provenance]
    ) -> list[Skill]:
        """Split a comma-separated skills string into ``Skill`` objects.

        Each skill gets a ``Provenance`` entry with a qualified field name
        of the form ``"skills[<name>]"`` so individual skills can be traced
        back to their source unambiguously.

        Args:
            raw: The raw skills cell value (e.g. ``"Python,C++,Docker"``).
            provenance: The provenance list to append records to.

        Returns:
            A list of ``Skill`` instances with default confidence.
        """
        skills: list[Skill] = []
        for token in raw.split(","):
            name = token.strip()
            if not name:
                continue
            provenance.append(
                Provenance(
                    field_name=f"skills[{name}]",
                    source=self.SOURCE,
                    raw_value=name,
                )
            )
            skills.append(Skill(name=name))
        return skills
