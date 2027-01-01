import json
import pytest

from eval_metrics_lite.cli import main as cli_main
from eval_metrics_lite.metrics import (
    cohens_kappa,
    compute_correlation,
    pearson_correlation,
    precision_at_k,
    spearman_correlation,
    wilson_confidence_interval,
)
from eval_metrics_lite.reporting import (
    evaluate_judge_alignment,
    format_report_json,
    format_report_markdown,
)


def test_cohens_kappa_perfect_agreement():
    res = cohens_kappa(["yes", "no", "yes", "no"], ["yes", "no", "yes", "no"])
    assert res.kappa == pytest.approx(1.0)


def test_cohens_kappa_mismatched_lengths_raises():
    with pytest.raises(ValueError):
        cohens_kappa(["a", "b"], ["a"])


def test_pearson_and_spearman_perfect_negative_correlation():
    x = [1.0, 2.0, 3.0, 4.0, 5.0]
    y = [10.0, 8.0, 6.0, 4.0, 2.0]
    assert pearson_correlation(x, y) == pytest.approx(-1.0)
    assert spearman_correlation(x, y) == pytest.approx(-1.0)


def test_compute_correlation_returns_both_metrics():
    c = compute_correlation([1.0, 2.0, 3.0, 4.0], [1.5, 2.1, 3.2, 3.9])
    assert c.pearson_r > 0.95
    assert c.spearman_rho == pytest.approx(1.0)


def test_wilson_ci_extreme_zero_and_all_successes():
    ci0 = wilson_confidence_interval(0, 50)
    assert ci0.lower == pytest.approx(0.0)
    assert 0.0 < ci0.upper < 0.15
    ci1 = wilson_confidence_interval(50, 50)
    assert ci1.upper == pytest.approx(1.0)
    assert 0.85 < ci1.lower < 1.0


def test_precision_at_k_edge_cases():
    assert precision_at_k(["a", "b", "c"], ["a", "c"], k=3) == pytest.approx(0.6667, abs=1e-4)
    assert precision_at_k(["x", "y"], ["a", "b"], k=2) == pytest.approx(0.0)
    assert precision_at_k(["a", "b"], ["a", "b"], k=2) == pytest.approx(1.0)


def test_evaluate_judge_alignment_json_and_markdown_export():
    report = evaluate_judge_alignment(
        suite_name="synthetic-eval",
        human_labels=["pass", "pass", "fail", "pass", "fail"],
        judge_labels=["pass", "pass", "fail", "pass", "fail"],
        human_scores=[0.9, 0.8, 0.2, 0.85, 0.15],
        judge_scores=[0.88, 0.79, 0.22, 0.84, 0.18],
    )
    j = json.loads(format_report_json(report))
    assert j["suite_name"] == "synthetic-eval"
    md = format_report_markdown(report)
    assert "synthetic-eval" in md


def test_cli_main_with_input_file(tmp_path, capsys):
    inp = tmp_path / "sample.json"
    inp.write_text(json.dumps({
        "suite_name": "cli-smoke",
        "human_labels": ["yes", "no", "yes", "no"],
        "judge_labels": ["yes", "no", "yes", "no"],
        "human_scores": [0.9, 0.1, 0.8, 0.2],
        "judge_scores": [0.85, 0.15, 0.82, 0.18],
    }), encoding="utf-8")
    rc = cli_main(["--input", str(inp), "--format", "json"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["suite_name"] == "cli-smoke"
