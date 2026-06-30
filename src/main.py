"""
Command-line entry point for the Candidate Data Transformer.

Usage
-----
    python -m src.main --csv path/to/candidates.csv
    python -m src.main --github path/to/profile.txt
    python -m src.main --csv candidates.csv --github profile.txt --config cfg.json

At least one of --csv or --github is required.
--config accepts a JSON file whose contents are passed as the projection config.
"""

from __future__ import annotations

import argparse
import json
import sys

from src.pipeline import CandidatePipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transform candidate data from multiple sources into a unified profile."
    )
    parser.add_argument("--csv",    metavar="PATH", help="Recruiter CSV file path.")
    parser.add_argument("--github", metavar="PATH", help="GitHub plain-text profile path.")
    parser.add_argument("--config", metavar="PATH", help="JSON projection config file path.")

    args = parser.parse_args()

    if not args.csv and not args.github:
        parser.error("At least one of --csv or --github is required.")

    config: dict = {}
    if args.config:
        with open(args.config, encoding="utf-8") as fh:
            config = json.load(fh)

    result = CandidatePipeline(
        csv_path=args.csv,
        github_path=args.github,
        config=config,
    ).run()

    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
