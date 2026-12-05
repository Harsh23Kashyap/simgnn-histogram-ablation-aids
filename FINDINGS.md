# Findings: SimGNN histogram ablation on IAM AIDS

Paper: SimGNN, WSDM 2019, arXiv 1808.05689v4, Table 3 (AIDS).

## Primary result
Inconclusive. The planned endpoint was the test mse of full SimGNN minus the test mse of the same model without the pairwise node histogram (the paper's AttLearnableGC, our `s1`), over 3 seeds. It was never computed. The sealed protocol requires a sanity check before any test number is read: SimpleMean must have higher validation mse than both attention models in at least 2 of 3 seeds. It did so in 1 of 3 seeds, so the run stopped before the analysis. No test mse or difference was read or aggregated.

## Control and ordering check
Validation mse, x 10^-3, best checkpoint, 193 validation pairs (200 sampled, 7 dropped at the GED timeout):

| Seed | full (SimGNN) | s1 (no histogram) | mean (SimpleMean) |
|---|---|---|---|
| 0 | 14.47 | 5.98 | 8.62 |
| 1 | 4.34 | 5.17 | 7.04 |
| 2 | 5.09 | 14.53 | 8.66 |

Only seed 1 has SimpleMean worse than both attention models. In seeds 0 and 2 one attention run sits near 14.5, 2.4 to 3.3 times the other four attention runs. The cause was not diagnosed.

## What failed
- The baseline fidelity check. It required the ordering in every seed and SimGNN test mse within a factor of 2 of the paper's 1.189 x 10^-3. The ordering held in 1 of 3 seeds. All three SimGNN validation values (4.34 to 14.47 x 10^-3) are above the 0.59 to 2.38 band, though that band was set for test mse on the paper's pairs.
- The planned dataset. PyTorch Geometric's GEDDataset AIDS700nef link and the authors' GED pickle and result folders returned HTTP 404. We used the authors' public `AIDS_old.zip` instead and computed GED labels locally.

## What held
- Labels: 2700 sampled pairs from 779 IAM AIDS graphs with 10 nodes or fewer. 73 of 2700 pairs (2.7%) hit the 60 s exact GED timeout and were dropped, under the 10% stop rule.
- A separately written validator passed 43 of 43 checks, including split disjointness, similarity recomputation on all 975 kept test pairs, and exact GED recomputed for 15 of 15 pairs. It rejected 6 of 6 planted corruptions.
- A clean rerun of training matched: validation mse identical in 9 of 9 seed and mode runs, the same stop decision, and 8775 of 8775 test prediction rows identical.

## Limits
- This is a reimplementation in PyTorch on PyTorch Geometric. The original TensorFlow code has no license and was not used.
- The setup differs from the paper: 779 graphs instead of 700, our own 60/20/20 split, 1500/200/1000 sampled pairs instead of all pairs, locally computed GED with edge labels ignored, and 2000 training iterations instead of 10000. The ordering failure may come from any of these, most plausibly the shorter training. Our numbers say nothing about the paper's own result.
- Training pairs are drawn with replacement; 10 of 1500 repeat. The protocol does not forbid this.

## Unrun
- The analysis: `environment/.venv/bin/python scripts/analyze.py analysis-v1 train-v1-s0 train-v1-s1 train-v1-s2`, blocked by the sealed stop rule.
- Amendment 1, option A: retrain with the paper's 10000 iterations on the same labels, about 100 min: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && for s in 0 1 2; do environment/.venv/bin/python scripts/train_eval.py labels-v1 train-a1-s\$s --seeds \$s --iters 10000 & done; wait"`. It was chosen after seeing validation results, so any result from it would be exploratory.
- Label regeneration in the rerun, about 34 min: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && environment/.venv/bin/python -B scripts/make_labels.py labels-rerun --workers 12"`.
