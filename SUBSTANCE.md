# Substance

## What an expert learns
On 779 IAM AIDS graphs with locally computed GED and 2000 training iterations, our SimGNN reimplementation did not reliably beat SimpleMean on validation mse (1 of 3 seeds), so the histogram ablation could not be tested and is inconclusive.

## Strongest objection
The failure may say more about our setup than about SimGNN: 2000 iterations is a fifth of the paper's 10000, the pairs are sampled rather than all pairs, and two of six attention runs (near 14.5 x 10^-3 validation mse) look like poor plateaus that longer training could fix. The cause was not diagnosed.

## Auditor verdict
Accept (2026-12-02). The study asks one clear question (does the histogram path help across seeds), sealed its stop rule before reading any test number, and kept the failure: the ordering check held in 1 of 3 seeds, so the primary endpoint is unrun and every public text calls the result inconclusive. A separate validator (43 of 43 checks, 6 of 6 corruptions rejected) and a clean rerun (9 of 9 runs, 8775 of 8775 rows identical) back the numbers. It is a thin result for an expert, so the email shares it as a note only and asks for nothing.
