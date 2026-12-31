"""Lightweight statistical AI evaluation and ranking metrics."""

from .metrics import (
    cohens_kappa,
    compute_correlation,
    evaluate_ranking,
    ndcg_at_k,
    pearson_correlation,
    precision_at_k,
    spearman_correlation,
    wilson_confidence_interval,
)
from .reporting import (
    evaluate_judge_alignment,
    format_report_json,
    format_report_markdown,
)
from .schemas import (
    AgreementResult,
    ConfidenceInterval,
    CorrelationResult,
    EvalSuiteReport,
    QualityGateThresholds,
    RankingMetrics,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "AgreementResult",
    "ConfidenceInterval",
    "CorrelationResult",
    "EvalSuiteReport",
    "QualityGateThresholds",
    "RankingMetrics",
    "cohens_kappa",
    "compute_correlation",
    "evaluate_judge_alignment",
    "evaluate_ranking",
    "format_report_json",
    "format_report_markdown",
    "ndcg_at_k",
    "pearson_correlation",
    "precision_at_k",
    "spearman_correlation",
    "wilson_confidence_interval",
]
