# Protocol: does the SimGNN histogram beat Strategy 1 alone beyond seed noise?

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `prt seal`. Nothing below has been executed except the development probe in `results/dev/` (24 validation-split pairs, see results/exposure-ledger.md).

## Question
On AIDS graphs of 10 nodes or fewer, does adding the Strategy 2 pairwise-similarity histogram to the Strategy 1 attention model (SimGNN against AttLearnableGC, arXiv 1808.05689v4 Table 3) lower test mse by more than seed and pair sampling noise?

## Hypothesis
The detached histogram gives the head 16 features of node-level similarity that the pooled embeddings lose, so full minus s1 test mse is below zero. The alternative is a tie inside plus or minus 0.15 x 10^-3.

## Data
IAM AIDS graphs from the authors' public `AIDS_old.zip` (sha256 2aedfb4d39c0d61d86b882f15623518c55e044b4a09171c3bfd081e052e2bcc0), filtered to the 779 graphs with 1 to 10 nodes, sorted by file name. Nodes one-hot over the observed atom symbols; edge labels dropped. Labels: exact unit-cost GED by networkx `graph_edit_distance` with node symbol match, 60 s timeout per pair; similarity exp(-GED / mean node count).

## Evaluation cohort
Fixed now in `scripts/make_labels.py` (seed 0): graph split 60/20/20 by `split_graphs`; 1500 training pairs, 200 validation pairs (validation graph with training graph), and 1000 test pairs (100 test query graphs x 10 training graphs each). Pairs that hit the timeout are dropped and counted. The development slice used before the seal was 24 validation-validation pairs, not part of the cohort's test rows.

## Methods
`src/model.py`: 3 GCN layers (64, 32, 16), attention pooling, NTN with 16 slices, head 16 to 8 to 4 to 1 with sigmoid output. Modes: `full` (NTN plus 16-bin histogram of sigmoid(U1 U2^T), smaller graph zero-padded), `s1` (NTN only), `mean` (mean pooling, NTN only). Adam lr 0.001, batch 128 pairs, 2000 iterations, best validation mse checked every 100 iterations. Seeds 0, 1, 2, one process per seed, one thread each.

## Control
`s1` (AttLearnableGC) is the primary control: same embeddings, pooling, NTN, optimiser, pairs and seeds; it lacks only the histogram. `mean` (SimpleMean) is the ordering check.

## Primary endpoint
Test mse of `full` minus `s1`, averaged over the 3 seeds, in units of 10^-3. Numerical target from the paper: minus 0.151.

## Analysis plan
- Independent unit: the test query graph (100); each query's 10 pairs are a cluster. Per query, mean over its pairs and seeds of the squared-error difference; 2000-rep bootstrap over queries (`scripts/analyze.py`), 95% percentile interval.
- Equivalence margin for a tie: plus or minus 0.15 x 10^-3.
- Minimum detectable effect and size (authored diagnostic from the development probe): similarity sd 0.109 over 24 pairs; assuming a per-pair squared-error-difference sd near 1 x 10^-3 (the scale of the reported mse) and an intra-query correlation of 0.3, the per-query sd is about 0.61 x 10^-3 and the 95% half-width over 100 queries about 0.12 x 10^-3, which clears the 0.15 margin. With 60 queries the half-width would be about 0.155, which does not, so the cohort was raised to 100 queries before the seal.
- Discordant-pair floor: at least 30 of 100 queries must have a nonzero per-query difference, else inconclusive.
- Decision: interval entirely below minus 0.15: gain holds. Entirely inside plus or minus 0.15: tie. Entirely above 0.15: histogram hurts. Anything else: inconclusive.
- Mechanism check: Frobenius norm of the `full` head first-layer weights on the 16 histogram inputs against the 16 NTN inputs (progress.jsonl). A gain with a histogram norm under 10% of the NTN norm contradicts the stated mechanism and is reported as such.

## Secondary measures
Per-seed test mse of all three modes; full minus mean interval; Spearman rho per query averaged over queries. Reported, not used for the decision.

## Costs
From the development probe: about 30 min wall for labels on 12 workers, about 21 min wall for training (3 parallel seed processes), under 1 min for analysis. All through `prt heavy`.

## Rerun tolerance
A clean rerun of train_eval and analyze on the same labels must give per-seed mse within 5% relative and the same decision category. GED labels are deterministic and are compared exactly.

## Failure handling
More than 10% of cohort pairs timing out, or SimpleMean not worse than both attention models in at least 2 of 3 seeds: stop, keep logs, write AMENDMENT-1.md and use a new run directory. Runners refuse to start if the seal check fails and refuse to overwrite a run directory.

## Validation scope
Tests in `tests/test_core.py` check GED on toy graphs, the similarity formula, split disjointness, model output range and head width per mode, histogram normalisation, the seal and overwrite refusals, and the bootstrap sign. They do not check agreement with the original TensorFlow code, which is not used.

## Unrun
- Labels: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && environment/.venv/bin/python scripts/make_labels.py labels-v1 --workers 12"`
- Training, one per seed S in 0 1 2: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && environment/.venv/bin/python scripts/train_eval.py labels-v1 train-v1-s0 --seeds 0 & environment/.venv/bin/python scripts/train_eval.py labels-v1 train-v1-s1 --seeds 1 & environment/.venv/bin/python scripts/train_eval.py labels-v1 train-v1-s2 --seeds 2 & wait"`
- Analysis: `cd . && environment/.venv/bin/python scripts/analyze.py analysis-v1 train-v1-s0 train-v1-s1 train-v1-s2`
- The baseline fidelity check (BASELINE_FIDELITY.md Verdict) and the extension are not run.
