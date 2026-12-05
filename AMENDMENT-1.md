# Amendment 1: the sealed run stopped at the ordering check

Written 2026-12-02 after the sealed run `scripts/run_extension.py` stopped. Sealed files are unchanged (`prt check-seal` PASS). Nothing in this amendment has been run.

## What happened
- Labels (`results/labels-v1/`): 2700 cohort pairs, 2035 s wall on 12 workers. 73 of 2700 pairs (2.7%) hit the 60 s timeout and were dropped: 41 of 1500 train, 7 of 200 validation, 25 of 1000 test. This is under the 10% stop rule.
- Training (`results/train-v1-s0`, `-s1`, `-s2`): all 3 seed processes exited 0 after 1209 to 1224 s.
- Ordering check (PROTOCOL.md Failure handling, applied to validation mse as BASELINE_FIDELITY.md says): SimpleMean had higher validation mse than both attention models in 1 of 3 seeds. The rule needs 2 of 3, so the run stopped before `analyze.py`.

## Validation mse, x 10^-3 (best checkpoint, 193 validation pairs)

| Seed | full (SimGNN) | s1 (AttLearnableGC) | mean (SimpleMean) |
|---|---|---|---|
| 0 | 14.47 | 5.98 | 8.62 |
| 1 | 4.34 | 5.17 | 7.04 |
| 2 | 5.09 | 14.53 | 8.66 |

Two of the six attention runs (seed 0 full, seed 2 s1) sit near 14.5, which is 2.4 to 3.3 times the other four attention runs. The cause is not diagnosed. All six attention runs are also above the paper's test mse of 1.19 to 1.34 x 10^-3, though these are validation numbers on a different pair sample.

## Primary result
Not computed. Under the sealed protocol the run stops at this check, so the full minus s1 test mse (paper target minus 0.151 x 10^-3) has no value. Test predictions were written to each `predictions.jsonl` (975 test pairs x 3 modes per seed), but no test mse or difference was read or aggregated.

## Mechanism check (recorded, not used)
Histogram against NTN first-layer weight norm in `full`: 1.71 vs 1.56 (seed 0), 3.37 vs 1.80 (seed 1), 2.86 vs 2.04 (seed 2). The histogram norm is above 10% of the NTN norm in 3 of 3 seeds.

## Proposed correction (not run, needs Harsh's decision)
Any change here is chosen after seeing validation results, so a result from it is exploratory, not confirmatory.
- Option A: rerun training with the paper's 10000 iterations on the same labels, in new run directories, to test whether the 2000-iteration budget left two runs on a poor plateau. Estimated cost about 100 min wall for 3 parallel seeds (5 times the 20 min observed). Command: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && for s in 0 1 2; do environment/.venv/bin/python scripts/train_eval.py labels-v1 train-a1-s\$s --seeds \$s --iters 10000 & done; wait"`. These runs would not have receipts unless wrapped in a receipt driver like `scripts/run_extension.py`.
- Option B: report the stop as the result and do not run the analysis.
