import pytest

from eval_metrics_lite.metrics import (
    cohens_kappa,
    compute_correlation,
    evaluate_ranking,
    ndcg_at_k,
    pearson_correlation,
    precision_at_k,
    spearman_correlation,
    wilson_confidence_interval,
)


def test_cohens_kappa_perfect_and_substantial_agreement():
    perfect = cohens_kappa(["pass", "fail", "pass", "fail"], ["pass", "fail", "pass", "fail"])
    assert perfect.kappa == 1.0
    assert perfect.interpretation == "Almost Perfect"

    human = ["pass"] * 18 + ["fail"] * 2 + ["pass"] * 1 + ["fail"] * 19
    judge = ["pass"] * 18 + ["pass"] * 2 + ["fail"] * 1 + ["fail"] * 19
    res = cohens_kappa(human, judge)
    assert 0.80 < res.kappa < 0.90
    assert res.observed_agreement == 0.925


def test_cohens_kappa_single_class_degenerate_case():
    same = cohens_kappa(["pass", "pass", "pass"], ["pass", "pass", "pass"])
    assert same.kappa == 1.0


def test_pearson_and_spearman_correlations():
    x = [1.0, 2.0, 3.0, 4.0, 5.0]
    y = [2.0, 4.0, 6.0, 8.0, 10.0]
    assert pearson_correlation(x, y) == 1.0
    assert spearman_correlation(x, y) == 1.0

    # Constant vector returns 0.0 safely without ZeroDivisionError
    assert pearson_correlation([3.0, 3.0, 3.0], [1.0, 2.0, 3.0]) == 0.0

    # Monotonic non-linear relation with ties
    corr = compute_correlation([1, 2, 2, 10], [10, 20, 20, 1000])
    assert corr.spearman_rho == 1.0
    assert corr.pearson_r > 0.95


def test_wilson_confidence_interval_bounds():
    ci = wilson_confidence_interval(38, 40)
    assert ci.proportion == 0.95
    assert 0.83 < ci.lower < 0.84
    assert 0.98 < ci.upper < 0.99

    with pytest.raises(ValueError):
        wilson_confidence_interval(41, 40)
    with pytest.raises(ValueError):
        wilson_confidence_interval(0, 0)


def test_ranking_metrics_precision_and_ndcg():
    rec = ["item_a", "item_b", "item_c", "item_d"]
    rel = ["item_a", "item_c"]
    assert precision_at_k(rec, rel, k=3) == 0.6667
    assert ndcg_at_k(rec, rel, k=3) == 0.9197

    summary = evaluate_ranking(rec, rel, k=3)
    assert summary.hits == 2
    assert summary.relevant_total == 2

    # Empty relevant set returns 0.0 cleanly
    assert ndcg_at_k(rec, [], k=3) == 0.0
