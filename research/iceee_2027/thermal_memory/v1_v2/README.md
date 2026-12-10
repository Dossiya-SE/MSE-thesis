# ICEEE 2027 — thermal-memory V1–V2 verification (2026-12-10)

Status: **NUMERICALLY VERIFIED — 636/636 OUTPUTS** (assistant-executed; independent researcher acceptance pending). This record does not modify canonical thesis scope, model, parameters or historical artifacts.

## Verified evidence
- Four essential historical artifacts match byte sizes and SHA-256 values recorded in the recovered November 11 manifest.
- 8,592 measured rows; 6,012 training and 2,576 holdout transitions; 106 strictly hourly evaluation windows, exact archived membership.
- Archived coefficients, independent closed-form convolution: all 636 outputs satisfy the proposed absolute tolerance of 1e-9 °C; maximum error 1.0658141036401503e-14 °C; RMS error 3.5555055956783755e-15 °C.
- Independent affine OLS refit: maximum output discrepancy 2.066848736603788e-8 °C; distinct from fixed-parameter tolerance; only 113/636 within 1e-9 °C. Original parameters remain authoritative.
- Archived median terminal separation 0.354858830641648 °C; maximum 0.7425600482871353 °C. This is the descending-versus-ascending squared-current experiment, not the separate 88-window original-versus-reversal experiment.
- The separation is a model-based counterfactual, not a measured intervention or proof of EV/transformer coupling.

## Files and integrity
| File | SHA-256 |
|---|---|
| verify_reproduction.py | b21ad541f3c079665e32663b04a1dc46be23144170689404221378433b4d8b08 |
| verification.json | 8036b4f7b24b2112ee9abf6aa7b099757c8b29ed54bbf19fc44d1f489d55d952 |
| window_comparisons.csv | 199990e671d75301662b3a54ab75695d1f93a917635b13ed36423d8b3c4405c7 |

Original inputs are retained separately in the research archive; obtain the checksum-matched SINTEF source and historical manifest, executable, RESULTS.json and archived cases CSV. No raw measurement file is added to this public repository.

## Reproduction
Reference execution: Python 3.13.5, NumPy 2.3.5. Run without changing original inputs:
```sh
python verify_reproduction.py --data /path/to/Barug2025_sensordata.csv --archive /path/to/historical_artifacts --out /path/to/new_verification
```
The verifier checks the historical hashes before computation. Compare outputs to verification.json and window_comparisons.csv; platform roundoff may differ within tolerance. Do not overwrite archived evidence.

## Remaining gates
V1 essential artifact integrity: PASS; full ZIP and independent historical manifest anchor unavailable.
V2 fixed-parameter numerical reproduction: PASS; refit discrepancy separately reported.
V3 statistical uncertainty: partial, pending block-length justification; no new bootstrap here.
V4 physical qualification, V5 novelty, V6 independent researcher execution: pending.
V7 archive reconciliation: this branch is a reviewable evidence addition, not a merge or supervisor acceptance. Preserve separate historical findings.
