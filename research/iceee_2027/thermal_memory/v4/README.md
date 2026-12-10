# V4 — Physical model qualification (2026-12-10)

**Decision: CONDITIONAL PASS for the effective scalar top-oil, within-dataset, model-based thermal-memory claim. Not physical intervention validation, asset-specific loss identification, or equipment operational qualification.**

## Evidence sources
- Bærug, Madshaven and Espedal, dataset v1.0, 2025-09-29, https://doi.org/10.5281/zenodo.17223516 (publisher record directly rechecked; measured and calculated CSVs distinct).
- Madshaven et al., Energies 17 (2024) 2898, https://doi.org/10.3390/en17122898 (related equipment and instrumentation; existing source qualification record).
- Madshaven et al., CIGRE A2-10890 (2024), https://www.e-cigre.org/publications/detail/a2-10890-2024-monitoring-clamping-pressure-in-40-mva-power-transformer-a-study-of-short-and-long-term-trends.html (candidate asset; prior qualification).
- Bærug et al., IEEE Transactions on Power Delivery (2026), https://doi.org/10.1109/TPWRD.2026.3706135 (publication identified; full text not recovered; no new exact equation or factory-data claims).
- Existing physical characterization and DS01 equipment/sensor records read in full for this qualification. No private Drive links or raw measurements added to public GitHub.

## Dataset and physical observables
One 40 MVA ONAN transformer in southern Norway, monitored during 2024. Raw sensor CSV MD5 5d81840a2f901f04fded98c3e1097b6e (publisher match) and SHA-256 6aa7384867aace7b697b9e17778decbbdbde280db1fd7983faee08c259b19e51 (V1 match). 8,592 measured records; 192 missing hours. Ambient -19.58 to 25.97 °C, current 8.4125–75.1025 A, top oil 3.8274999–38.86 °C. Holdout forcing ambient -5.855–17.88 °C, current 14.0825–63.335 A. Current side, aggregation, RMS convention, exact sensor positions, calibration/accuracy and definitive equipment linkage remain unresolved. Current is a proxy, not rated per-unit load. Recomputed paired readings below top oil: HV 7,224/8,589 and LV 6,093/8,589; these local readings are not necessarily winding-wide maxima and do not establish sensor faults.

## Physical and mathematical qualification
Let T be an effective top-oil temperature (not a thermodynamic bulk-average state), Ta ambient, q=(I/Iref)^2 with Iref=22.25875 A the training median. A phenomenological energy-balance representation is C*dT/dt=P0+K*q-G*(T-Ta). If C>0, G>0, P0>=0 and K>=0, this yields dT/dt=(Ta+d+g*q-T)/tau with tau=C/G, d=P0/G, g=K/G. Use consistent hours or seconds (tau in hours for hourly recurrence). Under piecewise constant forcing over one hour, exact scalar integration yields T[k+1]=alpha*T[k]+(1-alpha)*(Ta[k]+d+g*q[k]), alpha=exp(-1/tau). Archived tau=10.982527246884603 h, d=13.480627836303249 °C, g=0.4746796002165402 °C; alpha=0.9129686616490696; alpha^24=0.11244519117626674. Stable, monotone, convex-combination update for fixed forcing; equilibrium rise d+g*q>0 for q>=0. Over the observed q range 0.1428395953–11.3843239258, equilibrium rise 13.5484308783–18.8845341661 °C. This is an equilibrium model prediction, not a measured rise or allowable limit. At fixed forcing, differences in initial state contract by alpha each hour. For fixed initial T and ambient, the rearrangement identity gives extrema only of terminal temperature over permutations, not peak temperature. Equal sum of q preserves proxy exposure, not necessarily physical loss energy if resistance, voltage, frequency or harmonics change.

Absolute C,G,P0,K are structurally nonidentifiable from this model: simultaneous multiplication by lambda>0 leaves the dynamics invariant. The regression's full rank identifies effective ratios under the model only. d is an effective offset, not isolated core loss; g is an effective heating gain, not a measured resistance. Current-ambient correlation -0.8594515032 in training, -0.7011211044 holdout. Physical confounding and model discrepancy remain. Real ONAN heat transport can be nonlinear and multistate; the scalar approximation is not a verified projection of the physical energy-average state and does not enforce whole-transformer energy conservation with measured watts. No new model, fit, or simulation was executed for V4.

## Direct holdout validation from archived original-order outputs
Compare archived original_final_C with measured top oil at start+24 h and original_max_C with maximum measured top oil over the 25 samples including initial state. Persistence uses measured initial top oil; same 106 strictly contiguous original holdout windows and measured future forcing, so this is conditional hindcasting, not an operational forecast. Error convention predicted minus observed.

| Quantity | Model RMSE (°C) | Persistence RMSE (°C) | Model MAE (°C) | Model bias (°C) |
|---|---:|---:|---:|---:|
| One-hour (all 2,576 holdout transitions) | 0.2165286606 | 0.2516987404 | 0.1498538702 | 0.0108161431 |
| 24-hour endpoint (106 windows) | 0.8657161638 | 1.9965098606 | 0.7117124479 | -0.0387857870 |
| 24-hour maximum (106 windows) | 0.5295882720 | 1.5195379374 | 0.3792866433 | 0.0860737987 |

Reproduction recipe: join original_final_C and original_max_C rows in v1_v2/window_comparisons.csv by exact start timestamp to checksum-matched measured data; select 25 consecutive samples; compare archived_C to last and maximum of those observations, respectively. For one-hour errors, use archived recurrence and the original holdout transition selection in v1_v2/verification.json. Aggregate signed errors, absolute errors and squared errors without reweighting.

The archived 0.3548588306 °C median extremal endpoint contrast is smaller than 0.8657161638 °C original-order endpoint RMSE. These are distinct quantities; RMSE is not the uncertainty of a paired counterfactual contrast and does not directly disprove it. However, neither V2 nor conditional parameter bootstrap establishes physical magnitude, measurable intervention benefit, or uncertainty coverage for true reordered trajectories. The 168 h bootstrap interval [0.274758,0.436672] °C is conditional parameter uncertainty only.

## Acceptance boundary
PASS: dataset identity, measured/calculated distinction, dimensional consistency of effective coefficients, exact hourly scalar integration, stability/monotonicity, conditional hindcast comparison and counterfactual mathematical characterization.
CONDITIONAL: current-squared heating proxy, scalar top-oil representation, physical plausibility of effective offset and gain, companion equipment/sensor correspondence.
UNRESOLVED/EXCLUDED: precise sensor and electrical semantics, absolute physical parameters, full 2026 paper, measurement uncertainty, structural counterfactual discrepancy, validation under extreme heat, actual EV coupling, experimental permutation intervention, operational limits, aging and reliability estimates.
No new bootstrap or refitting; no canonical thesis change. V5 originality remains pending.
