"""Typed schemas and input validation for eval-metrics-lite."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Sequence


@dataclass(frozen=True)
class AgreementResult:
    """Inter-rater agreement summary between human and automated judges."""

    kappa: float
    observed_agreement: float
    expected_agreement: float
    sample_size: int
    interpretation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CorrelationResult:
    """Bivariate correlation summary between paired continuous scores."""

    pearson_r: float
    spearman_rho: float
    sample_size: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ConfidenceInterval:
    """Wilson score binomial confidence interval."""

    proportion: float
    lower: float
    upper: float
    successes: int
    total: int
    z_score: float = 1.96

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RankingMetrics:
    """Top-K retrieval and recommendation quality metrics."""

    k: int
    precision_at_k: float
    ndcg_at_k: float
    hits: int
    relevant_total: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class QualityGateThresholds:
    """Configurable release-gate thresholds for automated evaluation audits."""

    min_kappa: float = 0.70
    min_pearson: float = 0.85
    min_pass_agreement: float = 0.90

    def __post_init__(self) -> None:
        if not -1.0 <= self.min_kappa <= 1.0:
            raise ValueError("min_kappa must be between -1.0 and 1.0")
        if not -1.0 <= self.min_pearson <= 1.0:
            raise ValueError("min_pearson must be between -1.0 and 1.0")
        if not 0.0 <= self.min_pass_agreement <= 1.0:
            raise ValueError("min_pass_agreement must be between 0.0 and 1.0")


@dataclass(frozen=True)
class EvalSuiteReport:
    """Aggregated evaluation audit report with release-gate verdict."""

    suite_name: str
    agreement: AgreementResult
    correlation: CorrelationResult
    pass_rate_ci: ConfidenceInterval
    passed_gate: bool
    gate_failures: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_paired_labels(
    human_labels: Sequence[Any],
    judge_labels: Sequence[Any],
) -> None:
    """Validate paired categorical label sequences."""
    if len(human_labels) == 0 or len(judge_labels) == 0:
        raise ValueError("Label sequences must not be empty.")
    if len(human_labels) != len(judge_labels):
        raise ValueError(
            f"Label sequences must have identical lengths "
            f"(got {len(human_labels)} vs {len(judge_labels)})."
        )


def validate_numeric_pairs(
    x: Sequence[float],
    y: Sequence[float],
) -> None:
    """Validate paired continuous numeric score sequences."""
    if len(x) < 2 or len(y) < 2:
        raise ValueError("At least 2 paired numeric observations are required.")
    if len(x) != len(y):
        raise ValueError(
            f"Numeric sequences must have identical lengths (got {len(x)} vs {len(y)})."
        )
    for idx, (xv, yv) in enumerate(zip(x, y)):
        if isinstance(xv, bool) or isinstance(yv, bool):
            raise TypeError(f"Boolean value not allowed at index {idx}.")
        if not isinstance(xv, (int, float)) or not isinstance(yv, (int, float)):
            raise TypeError(f"Non-numeric value at index {idx}.")


def validate_ranking_input(
    recommended: Sequence[Any],
    relevant: Sequence[Any],
    k: int,
) -> None:
    """Validate inputs for top-K ranking evaluation."""
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer.")
    if len(recommended) == 0:
        raise ValueError("recommended sequence must not be empty.")
    if len(set(recommended)) != len(recommended):
        raise ValueError("recommended sequence must not contain duplicate item IDs.")
