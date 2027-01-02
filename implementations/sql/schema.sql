-- Precision, Recall, F1 & Latency Percentile Eval Engine — SQLite Schema & Synthetic Eval Seed (eval-metrics-lite)
CREATE TABLE IF NOT EXISTS eval_metric_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    eval_suite TEXT NOT NULL,
    f1_score REAL NOT NULL,
    p95_latency_ms REAL NOT NULL,
    null_rate REAL NOT NULL,
    gate_passed INTEGER NOT NULL CHECK (gate_passed IN (0, 1)),
    evaluated_at TEXT NOT NULL
);

INSERT INTO eval_metric_runs (eval_suite, f1_score, p95_latency_ms, null_rate, gate_passed, evaluated_at) VALUES
('suite-core-v1', 0.91, 118.5, 0.004, 1, '2027-01-01T13:00:00Z'),
('suite-edge-v1', 0.88, 165.0, 0.008, 1, '2027-01-01T13:05:00Z'),
('suite-stress-v1', 0.74, 340.2, 0.060, 0, '2027-01-01T13:10:00Z');
