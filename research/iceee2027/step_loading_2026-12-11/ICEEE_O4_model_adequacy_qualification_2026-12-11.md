# ICEEE 2027 — O4 model adequacy qualification (2026-12-11)

Status: exploratory diagnostic evidence; no canonical model change or confirmatory validation.

## Provenance and execution
The archived diagnostic script reads the original SINTEF CSV/ZIP and `ICEEE_O4_uncertainty_results.json` from its own directory. Source: Madshaven et al. (2024), DOI 10.3390/en17122898. Raw files remain in the existing Drive intake; obtain an authorized copy. The script checks archive integrity, source SHA-256 and minute chronology and asserts reproduction of both archived calibration RMSEs to 1e-9 °C. It preserves the existing observation mask and archived parameter vectors. Running the script overwrites its local result JSON; reproduce in a separate working copy. No new fit or simulation was executed during this synchronization.

## Diagnostic results
The pressure proxy is day 4 11:40 (minute 6460), not a measured breaker event. The archived fit optimum is day 4 14:30 (minute 6630). The nominal predicted instantaneous heating rate is 1.197660 °C/h; measured top-oil linear trend across the first three hours is 0.015494 °C/h, versus nominal prediction 0.974576 °C/h and radiator outlet trend 0.541801 °C/h. The global nominal initial prediction is 5.143461 °C versus observed 4.2 °C; event-local reset isolates the transient from accumulated initial error. On 1,478 qualified O4 samples after the reset, RMSE (°C) is 1.094703 nominal, 1.133639 timing-only, 0.573890 later timing with previously fitted coefficients, and 9.443130 unenergised. Timing-only does improve the first 1–3 hour interval but not the whole O4 interval. Hence neither exact switching time nor a unique physical delay is identified. Conditional on the nominal proxy, early top-oil response is inadequately represented by the baseline; later agreement is better. Spatial response differences are compatible with heterogeneous heat transfer but do not prove a particular mechanism.

## Decision and limits
Retain scalar baseline. Test physically admissible nonlinear heat transfer before adding states. O4 is calibration evidence, not an independent test; initial temperature is observed; exact switching and sensor semantics remain uncertain. Model-form, switching-time and measurement uncertainty must be qualified. No claim of extreme-heat validation or experimentally reversed loading. Informer is separate methodological evidence only; no neural training authorized.

## Integrity manifest (SHA-256)
b7f8d20bd040bb77cac8aa2494a51acbf83be32f45f1990a6767f2978ec9c9c1  energies-17-02898-s001.zip
42a07463c62d39f61697bb051fa1b56dce7d25ffe4fe9d5c30ea2997f70daf90  energies-2989204-supplementary.csv
f1752faa4ef5ba376babfbb83a44bb02383e911d6def4f9a66d1285bd30a369f  ICEEE_O4_uncertainty_results.json
5ab46dae9e860d0eaa743595ace211652cb3141b7b298f2b1dabd5255b69a734  ICEEE_O4_model_adequacy.py
de18d59c5e95978903afe0d36f1107d21216ff99a57772035e7b129459661461  ICEEE_O4_model_adequacy_results.json
066fefaf4c75875143a02248f83a2600bba481447530e3b39fe7954273da7d99  CEE599_Zhou2021_Informer_Scientific_Appraisal.md
