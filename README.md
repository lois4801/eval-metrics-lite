<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="eval-metrics-lite — statistical AI evaluation and ranking metrics" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/eval-metrics-lite/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/eval-metrics-lite/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-4338CA?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-0F766E?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live App](https://img.shields.io/badge/Live%20App-Trueline%20AI-0F766E?style=flat-square)](https://trueline.lodeeka.com)

<p>A lightweight, zero-dependency Python package for <strong>statistical Artificial Intelligence (AI) evaluation and ranking metrics</strong>, built for deterministic Continuous Integration (CI) release gates.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** open [Pull Requests](https://github.com/lois4801/eval-metrics-lite/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) is green, then open [Trueline AI](https://trueline.lodeeka.com) to see the same evaluation ideas in the live app.

## 1. What This Repository Is For (Plain English)

When teams ship Large Language Model (LLM) judges or Machine Learning (ML) recommendation models, a single "looks good to me" spot check is not enough. You need repeatable statistical math to answer two practical questions before every release:

1. **Does our automated AI judge agree with real human reviewers?** Measured with **Cohen's Kappa** (chance-corrected agreement), **Pearson r** and **Spearman rho** (score correlation), and **95% Wilson Confidence Intervals (CI)**.
2. **Are our top recommendations actually placing the best items first?** Measured with **Precision@K** and **Normalized Discounted Cumulative Gain (NDCG@K)**.

`eval-metrics-lite` packages those exact formulas into a clean, auditable, zero-dependency Python library and Command-Line Interface (CLI) that returns exit code `0` when a release clears quality gates or `2` when a regression should block deployment.

---

## 2. Where It Is Applied in the Live Lodeeka Suite

> [!IMPORTANT]
> This public package is the generic statistical layer used with **Trueline AI** and **Locentra AI**. Private Lodeeka application source code is not included here.


While the core commercial **Lodeeka** applications remain private software, `eval-metrics-lite` extracts the generic statistical evaluation layer used across two live deployed microservices:

| Live Lodeeka App | Role in Ecosystem | How `eval-metrics-lite` Math Applies | Live URL |
| --- | --- | --- | --- |
| **Trueline AI** | Quality & Cost Inspector | Human-baseline judge calibration (`40`-case gold set: Cohen's Kappa `0.7954`, judge-vs-human Pearson `0.966`, `95%` pass/fail agreement). | [trueline.lodeeka.com](https://trueline.lodeeka.com) |
| **Locentra AI** | The Business Brain | Hybrid recommendation model benchmarking (Precision@3 `0.3423` & NDCG@3 `0.7077` vs popularity baseline `0.2523` / `0.4127`). | [locentra.lodeeka.com](https://locentra.lodeeka.com) |
| **Jay Lois Portfolio Hub** | Live Engineering Showcase | Full architecture, role matrix, and verified accomplishments across the Lodeeka suite. | [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com) |

---

## 3. Animated Visual Walkthrough

### End-to-End Evaluation Workflow

![End-to-End Statistical Evaluation Pipeline](assets/workflow-process.gif)

**What you are seeing:** Paired human gold-set labels, automated judge scores, or Top-K ranked recommendations enter `schemas.py` for strict input validation (rejecting length mismatches, duplicate IDs, and boolean-as-integer bugs). Validated data flows into `metrics.py` (pure Python standard-library math) and then into `reporting.py`, which applies configurable release-gate thresholds and feeds verified audit verdicts into **Trueline AI** and **Locentra AI**.

### Release Quality Gate Decision Tree

![Deterministic Release-Gate Branching Logic](assets/decision-tree.gif)

**What you are seeing:** Every evaluation suite run passes through deterministic threshold gates before shipping. First, **Cohen's Kappa** must meet or exceed the minimum inter-rater agreement threshold (default `0.70`, "Substantial" agreement). Next, **Pearson r** must confirm continuous judge scores track human rubric ratings (default `>= 0.85`). Any failure immediately blocks deployment with exit code `2` and logs the exact failing metric; passing all gates returns exit code `0` and emits a structured Markdown/JSON Pull Request (PR) audit artifact.

### Modular Architecture & Integration Boundary

![Layered Package Design and Lodeeka Integration Boundary](assets/architecture-flow.gif)

**What you are seeing:** The open-source repository is structured into three cleanly decoupled layers (`schemas.py` -> `metrics.py` -> `reporting.py & cli.py`), each shipped in its own scoped Pull Request and verified by a GitHub Actions CI matrix across Python 3.11 and 3.12. A strict zero-private-Intellectual-Property (IP) boundary separates this generic math library from private commercial logic inside **Trueline AI** and **Locentra AI**.

---

## 4. Quickstart & Runnable Example

```bash
git clone https://github.com/lois4801/eval-metrics-lite.git
cd eval-metrics-lite
pip install -e ".[dev]"
pytest -v
```

```python
from eval_metrics_lite import (
    evaluate_judge_alignment,
    evaluate_ranking,
    format_report_markdown,
)

report = evaluate_judge_alignment(
    suite_name="trueline-gold-set",
    human_labels=["pass", "pass", "fail", "fail", "pass", "fail"],
    judge_labels=["pass", "pass", "fail", "fail", "pass", "fail"],
    human_scores=[0.94, 0.89, 0.22, 0.18, 0.91, 0.25],
    judge_scores=[0.92, 0.87, 0.25, 0.19, 0.90, 0.24],
)
print(format_report_markdown(report))

ranking = evaluate_ranking(recommended=["lead_a", "lead_b", "lead_c"], relevant=["lead_a", "lead_c"], k=3)
print(f"Precision@3={ranking.precision_at_k}, NDCG@3={ranking.ndcg_at_k}")
```

<details>
<summary><strong>Sample JSON release-gate report</strong></summary>

Generated locally from the six-case example in the quickstart, using the library's JSON formatter.

```json
{
  "suite_name": "trueline-gold-set",
  "agreement": {
    "kappa": 1.0,
    "observed_agreement": 1.0,
    "expected_agreement": 0.5,
    "sample_size": 6,
    "interpretation": "Almost Perfect"
  },
  "correlation": {
    "pearson_r": 0.9994,
    "spearman_rho": 0.9429,
    "sample_size": 6
  },
  "pass_rate_ci": {
    "proportion": 1.0,
    "lower": 0.6097,
    "upper": 1.0,
    "successes": 6,
    "total": 6,
    "z_score": 1.96
  },
  "passed_gate": true,
  "gate_failures": []
}
```

A six-case sample can still produce a wide Wilson interval (`0.6097` to `1.0`). The report shows that uncertainty instead of hiding it.

</details>

---

## 5. Logical Pull Request (PR) Breakdown & Quality Gates

This repository was intentionally built through **small, single-responsibility, independently reviewable Pull Requests** rather than a single monolithic commit:

| PR | Branch | Scope | Why Scoped Separately | Link |
| --- | --- | --- | --- | --- |
| **PR #1** | `feat/core-schemas` | Frozen result dataclasses, threshold bounds & defensive input validators + unit tests | Lets reviewers audit data contracts and edge-case failure boundaries before numerical formulas. | [View PR #1](https://github.com/lois4801/eval-metrics-lite/pull/1) |
| **PR #2** | `feat/core-engine` | Pure-Python Cohen's Kappa, Pearson/Spearman correlation, Wilson CI, Precision@K & NDCG@K + edge-case tests | Keeps mathematical formulas isolated for line-by-line peer review with zero CLI noise. | [View PR #2](https://github.com/lois4801/eval-metrics-lite/pull/2) |
| **PR #3** | `feat/cli-and-reporting` | Release-gate runner, JSON/Markdown formatters & CI CLI (`exit 0` / `exit 2`) + integration tests | Separates I/O and release-gate policy from stateless mathematical primitives. | [View PR #3](https://github.com/lois4801/eval-metrics-lite/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Studio-grade animated workflow, decision-tree, and architecture GIFs + executive walkthrough | Keeps binary documentation assets cleanly decoupled from runtime code diffs. | [View PR #4](https://github.com/lois4801/eval-metrics-lite/pull/4) |
| **PR #5** | `docs/animated-hero-and-visual-polish` | Self-hosted animated hero banners, Dark/Light switching, GitHub alerts, collapsible sample output, and design tradeoffs | Keeps visual documentation separate from runtime code. | [View PR #5](https://github.com/lois4801/eval-metrics-lite/pull/5) |

---

## 6. Design Decisions, Tradeoffs & Known Limitations

- **Zero runtime dependencies.** The formulas use only the Python standard library, so Continuous Integration (CI) results stay identical across machines and there are no binary wheel surprises. The tradeoff is that very large score arrays are slower than a NumPy implementation.
- **Schemas ship before formulas.** Input validation rejects length mismatches, duplicate identifiers, and boolean-as-integer values before any metric runs. That makes failures explicit, at the cost of a stricter input contract.
- **Release gates are exit codes, not a hosted dashboard.** Exit code `0` means the suite cleared its thresholds and exit code `2` means a regression should block the release. Teams that want charts can consume the JSON report themselves.
- **Small samples stay honest.** Wilson 95% Confidence Intervals widen when the sample is small. The library reports that width; it does not claim statistical power the sample does not have.
- **Known limitation.** This package does not call a language model, detect dataset drift, or store evaluation history. Those concerns stay in the live Trueline AI service.

---

Built by **Jay Lois** · [Portfolio Hub](https://engrjaylois.lodeeka.com) · MIT License
