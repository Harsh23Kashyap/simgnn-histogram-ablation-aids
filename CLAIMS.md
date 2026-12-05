# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are package paths; display values are in claims.json.

- C1 (actual local execution): The planned endpoint, full SimGNN test mse minus the no-histogram model's test mse over 3 seeds, was not computed, so the result is inconclusive. Evidence: `results/extension-run.json#/primary_result`, `results/extension-run.json#/stop_reason`.
- C2 (actual local execution): The sealed ordering check needed SimpleMean to have higher validation mse than both attention models in at least 2 of 3 seeds; it did so in 1 of 3, so the run stopped before any test number was read. Evidence: `results/extension-run.json#/stop_reason`, `results/rerun.json#/decision_category`.
- C3 (actual local execution): Validation mse x 10^-3 on 193 pairs: seed 0 full 14.47, s1 5.98, mean 8.62; seed 1 full 4.34, s1 5.17, mean 7.04; seed 2 full 5.09, s1 14.53, mean 8.66. Evidence: `results/rerun.json#/per_seed`, `AMENDMENT-1.md`.
- C4 (actual local execution): Two of six attention runs sit near 14.5 x 10^-3, 2.4 to 3.3 times the other four; the cause was not diagnosed. Evidence: `AMENDMENT-1.md`.
- C5 (actual local execution): 73 of 2700 sampled pairs (2.7%) hit the 60 s exact GED timeout and were dropped, from 779 IAM AIDS graphs with 10 nodes or fewer. Evidence: `results/labels-v1/labels-summary.json`, `results/extension-validation.json#/checks`.
- C6 (separately implemented local validation): A separately written validator passed 43 of 43 checks and rejected 6 of 6 planted corruptions. Evidence: `results/extension-validation.json`.
- C7 (clean rerun): A clean rerun matched: validation mse identical in 9 of 9 seed and mode runs, the same stop decision, and 8775 of 8775 test prediction rows identical. Evidence: `results/rerun.json#/matched`, `results/rerun.json#/identical_prediction_rows`.
- C8 (proposed): The paper reports AIDS test mse of 1.189 x 10^-3 for SimGNN, 1.340 x 10^-3 for AttLearnableGC and 3.115 x 10^-3 for SimpleMean, one run each. Evidence: `BASELINE_FIDELITY.md`, `SOURCES.md`.
- C9 (actual local execution): Our setup differs from the paper: 779 graphs instead of 700, sampled 1500/200/1000 pairs instead of all pairs, locally computed GED with edge labels ignored, and 2000 training iterations instead of 10000. Evidence: `PROTOCOL.md`, `BASELINE_FIDELITY.md`.
- C10 (unrun): Retraining with the paper's 10000 iterations (about 100 min) is unrun and would be exploratory, since it was chosen after seeing validation results. Evidence: `AMENDMENT-1.md`.
