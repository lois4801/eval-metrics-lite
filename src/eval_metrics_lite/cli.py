"""Command-line interface for eval-metrics-lite."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .reporting import (
    evaluate_judge_alignment,
    format_report_json,
    format_report_markdown,
)
from .schemas import QualityGateThresholds


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="eval-metrics-lite",
        description="Run judge-vs-human alignment audit and quality gate checks.",
    )
    parser.add_argument("--input", required=True, help="Path to JSON payload with paired labels and scores.")
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format.")
    parser.add_argument("--min-kappa", type=float, default=0.70, help="Minimum Cohen's Kappa threshold.")
    parser.add_argument("--min-pearson", type=float, default=0.85, help="Minimum Pearson r threshold.")
    parser.add_argument("--min-agreement", type=float, default=0.90, help="Minimum observed agreement.")
    args = parser.parse_args(argv)

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    thresholds = QualityGateThresholds(
        min_kappa=args.min_kappa,
        min_pearson=args.min_pearson,
        min_pass_agreement=args.min_agreement,
    )
    report = evaluate_judge_alignment(
        suite_name=payload.get("suite_name", "evaluation-suite"),
        human_labels=payload["human_labels"],
        judge_labels=payload["judge_labels"],
        human_scores=payload["human_scores"],
        judge_scores=payload["judge_scores"],
        thresholds=thresholds,
    )

    if args.format == "markdown":
        print(format_report_markdown(report))
    else:
        print(format_report_json(report))
    return 0 if report.passed_gate else 2


if __name__ == "__main__":
    sys.exit(main())
