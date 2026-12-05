# scripts

- `make_labels.py`: samples the 1500/200/1000 pairs and computes exact GED with a 60 s timeout.
- `train_eval.py`: trains one or more seeds for all three modes and writes validation mse and test predictions.
- `analyze.py`: the sealed primary analysis; not run, because the ordering check stopped the study.
- `run_extension.py`: the driver that ran labels and training with receipts.
- `common.py`: shared paths and helpers.
