"""
Field projector for the candidate data transformer pipeline.

Converts a ``Candidate`` model into a plain dict, applying optional field
selection, renaming, confidence exclusion, and missing-field handling.
"""

from __future__ import annotations

from src.models import Candidate


class Projector:
    """Project a Candidate into a plain dict according to a config.

    Config keys (all optional)
    --------------------------
    fields : list[str]
        If provided, only these keys are included in the output.
    rename : dict[str, str]
        Map of ``{original_key: new_key}`` applied after field selection.
    exclude_confidence : bool
        If ``True``, ``overall_confidence`` is removed from the output.
    on_missing : "null" | "omit"
        What to do when a requested field is absent from the model.
        ``"null"`` (default) includes the key with a ``None`` value;
        ``"omit"`` silently skips the key.
    """

    def project(self, candidate: Candidate, config: dict) -> dict:
        """Convert ``candidate`` to a dict using ``config`` rules.

        Args:
            candidate: The candidate to project.
            config: Projection configuration (see class docstring).

        Returns:
            A plain dict ready for JSON serialisation.
        """
        data: dict = candidate.model_dump()

        fields = config.get("fields")
        if fields:
            on_missing = config.get("on_missing", "null")
            projected: dict = {}
            for field in fields:
                if field in data:
                    projected[field] = data[field]
                elif on_missing == "null":
                    projected[field] = None
                # on_missing == "omit": skip absent keys silently
            data = projected

        if config.get("exclude_confidence", False):
            data.pop("overall_confidence", None)

        for old, new in config.get("rename", {}).items():
            if old in data:
                data[new] = data.pop(old)

        return data
