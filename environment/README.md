# Environment

Python 3.12 managed by uv 0.11.31. Pins in `pyproject.toml`, full resolution in `uv.lock` (48 packages): torch 2.5.1, torch-geometric 2.6.1 (MIT), networkx 3.4.2, numpy 2.1.3, scipy 1.14.1, pytest 8.3.4.

Setup on a fresh machine:

    cd environment && uv sync
    .venv/bin/python -m pytest -q ../tests

Data: the IAM AIDS graphs from the SimGNN authors' public dataset folder (https://drive.google.com/drive/folders/1lY3pqpnUAK0H9Tgjyh7tlMVYy0gYPthC, subfolder file `AIDS_old.zip`, Drive id 1zDssIri0VBiBr88jEL2pF4yfq32QGm9m, 1703695 bytes, sha256 2aedfb4d39c0d61d86b882f15623518c55e044b4a09171c3bfd081e052e2bcc0). Unzip into `cache/datasets/simgnn-aids-old/`. Terms in its README.txt: free for non-commercial research, cite Riesen and Bunke 2008. The GED pickle that PyG `GEDDataset` and the paper used returned HTTP 404 on 2026-12-01, so ground truth GED is computed locally by `scripts/make_labels.py`.
