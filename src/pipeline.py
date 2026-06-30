"""
End-to-end pipeline for the candidate data transformer.

Orchestrates: CSV parser → GitHub parser → merger → validator → projector.
"""

from __future__ import annotations

from pathlib import Path

from src.merger.merge import CandidateMerger
from src.parsers.csv_parser import CSVParser
from src.parsers.github_parser import GitHubParser
from src.projection.projector import Projector
from src.validator.schema import CandidateValidator


class CandidatePipeline:
    """Run all pipeline stages for a single candidate from one or more sources.

    Args:
        csv_path:    Path to the recruiter CSV file (optional).
        github_path: Path to the plain-text GitHub profile (optional).
        config:      Projection config dict passed to ``Projector.project``.
    """

    def __init__(
        self,
        csv_path:    str | Path | None = None,
        github_path: str | Path | None = None,
        config:      dict | None = None,
    ) -> None:
        self.csv_path    = Path(csv_path)    if csv_path    else None
        self.github_path = Path(github_path) if github_path else None
        self.config      = config or {}

    def run(self) -> dict:
        """Execute the full pipeline and return a projected output dict.

        Returns:
            A plain dict ready for JSON serialisation, or ``{}`` if no
            input sources were provided.
        """
        candidates = []

        if self.csv_path:
            candidates.extend(CSVParser(self.csv_path).parse())

        if self.github_path:
            candidates.append(GitHubParser(self.github_path).parse())

        if not candidates:
            return {}

        merged    = CandidateMerger().merge(candidates)
        validated = CandidateValidator().validate(merged)
        return Projector().project(validated, self.config)
