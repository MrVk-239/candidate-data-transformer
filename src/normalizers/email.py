"""
Email address normalizer for the candidate data transformer pipeline.

Applies whitespace stripping and lowercasing, then validates the result
against a basic RFC-5321-inspired regex. Invalid addresses return ``None``.
"""

from __future__ import annotations

import re

# Covers the vast majority of real-world addresses without going full RFC 5321.
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


class EmailNormalizer:
    """Normalize a raw email string to a canonical lowercase form.

    Validation is intentionally permissive — the goal is to reject obvious
    garbage (missing ``@``, no TLD, leading/trailing junk) rather than to
    enforce the full RFC.
    """

    def normalize(self, email: str) -> str | None:
        """Strip, lowercase, and validate ``email``.

        Args:
            email: Raw email string (e.g. ``"  Jane@Example.COM  "``).

        Returns:
            Lowercased, stripped email (e.g. ``"jane@example.com"``) or
            ``None`` if the value is empty or fails basic validation.
        """
        if not email or not email.strip():
            return None

        normalized = email.strip().lower()

        if not _EMAIL_RE.match(normalized):
            return None

        return normalized
