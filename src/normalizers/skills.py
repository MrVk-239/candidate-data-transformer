"""
Skill name normalizer for the candidate data transformer pipeline.

Maps common shorthand aliases to their canonical display names. Skills not
found in the alias table are returned stripped but otherwise unchanged, so
the normalizer is safe to apply to any skill string.
"""

from __future__ import annotations

# Keys are lowercased aliases; values are canonical display names.
_ALIASES: dict[str, str] = {
    "cpp": "C++",
    "cplusplus": "C++",
    "py": "Python",
    "node": "Node.js",
    "js": "JavaScript",
}


class SkillNormalizer:
    """Resolve skill aliases to their canonical names.

    Lookup is case-insensitive. Skills with no matching alias are returned
    as-is (after stripping whitespace).
    """

    def normalize(self, skill: str) -> str:
        """Return the canonical name for ``skill``.

        Args:
            skill: Raw skill string (e.g. ``"cpp"``, ``"Python"``,
                ``"  JS  "``).

        Returns:
            Canonical skill name (e.g. ``"C++"``, ``"Python"``,
            ``"JavaScript"``). Unknown skills are returned stripped.
        """
        stripped = skill.strip()
        return _ALIASES.get(stripped.lower(), stripped)
