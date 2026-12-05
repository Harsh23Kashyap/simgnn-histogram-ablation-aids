# Gap analysis: SimGNN (arXiv 1808.05689v4)

## Demonstrated
On AIDS (700 molecule graphs of 10 nodes or fewer, exact GED by A*, 60/20/20 graph split), SimGNN with both pair strategies reaches test mse 1.189 x 10^-3 against 1.340 x 10^-3 for Strategy 1 alone (AttLearnableGC) and 3.115 x 10^-3 for mean pooling (SimpleMean), Table 3. Each method is one training run; the paper gives no seeds, variance or intervals. Edge labels are ignored.

## Reproducible here
Partly. The ground-truth GED pickle used by the paper and by PyG `GEDDataset` returns HTTP 404 on 2026-12-01 (both Google Drive file ids tried), and the authors' result folder also returns 404. The authors' public dataset folder still serves `AIDS_old.zip`, the IAM AIDS set of 2000 GXL graphs, of which 779 have 10 nodes or fewer. Exact GED for those can be computed locally with networkx: 24 development pairs took a mean of 8.0 CPU seconds each, 0 of 24 timed out at 60 s. So the comparison can be rebuilt on locally labelled pairs, not on the paper's exact pairs.

## Weakness
The headline gain of Strategy 2 over Strategy 1 is 0.151 x 10^-3 mse from one run per model. Nothing in the paper shows that this gap is larger than seed-to-seed variation. The histogram is computed from detached similarities, so it changes the head's input but sends no gradient to the embeddings; whether that helps beyond noise is untested.

## Prior work
The paper's own ablation (AttLearnableGC against SimGNN) is the closest test and is single-run. A seed-replicated check of this ablation was not searched for at quick depth.

## Outcomes
- Useful: the full-minus-s1 mse difference has a 95% interval entirely below minus 0.15 x 10^-3 (gain holds) or entirely inside plus or minus 0.15 x 10^-3 (a tie, the gain is within noise).
- Tie: interval inside the equivalence margin.
- Failure of the design: interval wider than the margin on both sides, or SimpleMean not worse than both attention models (pipeline does not reproduce the basic ordering).
