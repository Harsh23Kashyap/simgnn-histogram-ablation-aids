# Baseline fidelity

Written 2026-12-01 before any baseline run.

## Reported
Table 3 (AIDS), arXiv 1808.05689v4 page 7: test mse x 10^-3 of 1.189 (SimGNN), 1.340 (AttLearnableGC), 3.115 (SimpleMean). Spearman 0.843, 0.825, 0.633. One run each.

## Ours
- Reimplementation in PyTorch on PyG GCNConv; the original TensorFlow code has no license and is not used.
- Data: 779 IAM AIDS graphs of 10 nodes or fewer instead of the paper's 700; our own 60/20/20 split (seed 0); GED labels computed locally with networkx exact search, unit costs, node symbols matched, edge labels ignored.
- Pairs: sampled pairs (1500 train, 200 validation, 1000 test as 100 query graphs x 10 training graphs) instead of all pairs.
- 2000 iterations instead of 10000; best model by validation mse checked every 100 iterations.
- No released outputs or checkpoints are reachable (the authors' result folder returns HTTP 404), so a released-output replay is not possible.

## Tolerance
Absolute mse values are not expected to match because the pairs and graph subset differ. The baseline passes if the ordering holds: SimpleMean mse is higher than both attention models in every seed, and SimGNN mse is within a factor of 2 of 1.189 x 10^-3 (0.59 to 2.38 x 10^-3).

## Verdict
Not reached: the baseline is unrun. The development-slice baseline needs labelled pairs, and the label job (about 30 min) did not fit the 20 minute stage box. Command to run it: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && environment/.venv/bin/python scripts/make_labels.py labels-v1"`, then train_eval on seed 0 and compare the validation mse ordering before reading any test row.

## Result (appended 2026-12-02)
Ordering fails on validation mse: SimpleMean was worse than both attention models in 1 of 3 seeds (the tolerance needs every seed). Validation mse of the SimGNN runs was 4.34 to 14.47 x 10^-3, all above the 0.59 to 2.38 band, though that band was set for test mse. Baseline not reached; details in AMENDMENT-1.md.
