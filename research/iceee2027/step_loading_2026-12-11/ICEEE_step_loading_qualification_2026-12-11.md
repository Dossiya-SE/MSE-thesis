# ICEEE 2027 — preliminary SINTEF step-loading evidence, 2026-12-11

Status: exploratory diagnostic investigation; not canonical model, not scientific release.

## Provenance and reproduction
Madshaven et al. (2024), DOI 10.3390/en17122898. February 2023 experimental measurements on 40 MVA ONAN transformer; 15,841 one-minute records. Source archive and extracted CSV are preserved in Drive: https://drive.google.com/file/d/15kryDGrO2iwsZBaCYkjBSGn0n5PYN9Tn/view and https://drive.google.com/file/d/1rGH0aTiBRgrhO5xd48EUhWS8ytm3wAer/view. Place both original files alongside scripts using their original filenames. Run Python scripts with NumPy, pandas and SciPy; outputs overwrite the corresponding JSON in that directory. Archive and source hashes verified locally against both result records. No new fit run during synchronization. Raw data are not republished to GitHub; obtain via publisher or authorized Drive copy. Publisher checksum and equipment independence remain unresolved.

## Experimental qualification
Load transition indices (zero-based): [2187, 5039, 7940, 10828, 13666, 15189]. O2/O3/O5/O6/O7/O8 matched to nonzero-load transitions; O1/O4 exact switching times and post-O8 energisation unresolved. O4 pressure proxy at elapsed day 4 11:40 is not a breaker log. A 61-point timing profile favors 4 days 14:30:00 for calibration error, not independent switching evidence. The 170-minute discrepancy may reflect model discrepancy; causality not established. 484 zero top-oil readings and 18 local-median outliers (11-minute centered window, deviation >1 C) flagged, 502 total; flags are not proven sensor faults. No raw modifications. 57 minutes following O7 excluded before initialization. Calibration n=11034, conditional withheld hindcast n=1462. Future measured forcing and observed initial temperature used; not prospective forecast.

## Pilot and uncertainty
Separate first-order diagnostic equation: tau*dT/dt = Ta - T + beta0*e + beta1*(S/40)^2. Exact piecewise-constant update; apparent power proxy requires voltage/loss assumptions. Nominal O4 parameters tau=10.313033 h, beta0=14.151505 C, beta1=36.626484 C. Nominal train RMSE=1.109798 C, conditional withheld RMSE=0.974370 C. Pilot day 4 15:00 fit yielded RMSE 0.994397 C, static 7.736638 C, fixed persistence 16.394782 C on withheld interval. No refit on O7. 400 fixed-design block wild bootstrap refits, 100 per block length 60/180/360/720 minutes; exploratory conditional percentiles only. 12-h tau range 9.395–11.386 h; coefficient compensation and serial correlation persist. O5 counterfactual signed original-minus-reversed terminal temperature=-0.935620 C. This is a model counterfactual, not a physically performed reverse-sequence experiment. The 12-h conditional bootstrap absolute range is 0.658–1.218 C. No claim of confirmatory interval, extreme heat, cross-transformer generalization, or coupled EV validation.

## SHA-256 manifest
- `energies-2989204-supplementary.csv`: `42a07463c62d39f61697bb051fa1b56dce7d25ffe4fe9d5c30ea2997f70daf90`
- `energies-17-02898-s001.zip`: `b7f8d20bd040bb77cac8aa2494a51acbf83be32f45f1990a6767f2978ec9c9c1`
- `ICEEE_step_loading_pilot.py`: `a524b5ae22b88682d3717f9ba3a9815feea2b48ba8777027a21f5d11b73b3fa4`
- `ICEEE_step_loading_pilot_results.json`: `531c16a10f45ba48084a1df1f342d6120f28dea36d09f50dc3e7de3ada497496`
- `ICEEE_O4_uncertainty.py`: `6437cabb86f7cb5e74b5ae0fc73e723c18fd5b79659c9ee38f06d1e5d7f8c637`
- `ICEEE_O4_uncertainty_results.json`: `f1752faa4ef5ba376babfbb83a44bb02383e911d6def4f9a66d1285bd30a369f`

## Remaining work
Qualify event proxy and sensor observations; investigate model lag discrepancy and block-length choice; propagate measurement, switching-time and model-form uncertainty. Preserve existing canonical thesis model and scope.
