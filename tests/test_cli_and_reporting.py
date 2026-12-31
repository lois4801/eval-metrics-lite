import json

from eval_metrics_lite.cli import main
from eval_metrics_lite.reporting import (
    evaluate_judge_alignment,
    format_report_json,
    format_report_markdown,
)
from eval_metrics_lite.schemas import QualityGateThresholds


def _sample_payload():
    return {
        "suite_name": "gold-set-40",
        "human_labels": ["pass"] * 19 + ["fail"] * 1 + ["pass"] * 1 + ["fail"] * 19,
        "judge_labels": ["pass"] * 19 + ["pass"] * 1 + ["fail"] * 1 + ["fail"] * 19,
        "human_scores": [0.92, 0.88, 0.95, 0.30, 0.25, 0.91, 0.85, 0.20, 0.18, 0.90],
        "judge_scores": [0.90, 0.86, 0.94, 0.35, 0.22, 0.89, 0.84, 0.24, 0.19, 0.91],
    }


def test_evaluate_judge_alignment_pass_and_fail_gates():
    p = _sample_payload()
    passed = evaluate_judge_alignment(
        p["suite_name"], p["human_labels"], p["judge_labels"], p["human_scores"], p["judge_scores"]
    )
    assert passed.passed_gate is True
    assert passed.gate_failures == ()
    assert "PASS" in format_report_markdown(passed)
    parsed = json.loads(format_report_json(passed))
    assert parsed["passed_gate"] is True

    strict = evaluate_judge_alignment(
        "strict-gate",
        p["human_labels"],
        p["judge_labels"],
        p["human_scores"],
        p["judge_scores"],
        thresholds=QualityGateThresholds(min_kappa=0.99, min_pearson=0.999, min_pass_agreement=0.99),
    )
    assert strict.passed_gate is False
    assert len(strict.gate_failures) == 3
    assert "FAIL" in format_report_markdown(strict)


def test_cli_json_and_markdown_exit_codes(tmp_path, capsys):
    in_file = tmp_path / "eval.json"
    in_file.write_text(json.dumps(_sample_payload()), encoding="utf-8")

    rc_pass = main(["--input", str(in_file), "--format", "json"])
    assert rc_pass == 0
    out_json = json.loads(capsys.readouterr().out)
    assert out_json["suite_name"] == "gold-set-40"

    rc_fail = main(["--input", str(in_file), "--format", "markdown", "--min-kappa", "0.99"])
    assert rc_fail == 2
    out_md = capsys.readouterr().out
    assert "Gate Failures" in out_md
