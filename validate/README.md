# validate

- `validate_extension.py`: a separately written check of labels, splits, similarity, validation mse and the stop decision; it imports nothing from src/ or scripts/. Pass `--out` to write a fresh record.
- `compare_rerun.py`: compares results/rerun-v1-s* with results/train-v1-s* under the PROTOCOL.md rerun rule.
