import pytest

from eval_metrics_lite.schemas import (
    AgreementResult,
    ConfidenceInterval,
    CorrelationResult,
    EvalSuiteReport,
    QualityGateThresholds,
    RankingMetrics,
    validate_numeric_pairs,
    validate_paired_labels,
    validate_ranking_input,
)


def test_paired_labels_validation_passes():
    validate_paired_labels(["pass", "fail"], ["pass", "pass"])


def test_paired_labels_validation_rejects_empty_and_mismatch():
    with pytest.raises(ValueError, match="empty"):
        validate_paired_labels([], [])
    with pytest.raises(ValueError, match="identical lengths"):
        validate_paired_labels(["pass"], ["pass", "fail"])


def test_numeric_pairs_validation_rejects_short_mismatch_and_bools():
    with pytest.raises(ValueError, match="At least 2"):
        validate_numeric_pairs([1.0], [1.0])
    with pytest.raises(ValueError, match="identical lengths"):
        validate_numeric_pairs([1.0, 2.0], [1.0, 2.0, 3.0])
    with pytest.raises(TypeError, match="Boolean"):
        validate_numeric_pairs([True, False], [1.0, 0.0])


def test_ranking_input_validation():
    validate_ranking_input(["a", "b", "c"], ["b"], k=3)
    with pytest.raises(ValueError, match="positive integer"):
        validate_ranking_input(["a"], ["a"], k=0)
    with pytest.raises(ValueError, match="duplicate"):
        validate_ranking_input(["a", "a"], ["a"], k=2)


def test_quality_gate_thresholds_bounds():
    t = QualityGateThresholds(min_kappa=0.75, min_pearson=0.90, min_pass_agreement=0.92)
    assert t.min_kappa == 0.75
    with pytest.raises(ValueError):
        QualityGateThresholds(min_kappa=1.5)
    with pytest.raises(ValueError):
        QualityGateThresholds(min_pass_agreement=-0.1)


def test_result_dataclasses_serialize_cleanly():
    ag = AgreementResult(0.8, 0.9, 0.5, 40, "Substantial")
    corr = CorrelationResult(0.95, 0.93, 40)
    ci = ConfidenceInterval(0.9, 0.77, 0.96, 36, 40)
    rm = RankingMetrics(3, 0.6667, 0.85, 2, 3)
    rep = EvalSuiteReport("gold-set", ag, corr, ci, True, ())
    assert rep.to_dict()["suite_name"] == "gold-set"
    assert rm.to_dict()["k"] == 3
