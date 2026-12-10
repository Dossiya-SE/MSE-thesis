# V3 — statistical uncertainty qualification (2026-12-10)

Status: qualified for conditional parameter-estimation uncertainty reporting, not calibrated confidence-interval coverage. Original model and reference estimate unchanged (V1–V2).

- Training: 6,012 contiguous hourly transitions; residual lag-1 ACF 0.568732; contribution-specific influence lag-1 ACF 0.506006. Calendar diagnostics show daily and monthly structure; adjusted residual lag-1 ACF 0.52751.
- Leave-one-month-out (nine diagnostic refits): median separation 0.334262–0.387306 °C.
- Primary practical block length 168 h (35 full blocks plus remainder per draw), not a formal optimal selector. Calendar-adjusted influence Bartlett variance ratio 4.257 at 168 h and 4.278 at 336 h.
- Existing 1,500 draws per block length: 24 h [0.293120, 0.422911], 72 h [0.290025, 0.429762], 168 h [0.274758, 0.436672], 336 h [0.261550, 0.430185] °C (95% percentile intervals). The primary interval conditions on model and fixed 106 profiles; does not include structural discrepancy, measurement error or profile sampling.
- 6,000 prior refits reused; zero new bootstrap refits. Individual prior draws unavailable for direct quantile Monte Carlo stability assessment; stationarity/coverage not established. No further intensive computation justified for the restricted descriptive claim.

## Artifacts (SHA-256)
- qualify_dependence.py: af3897c4f988b817b847d90b8f97a5d14324c0bcddf333ff1d528951f37c5c23
- dependence_diagnostics.json: da3eeb28fc029a4ffde3263a05f71847f5c4640a2418550651dfadf984b1fc09
- acf.csv: 96d0b50df63321cab24e82645131797697bd33c2d9ea642d7867027a495c6f29

Run the verifier with original checksum-matched data and V1–V2 verification.json:
```sh
python qualify_dependence.py --data /path/to/Barug2025_sensordata.csv --verification ../v1_v2/verification.json --out /path/to/new_diagnostics
```
Do not replace historical results. No change to canonical thesis scope. Researcher execution and review pending.
