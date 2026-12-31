"""High-level evaluation suite reporting and release-gate formatting."""

from __future__ import annotations

import json
from typing import Any, Sequence

from .metrics import cohens_kappa, compute_correlation, wilson_confidence_interval
from .schemas import EvalSuiteReport, QualityGateThresholds


def evaluate_judge_alignment(
    suite_name: str,
    human_labels: Sequence[Any],
    judge_labels: Sequence[Any],
    human_scores: Sequence[float],
    judge_scores: Sequence[float],
    thresholds: QualityGateThresholds | None = None,
) -> EvalSuiteReport:
    """Run full judge-vs-human alignment audit and apply release quality gates."""
    gate = thresholds or QualityGateThresholds()
    agreement = cohens_kappa(human_labels, judge_labels)
    correlation = compute_correlation(human_scores, judge_scores)
    matches = sum(1 for h, j in zip(human_labels, judge_labels) if h == j)
    pass_rate_ci = wilson_confidence_interval(matches, len(human_labels))

    failures: list[str] = []
    if agreement.kappa < gate.min_kappa:
        failures.append(
            f"Cohen's Kappa {agreement.kappa:.4f} below threshold {gate.min_kappa:.2f}"
        )
    if correlation.pearson_r < gate.min_pearson:
        failures.append(
            f"Pearson r {correlation.pearson_r:.4f} below threshold {gate.min_pearson:.2f}"
        )
    if agreement.observed_agreement < gate.min_pass_agreement:
        failures.append(
            f"Pass/fail agreement {agreement.observed_agreement:.4f} below threshold "
            f"{gate.min_pass_agreement:.2f}"
        )

    return EvalSuiteReport(
        suite_name=suite_name,
        agreement=agreement,
        correlation=correlation,
        pass_rate_ci=pass_rate_ci,
        passed_gate=len(failures) == 0,
        gate_failures=tuple(failures),
    )


def format_report_json(report: EvalSuiteReport) -> str:
    """Serialize an EvalSuiteReport to indented JSON."""
    return json.dumps(report.to_dict(), indent=2)


def format_report_markdown(report: EvalSuiteReport) -> str:
    """Render an executive Markdown summary table for CI logs or Pull Requests."""
    verdict = "PASS" if report.passed_gate else "FAIL"
    lines = [
        f"### Evaluation Audit: {report.suite_name} ({verdict})",
        "",
        "| Metric | Value | Detail |",
        "| --- | --- | --- |",
        f"| Cohen's Kappa | `{report.agreement.kappa:.4f}` | {report.agreement.interpretation} (n={report.agreement.sample_size}) |",
        f"| Observed Agreement | `{report.agreement.observed_agreement:.4f}` | 95% Wilson CI [{report.pass_rate_ci.lower:.4f}, {report.pass_rate_ci.upper:.4f}] |",
        f"| Pearson r | `{report.correlation.pearson_r:.4f}` | Linear judge-vs-human correlation |",
        f"| Spearman rho | `{report.correlation.spearman_rho:.4f}` | Rank-order alignment |",
    ]
    if report.gate_failures:
        lines.append("")
        lines.append("**Gate Failures:**")
        for failure in report.gate_failures:
            lines.append(f"- {failure}")
    return "\n".join(lines)
