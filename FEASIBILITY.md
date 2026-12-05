# Feasibility

Machine: Apple laptop, 14 CPU cores, 48 GB RAM, no GPU used. Checked 2026-12-01.

## Install commands used
`uv lock` and `uv sync` in `environment/` (20 s with the shared wheel cache). Lockfile: `environment/uv.lock`. Tests: `pytest -q tests` 10 of 10 pass.

## Inputs
- `AIDS_old.zip`, sha256 2aedfb4d39c0d61d86b882f15623518c55e044b4a09171c3bfd081e052e2bcc0, 2003 files extracted (2000 GXL graphs). 779 graphs have 10 nodes or fewer, 31 distinct atom symbols. The paper reports 700 graphs and 29 labels, so its filtered subset is not identical to this one.
- PyG `GEDDataset('AIDS700nef')`: failed, HTTP 404 on both Google Drive ids (graphs and GED pickle). Authors' pickle and result folders: HTTP 404.

## Preflight (results/dev/dev_probe.json, actual local execution, development slice of 24 validation-split pairs)
- Exact GED: 24 of 24 finished under the 60 s timeout; CPU seconds per pair from 0.35 to 35.18, mean 8.0; 61.7 s wall on 12 workers. Mean GED 9.54.
- Similarity exp(-nGED): mean 0.357, sd 0.109 over 24 pairs.
- Training step, batch 128, one thread: 0.214 s.

## Cost of the sealed plan (estimate from the preflight, unrun)
- Labels: 2700 pairs x 8.0 CPU s / 12 workers, about 30 min wall.
- Training: 3 models x 2000 iterations x 0.214 s, about 21 min per seed on one thread; 3 seeds in parallel processes, about 21 min wall.
- Total about 51 min of heavy jobs. Deviation from the paper: 2000 iterations instead of 10000.
