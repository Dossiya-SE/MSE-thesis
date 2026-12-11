# Frozen-model regression diagnostics — 2026-12-10

Supplement to V3–V5 following Jauregui-Rivera and Tylavsky (2008), [Part I, Section V](https://doi.org/10.1109/TPWRD.2007.905555) and [Part II, Sections IV–VI](https://doi.org/10.1109/TPWRD.2007.905576). No model fit, bootstrap refit, or new multistep simulation. No change to historical parameters or scientific scope.

## Execution and decisions
- Three input hashes match V1–V2; 6,012 training transitions, 2,576 holdout transitions and 106 original-order windows. Use only the frozen archived coefficients and verified comparison CSV. Error convention: observed minus predicted (opposite sign to V4 bias).
- Rank 3. Raw design condition 105.200171 and Gram condition 11067.076035; centered/unit-population-SD predictor design (intercept unchanged) condition 1.505528 and Gram condition 2.266613. Standardized singular values 91.340699, 77.537088, 60.670229. Raw conditioning is mainly a scale/centering effect. No strong linear collinearity: both predictor VIFs 1.176950 (correlation -0.387745); intercept excluded. This does not establish physical identifiability, exogeneity, or unbiased coefficients.
- Training internal studentization uses the archived residuals, QR leverage and SSE/(n-3). Range -8.5340 to 4.2805; 322/6012 exceed |2| and 95/6012 exceed |3|. Decile mean/quantile summaries show nonuniform variability and modest conditional shifts; holdout errors versus ambient-minus-top predictor correlation -0.164405. Training residual orthogonality is approximately enforced by calibration, so near-zero correlations do not certify adequacy. No iid t inference or outlier deletion; V3 serial dependence and structural discrepancy remain.
- Signed and absolute error-duration curves use a 0–100% rank grid (linearly interpolated quantiles); they discard chronology. Holdout absolute-error 95th percentiles: 1h 0.397927, 24h endpoint 1.569676, 24h peak 1.206930 °C; corresponding persistence 0.555000, 4.048750, 3.229375 °C. Holdout one-hour MAE 0.149854 versus persistence 0.144981 °C despite improved RMSE. Endpoint MAE 0.711712 versus 1.461179 °C; peak MAE 0.379287 versus 0.925755 °C. Model improves tail errors and 24h metrics but not all metrics. 79/106 endpoint errors <= 1 °C. The 0.354859 °C extremal contrast is model-based and smaller than endpoint error measures; error quantiles do not estimate counterfactual contrast uncertainty.
- Acceptance: all five diagnostics executed. Regression conditioning and VIF pass as descriptive checks. Adequacy remains conditional (residual structure, asymmetric tails, nonconstant spread). V3 conditional parameter uncertainty and V4 effective-model restriction remain unchanged; V5 conditional originality remains pending 2005/2009 full texts. No physical intervention, predictive coverage, or universal thermal model claim.

## Reproduction
Python 3.13.5, NumPy 2.3.5, CPU only. Run from this directory with the checksum-matched original sensor CSV, and the V1–V2 files:

```sh
python diagnose_frozen.py --data /path/to/Barug2025_sensordata.csv --verification ../v1_v2/verification.json --windows ../v1_v2/window_comparisons.csv --out /path/to/new_diagnostics
```

Use a fresh output directory. Plots are aggregate decile or quantile summaries, not individual measurement rows. The licensed source PDFs remain in Drive, not in the public repository. Independent researcher execution and main/CI integration remain pending.

## SHA-256 of generated evidence

| File | SHA-256 |
|---|---|
| diagnose_frozen.py | a9f3876801ca1820c732db0e7a3781ddc201ace727545a827bdcbdd187afdc81 |
| diagnostics.json | af1e9d696f4ba6cbfa8b89601e91779cfebb4bb9f51089c93f915684e5c48da6 |
| error_duration.csv | d60b273811071acdd0cd8e1dcd3dbbb8c562ffc0890ea70f0d2f44aae6330ea1 |
| error_duration.svg | 19fd3c3aabb6cdd52f83b5759b4df422086adf029966ee601a4c8fe9432da151 |
| residual_bins.csv | b9ea67ced6f0dfa14bb759c7fcb4c60e169224e3052de3d770493a88d516b414 |
| residual_diagnostics.svg | b96fa1143121d57a83d5d160e40bc53ee2eb3e6147a5908f01adc32ea3b46445 |
