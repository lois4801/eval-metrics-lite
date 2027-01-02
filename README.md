<div align="center">

<img src="assets/hero-banner.svg" alt="eval-metrics-lite — Crisp Porcelain & Cobalt Ultramarine" width="1000">

<br/>

[![CI](https://github.com/lois4801/eval-metrics-lite/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/eval-metrics-lite/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-F6F8FC?style=flat-square&labelColor=1D4ED8)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Eval Metrics Lite</strong> — Zero-dependency LLM-as-a-Judge calibration toolkit: Cohen's Kappa, Pearson & Spearman correlations, Wilson confidence intervals, and Precision@K.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Flow

<div align="center">
  <img src="assets/architecture-flow.gif" alt="eval-metrics-lite — Architecture Flow" width="940">
</div>

**What this visual shows and why it matters:** Shows human and LLM-judge labels entering the statistical calibration engine to compute Kappa, Pearson/Spearman correlation, and Wilson CIs before emitting a CI quality gate verdict.

### Visual 2: Decision Tree

<div align="center">
  <img src="assets/decision-tree.gif" alt="eval-metrics-lite — Decision Tree" width="940">
</div>

**What this visual shows and why it matters:** Decision tree for interpreting judge alignment thresholds—when to promote an evaluator, tighten rubrics, or collect more human labels.

### Visual 3: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="eval-metrics-lite — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** End-to-end CLI evaluation workflow from JSON eval dataset input to Markdown and JSON executive reports.

---

## 2. Why This Matters

Teams using LLM-as-a-Judge without statistical calibration risk shipping silent quality regressions based on noisy scores. This library gives AI teams exact inter-rater agreement (Cohen's Kappa), rank/linear correlation, Wilson score intervals for small sample sizes, and CI-ready JSON/Markdown alignment reports.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `metrics.py` | cohens_kappa, pearson_correlation, spearman_correlation, wilson_confidence_interval, precision_at_k | Pure-Python statistical evaluation primitives with strict input validation |
| `reporting.py` | evaluate_judge_alignment, format_report_json, format_report_markdown | Quality-gate evaluation and executive Markdown/JSON reporting |
| `schemas.py / cli.py` | EvalSuiteReport, QualityGateThresholds, eval-metrics-lite CLI | Typed evaluation schemas and CLI runner for CI quality gates |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
eval-metrics-lite --help
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **Precision, Recall, F1 & Latency Percentile Eval Engine** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Crisp Porcelain & Cobalt Ultramarine` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
