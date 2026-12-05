# Exposure ledger

| Date | What was looked at | Split | Count |
|---|---|---|---|
| 2026-12-01 | Exact GED timing and values, similarity mean and sd | validation-split graphs (seed 0 split), development pairs | 24 pairs |
| 2026-12-01 | Training step timing with constant 0.5 targets (no labels) | training-split graphs | 10 batches of 128 |

No test-split graph or label has been seen.
| 2026-12-02 | Validation mse per seed and mode (best checkpoint) | validation pairs | 193 pairs x 9 runs |
| 2026-12-02 | Test predictions written to disk by train_eval.py; no test mse or difference read | test pairs | 975 pairs x 9 runs |
