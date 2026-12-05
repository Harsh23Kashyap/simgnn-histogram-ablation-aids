# Paper selection


Chosen paper: SimGNN: A Neural Network Approach to Fast Graph Similarity Computation (WSDM 2019), candidate 3.

## Candidate 1: Entropy-Based Adaptive Weighting for Self-Training (EAST)
- arXiv 2503.23913v1, 2025. https://arxiv.org/abs/2503.23913
- Authors (arXiv metadata): Xiaoxuan Wang, Yihe Deng, Mingyu Derek Ma, Wei Wang. Wei Wang is last author; Xiaoxuan Wang and Yihe Deng are listed as her current PhD students on her home page.
- Code and data license: not read (the gate fails on compute first).
- Gate: authorship pass, access pass. Compute fail: the method self-trains an LLM on its own sampled reasoning paths for math problems, which needs many LLM generations per question plus fine-tuning. That is far over 30 minutes on a CPU.
- Substance scores: not scored (gate fail).

## Candidate 2: CSR-Bench: Benchmarking LLM Agents in Deployment of Computer Science Research Repositories
- arXiv 2502.06111v2, 2025. https://arxiv.org/abs/2502.06111
- Authors (arXiv metadata): Yijia Xiao, Runhui Wang, Luyang Kong, Davor Golac, Wei Wang. Wei Wang is last author; Yijia Xiao is listed as her current PhD student.
- Code and data license: not read (gate fails on compute and cost first).
- Gate: authorship pass, access pass. Compute fail: the benchmark runs LLM agents (the abstract names Claude and Llama) through repository deployments. Hosted models cost money; a local LLM agent loop over many repositories is hours of generation on a CPU.
- Substance scores: not scored (gate fail).

## Candidate 3: SimGNN: A Neural Network Approach to Fast Graph Similarity Computation
- WSDM 2019, DOI 10.1145/3289600.3290967. Open access: arXiv 1808.05689v4, https://arxiv.org/abs/1808.05689
- Authors (PDF title block): Yunsheng Bai (UCLA), Hao Ding (Purdue), Song Bian (Zhejiang University), Ting Chen (UCLA), Yizhou Sun (UCLA), Wei Wang (UCLA). Wei Wang is last author. The paper's code is listed on her official software page.
- Code: https://github.com/yunshengb/SimGNN (commit 2abc5a367e7ac0a5779d1979cbb510c53a4a15f9). No LICENSE file at the repository root (LICENSE, LICENSE.md, LICENSE.txt all HTTP 404). It also needs TensorFlow 1.8 and networkx 1.10. So it stays out of the package; the model gets reimplemented from the paper in PyTorch with PyTorch Geometric layers.
- Pip code used instead: PyTorch Geometric (https://github.com/pyg-team/pytorch_geometric, commit d1f2f8642387b6e0563d6aee227c39130746c738), MIT license (LICENSE read: "Permission is hereby granted, free of charge"). Its `GEDDataset` loads AIDS700nef with the authors' train/test split and ground-truth GEDs.
- Data: AIDS700nef, 700 graphs of 10 nodes or fewer, from the NCI/NIH Developmental Therapeutics Program AIDS antiviral screen (paper Section 4.1). Hosted on the authors' Google Drive with no license file found. The underlying NCI DTP screen data is a public U.S. government release. This needs a check in the data stage, recorded as a risk, not a pass.
- Ethics check: chemical compound graphs only. No people, no clinical records, no credentialed data, no new participants. Pass.
- Gate: authorship pass, access pass, artifact pass (reimplementation on MIT pip code), data conditional pass (license caveat above), compute pass by estimate: graphs have at most 10 nodes, the model is 3 GCN layers (64, 32, 16), and the paper trains 10000 iterations of 128 pairs. That is small enough for a CPU, but the estimate is unrun; the run time gets measured in the execute stage. Scale: full AIDS700nef is used, so no downscaling is needed.
- Substance scores: scientific value 22/30 (a widely cited learned GED approximator), centrality 18/25 (she is senior author; the work is listed on her software page, but it is older than her current LLM focus), headroom 15/20 (the paper says top-k precision is weak due to skewed GEDs and edge labels are ignored; both can be tested on AIDS), scale invariance 15/15 (full dataset fits), application and fit 8/10. Total 78/100.
- Primary result to reproduce: Table 3, AIDS, SimGNN test mse 1.189 x 10^-3, Spearman 0.843, Kendall 0.690, p@10 0.421, p@20 0.514, against AttLearnableGC (Strategy 1 only) at mse 1.340 x 10^-3 and SimpleMean at 3.115 x 10^-3. The runtime comparison (Figure 6) is a wall-clock timing study and is out of scope.

## Why the winner won
Candidates 1 and 2 are the papers on Harsh's record and are closer to her current work, but both need LLM generation at a scale a CPU cannot do in 30 minutes. SimGNN is the first of the next candidates that passes: small graphs, public data, a full-scale run on a CPU, and a clear ablation (Strategy 1 alone against Strategy 1 plus 2) that can be reproduced. Candidate 4 was not needed.
