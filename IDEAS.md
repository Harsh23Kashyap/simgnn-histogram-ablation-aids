# Ideas

## Candidates
1. Seed-replicated ablation: does the Strategy 2 histogram lower test mse beyond seed variation, with a bootstrap over query graphs?
2. Edge-label input: add bond valence (present in the GXL files) as an edge feature and see whether mse falls on labelled-edge GED.
3. Skew-aware sampling: oversample small-GED training pairs to raise p@10, which the paper names as weak.
4. Differentiable histogram (soft binning) so Strategy 2 also trains the embeddings.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the SimGNN paper itself, whose Table 3 ablation (AttLearnableGC against SimGNN) is a single-run version of candidate 1.

## Chosen hypothesis
Candidate 1. Mechanism: the histogram feeds 16 extra summary features of node-level similarity to the head while its gradient is cut, so any gain must come from the head using those features, not from better embeddings. If the features carry information that the pooled embeddings lose, full minus s1 mse has a 95% interval entirely below minus 0.15 x 10^-3 across 3 seeds. If the pooled NTN output already carries it, the interval sits inside plus or minus 0.15 x 10^-3. Mechanism check: the trained head's first-layer weight norm on the 16 histogram inputs against the 16 NTN inputs; a gain with near-zero histogram weights would contradict the mechanism. Outcomes are told apart by the interval position (below zero, inside the margin, or neither).
