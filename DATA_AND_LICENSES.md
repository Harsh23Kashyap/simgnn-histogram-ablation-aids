# Data and licenses

| Item | Source | License or terms | In this package |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | written for this study | MIT, see LICENSE | yes |
| IAM AIDS graphs, `AIDS_old.zip` | SimGNN authors' public dataset folder, Drive id 1zDssIri0VBiBr88jEL2pF4yfq32QGm9m, sha256 2aedfb4d39c0d61d86b882f15623518c55e044b4a09171c3bfd081e052e2bcc0 | IAM Graph Database terms in its README.txt: free for non-commercial research; cite K. Riesen and H. Bunke, SSPR 2008 | no; kept under the shared cache. Derived GED labels are in results/labels-v1 and validation molecule coordinates in website/public data |
| AIDS700nef GED pickle | PyG GEDDataset and author links | no license file found | no; links returned HTTP 404 on 2026-12-01 |
| PyTorch Geometric 2.6.1 | https://github.com/pyg-team/pytorch_geometric | MIT | installed from wheels, not copied |
| PyTorch 2.5.1, NumPy, SciPy, NetworkX, pytest | PyPI wheels pinned in environment/uv.lock | BSD-style licenses | installed, not copied |
| Original SimGNN code | https://github.com/yunshengb/SimGNN | no license file | not used; only the README was read |
| SimGNN paper | arXiv 1808.05689v4 | arXiv license of the paper | cited, not copied |
| Vite, TypeScript | npm | MIT, Apache 2.0 | development dependencies of the site only |
