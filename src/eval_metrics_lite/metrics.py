"""Core statistical evaluation and ranking metric implementations."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Sequence

from .schemas import (
    AgreementResult,
    ConfidenceInterval,
    CorrelationResult,
    RankingMetrics,
    validate_numeric_pairs,
    validate_paired_labels,
    validate_ranking_input,
)


def _interpret_kappa(kappa: float) -> str:
    """Return the Landis & Koch (1977) qualitative agreement band."""
    if kappa < 0.0:
        return "Poor"
    if kappa <= 0.20:
        return "Slight"
    if kappa <= 0.40:
        return "Fair"
    if kappa <= 0.60:
        return "Moderate"
    if kappa <= 0.80:
        return "Substantial"
    return "Almost Perfect"


def cohens_kappa(
    human_labels: Sequence[Any],
    judge_labels: Sequence[Any],
) -> AgreementResult:
    """Compute unweighted Cohen's Kappa between human and automated judge labels."""
    validate_paired_labels(human_labels, judge_labels)
    n = len(human_labels)
    observed = sum(1 for h, j in zip(human_labels, judge_labels) if h == j) / n

    human_counts = Counter(human_labels)
    judge_counts = Counter(judge_labels)
    categories = set(human_counts.keys()) | set(judge_counts.keys())
    expected = sum((human_counts[c] / n) * (judge_counts[c] / n) for c in categories)

    if math.isclose(1.0 - expected, 0.0, abs_tol=1e-12):
        kappa = 1.0 if math.isclose(observed, 1.0, abs_tol=1e-12) else 0.0
    else:
        kappa = (observed - expected) / (1.0 - expected)

    kappa_rounded = round(kappa, 4)
    return AgreementResult(
        kappa=kappa_rounded,
        observed_agreement=round(observed, 4),
        expected_agreement=round(expected, 4),
        sample_size=n,
        interpretation=_interpret_kappa(kappa_rounded),
    )


def pearson_correlation(x: Sequence[float], y: Sequence[float]) -> float:
    """Compute Pearson product-moment correlation coefficient r."""
    validate_numeric_pairs(x, y)
    n = len(x)
    mean_x = sum(x) / n
    mean_y = sum(y) / n

    dx = [v - mean_x for v in x]
    dy = [v - mean_y for v in y]
    denom_x = math.sqrt(sum(v * v for v in dx))
    denom_y = math.sqrt(sum(v * v for v in dy))
    if math.isclose(denom_x, 0.0, abs_tol=1e-12) or math.isclose(denom_y, 0.0, abs_tol=1e-12):
        return 0.0

    r = sum(a * b for a, b in zip(dx, dy)) / (denom_x * denom_y)
    return round(max(-1.0, min(1.0, r)), 4)


def _average_ranks(values: Sequence[float]) -> list[float]:
    """Assign 1-based average ranks with tie handling."""
    indexed = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for idx in range(i, j + 1):
            ranks[indexed[idx][0]] = avg_rank
        i = j + 1
    return ranks


def spearman_correlation(x: Sequence[float], y: Sequence[float]) -> float:
    """Compute Spearman rank correlation coefficient rho with average-rank tie handling."""
    validate_numeric_pairs(x, y)
    return pearson_correlation(_average_ranks(x), _average_ranks(y))


def compute_correlation(x: Sequence[float], y: Sequence[float]) -> CorrelationResult:
    """Compute both Pearson r and Spearman rho for paired continuous scores."""
    validate_numeric_pairs(x, y)
    return CorrelationResult(
        pearson_r=pearson_correlation(x, y),
        spearman_rho=spearman_correlation(x, y),
        sample_size=len(x),
    )


def wilson_confidence_interval(
    successes: int,
    total: int,
    z: float = 1.96,
) -> ConfidenceInterval:
    """Compute the Wilson score interval for a binomial proportion."""
    if isinstance(successes, bool) or isinstance(total, bool):
        raise TypeError("successes and total must be integers, not booleans.")
    if total <= 0:
        raise ValueError("total must be a positive integer.")
    if successes < 0 or successes > total:
        raise ValueError("successes must be between 0 and total.")
    if z <= 0:
        raise ValueError("z must be positive.")

    p = successes / total
    z2 = z * z
    denom = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denom
    half_width = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * total)) / total)) / denom

    return ConfidenceInterval(
        proportion=round(p, 4),
        lower=round(max(0.0, center - half_width), 4),
        upper=round(min(1.0, center + half_width), 4),
        successes=successes,
        total=total,
        z_score=z,
    )


def precision_at_k(recommended: Sequence[Any], relevant: Sequence[Any], k: int) -> float:
    """Compute Precision@K for a top-K recommendation list."""
    validate_ranking_input(recommended, relevant, k)
    top_k = recommended[:k]
    relevant_set = set(relevant)
    hits = sum(1 for item in top_k if item in relevant_set)
    return round(hits / k, 4)


def ndcg_at_k(recommended: Sequence[Any], relevant: Sequence[Any], k: int) -> float:
    """Compute Normalized Discounted Cumulative Gain (NDCG@K) with binary relevance."""
    validate_ranking_input(recommended, relevant, k)
    relevant_set = set(relevant)
    if not relevant_set:
        return 0.0

    top_k = recommended[:k]
    dcg = sum(
        1.0 / math.log2(rank + 1)
        for rank, item in enumerate(top_k, start=1)
        if item in relevant_set
    )
    ideal_hits = min(len(relevant_set), k)
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    if math.isclose(idcg, 0.0, abs_tol=1e-12):
        return 0.0
    return round(dcg / idcg, 4)


def evaluate_ranking(
    recommended: Sequence[Any],
    relevant: Sequence[Any],
    k: int,
) -> RankingMetrics:
    """Compute Precision@K, NDCG@K, and hit counts in one call."""
    validate_ranking_input(recommended, relevant, k)
    relevant_set = set(relevant)
    hits = sum(1 for item in recommended[:k] if item in relevant_set)
    return RankingMetrics(
        k=k,
        precision_at_k=precision_at_k(recommended, relevant, k),
        ndcg_at_k=ndcg_at_k(recommended, relevant, k),
        hits=hits,
        relevant_total=len(relevant_set),
    )
