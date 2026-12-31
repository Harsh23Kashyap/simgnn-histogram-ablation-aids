# SimGNN histogram ablation on IAM AIDS

[Study website](https://harsh23kashyap.github.io/simgnn-histogram-ablation-aids/)

A local reimplementation of SimGNN (Bai et al., WSDM 2019, arXiv 1808.05689) that asks one question: on AIDS graphs, how much does the pairwise node histogram lower test mse compared with the same model without it (the paper's AttLearnableGC)?

## Finding

Inconclusive. The planned endpoint, full SimGNN test mse minus the no-histogram model's test mse over 3 seeds, was not computed. The sealed protocol required a control check first: SimpleMean (the paper's weakest variant) had to have higher validation mse than both attention models in at least 2 of 3 seeds. It did so in 1 of 3 seeds, so the run stopped before any test number was read.

Validation mse, x 10^-3, on 193 validation pairs:

| Seed | full (SimGNN) | s1 (no histogram) | mean (SimpleMean) |
|---|---|---|---|
| 0 | 14.47 | 5.98 | 8.62 |
| 1 | 4.34 | 5.17 | 7.04 |
| 2 | 5.09 | 14.53 | 8.66 |

Two of six attention runs sit near 14.5, 2.4 to 3.3 times the other four. The cause was not diagnosed. The paper reports AIDS test mse of 1.189 x 10^-3 for SimGNN, 1.340 x 10^-3 for AttLearnableGC and 3.115 x 10^-3 for SimpleMean, one run each.

## What was reproduced, extended and measured

- Reproduced: SimGNN, AttLearnableGC and SimpleMean, written fresh in PyTorch on PyTorch Geometric. The original TensorFlow code has no license and was not used.
- Data: the authors' GED pickle returned HTTP 404, so the IAM AIDS graphs (`AIDS_old.zip`) were used with exact GED computed locally. 2700 pairs were sampled from 779 graphs with 10 nodes or fewer; 73 of 2700 (2.7%) hit the 60 s timeout and were dropped.
- Extended: the histogram ablation over 3 seeds with a sealed protocol (`PROTOCOL.md`, `results/freeze.json`).
- Checked: a separately written validator passed 43 of 43 checks and rejected 6 of 6 planted corruptions. A clean rerun matched in 9 of 9 seed and mode runs, with 8775 of 8775 test prediction rows identical.
- The site in `website/` lets a reader compare validation pairs and their molecules, GED and similarity, and shows the 9 validation mse runs. It shows no test predictions.

## Run it

    cd environment && uv sync && cd ..
    environment/.venv/bin/python -m pytest -q tests
    environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/validation.json"
    cd website && npm ci && npm run build && npm run check && npm run preview

The validator and training need `AIDS_old.zip` (sha256 in `environment/README.md`) under `cache/datasets/simgnn-aids-old/` two levels above this folder. Training commands for each seed are in `PROTOCOL.md` and `HANDOFF.md`.

## Evidence labels

Each claim in `CLAIMS.md` carries one label: `actual local execution`, `separately implemented local validation`, `clean rerun`, `proposed` or `unrun`.

## Limits

- 779 graphs instead of 700, our own 60/20/20 split, 1500/200/1000 sampled pairs instead of all pairs, GED with edge labels ignored, and 2000 training iterations instead of 10000. The ordering failure may come from any of these, most plausibly the shorter training. These numbers say nothing about the paper's own result.
- Training pairs are drawn with replacement; 10 of 1500 repeat.
- Retraining with 10000 iterations is unrun and would be exploratory, since it was chosen after seeing validation results.

## Licenses and credits

Our code is MIT (`LICENSE`). PyTorch Geometric is MIT. The IAM AIDS graphs are free for non-commercial research; cite K. Riesen and H. Bunke, SSPR 2008. See `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors or UCLA.
