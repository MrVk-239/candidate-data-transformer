"""
Date normalizer for the candidate data transformer pipeline.

Accepts several common date formats and returns a consistent ISO-8601 string.
Year-only values return ``YYYY``; all other valid inputs return ``YYYY-MM``.
Unrecognised inputs return ``None``.
"""

from __future__ import annotations

import re
from datetime import datetime


class DateNormalizer:
    """Normalize a partial date string to ``YYYY-MM`` or ``YYYY``.

    Supported input formats:

    ============  ===============  ===========
    Input         Example          Output
    ============  ===============  ===========
    ``YYYY-MM``   ``2024-01``      ``2024-01``
    ``MM/YYYY``   ``01/2024``      ``2024-01``
    ``Mon YYYY``  ``Jan 2024``     ``2024-01``
    ``Month YYYY``  ``January 2024``  ``2024-01``
    ``YYYY``      ``2024``         ``2024``
    ============  ===============  ===========
    """

    def normalize(self, date: str) -> str | None:
        """Parse ``date`` and return a normalized ISO-8601 partial date.

        Args:
            date: Raw date string in any supported format.

        Returns:
            ``"YYYY-MM"`` for month-precision dates, ``"YYYY"`` for
            year-only dates, or ``None`` if the input is unrecognised.
        """
        if not date or not date.strip():
            return None

        value = date.strip()

        # YYYY-MM — already normalized
        if re.fullmatch(r"\d{4}-\d{2}", value):
            return value

        # YYYY — year only
        if re.fullmatch(r"\d{4}", value):
            return value

        # MM/YYYY
        m = re.fullmatch(r"(\d{1,2})/(\d{4})", value)
        if m:
            return f"{m.group(2)}-{int(m.group(1)):02d}"

        # "Jan 2024" or "January 2024"
        for fmt in ("%b %Y", "%B %Y"):
            try:
                dt = datetime.strptime(value, fmt)
                return dt.strftime("%Y-%m")
            except ValueError:
                continue

        return None
