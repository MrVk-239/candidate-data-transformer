"""
Phone number normalizer for the candidate data transformer pipeline.

Uses the ``phonenumbers`` library to parse and return E.164-formatted numbers.
Numbers that cannot be parsed or are structurally invalid return ``None``.
"""

from __future__ import annotations

import phonenumbers


class PhoneNormalizer:
    """Normalize a raw phone string to E.164 format.

    Defaults to the US region when no country code is present, which covers
    the majority of recruiter-supplied data. Numbers that fail to parse or
    fail ``is_valid_number`` checks return ``None``.
    """

    DEFAULT_REGION = "US"

    def normalize(self, phone: str) -> str | None:
        """Parse ``phone`` and return its E.164 representation.

        Args:
            phone: Raw phone string (e.g. ``"(415) 555-1234"``,
                ``"+1 212-555-1234"``, ``"5551234567"``).

        Returns:
            E.164 string (e.g. ``"+14155551234"``) or ``None`` if the
            input cannot be parsed or is not a valid number.
        """
        if not phone or not phone.strip():
            return None
        try:
            parsed = phonenumbers.parse(phone, self.DEFAULT_REGION)
        except phonenumbers.NumberParseException:
            return None

        if not phonenumbers.is_valid_number(parsed):
            return None

        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
