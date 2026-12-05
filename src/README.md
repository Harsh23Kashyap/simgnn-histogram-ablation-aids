# src

`data.py` reads the IAM AIDS GXL graphs, computes exact GED with a timeout, converts GED to similarity and splits graphs 60/20/20. `model.py` holds the three variants: full SimGNN (attention pooling, neural tensor network and the pairwise node histogram), `s1` (no histogram) and `mean` (SimpleMean pooling). Written for this study; MIT.
