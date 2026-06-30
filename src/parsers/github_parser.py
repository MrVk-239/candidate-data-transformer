"""
Plain-text GitHub profile parser for the candidate data transformer pipeline.

The expected format uses ``Key: Value`` for scalar fields and a bare ``Key:``
header followed by one value per line for multi-value fields (Skills, GitHub).
Raw values are returned exactly as found — no normalization is applied.
"""

from __future__ import annotations

from pathlib import Path

from src.models import Candidate, ContactLinks, Provenance, Skill
from src.utils.constants import GITHUB_SOURCE


class GitHubParser:
    """Parse a plain-text GitHub profile into a ``Candidate`` object.

    Scalar fields (Name, Headline, Location) use ``Key: Value`` syntax.
    Multi-value sections (Skills, GitHub) use a bare ``Key:`` header
    followed by one entry per line. Blank lines reset the active section.

    Args:
        file_path: Path to the plain-text profile file.

    Raises:
        FileNotFoundError: If ``file_path`` does not exist.
    """

    SOURCE = GITHUB_SOURCE

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)

    def parse(self) -> Candidate:
        """Parse the profile file and return a ``Candidate``.

        Returns:
            A ``Candidate`` populated from the profile fields.

        Raises:
            FileNotFoundError: If the file does not exist.
        """
        if not self.file_path.exists():
            raise FileNotFoundError(f"Profile file not found: {self.file_path}")

        text = self.file_path.read_text(encoding="utf-8")
        sections = self._parse_sections(text)
        return self._build_candidate(sections)

    def _parse_sections(self, text: str) -> dict[str, list[str]]:
        """Parse profile text into a mapping of section key → value lines.

        Lines inside an active multi-value section are stored verbatim,
        which preserves URLs that contain colons (e.g. ``https://...``).
        Blank lines reset the active section context.

        Args:
            text: Full contents of the profile file.

        Returns:
            Dict mapping lowercased section keys to their value lines.
        """
        sections: dict[str, list[str]] = {}
        current_key: str | None = None

        for line in text.splitlines():
            stripped = line.strip()

            if not stripped:
                current_key = None
                continue

            if current_key is not None:
                # Inside a multi-line section — store as-is (handles URLs).
                sections[current_key].append(stripped)
                continue

            key, sep, value = stripped.partition(":")
            if sep and value.strip():
                # Inline scalar: "Name: John Doe"
                sections[key.strip().lower()] = [value.strip()]
            elif sep:
                # Section header: "Skills:" or "GitHub:"
                current_key = key.strip().lower()
                sections.setdefault(current_key, [])

        return sections

    def _build_candidate(self, sections: dict[str, list[str]]) -> Candidate:
        """Convert parsed sections into a ``Candidate`` instance.

        Args:
            sections: Output of ``_parse_sections``.

        Returns:
            A populated ``Candidate``.
        """
        provenance: list[Provenance] = []

        def track(field_name: str, raw_value: str) -> str:
            """Append a Provenance record and return the raw value."""
            provenance.append(
                Provenance(field_name=field_name, source=self.SOURCE, raw_value=raw_value)
            )
            return raw_value

        def first(key: str) -> str | None:
            """Return the first value for a section key, or None."""
            values = sections.get(key, [])
            return values[0] if values else None

        raw_name = first("name")
        full_name = track("full_name", raw_name) if raw_name else None

        raw_headline = first("headline")
        headline = track("headline", raw_headline) if raw_headline else None

        raw_location = first("location")
        location = track("location", raw_location) if raw_location else None

        raw_github = first("github")
        if raw_github:
            track("links.github", raw_github)
        links = ContactLinks(github=raw_github)

        skills: list[Skill] = []
        for skill_name in sections.get("skills", []):
            if not skill_name:
                continue
            provenance.append(
                Provenance(
                    field_name=f"skills[{skill_name}]",
                    source=self.SOURCE,
                    raw_value=skill_name,
                )
            )
            skills.append(Skill(name=skill_name))

        return Candidate(
            full_name=full_name,
            headline=headline,
            location=location,
            links=links,
            skills=skills,
            provenance=provenance,
        )
