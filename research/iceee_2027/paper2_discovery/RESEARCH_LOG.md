# Paper 2 — Scientific Discovery Log and Governing Protocol

Revision 001 | 11 December 2026 | Research in progress

## 1. Research objective and decisions

Provisional title: Physics-Constrained Discovery of Nonlinear Electrothermal Dynamical Systems from Partial Experimental Observations.

Discover the minimum sufficient identifiable governing dynamics from partial measurements. Compare neural architectures for approximating unknown vector fields; do not impose the full equations, latent dimension or stochastic structure. Keep Paper 1 unchanged. Title changes require evidence and a recorded decision.

## 2. Evidence and dataset roles

Primary: SINTEF 2024 operational measurements, 8,592 hourly records, 192 missing hours, and Madshaven 2023 step-loading measurements, 15,841 minute records. Six common local temperature channels: top/bottom oil, HV/LV mid-spot and hot-spot. Core temperature is unmeasured; local readings are not automatically bulk states. 2022 factory heat run provides physical context, not raw trajectories. Keep sources separate; exact equipment identity remains unresolved.

All thesis datasets enter eligibility screening. ETT is conditional (ambient and load semantics unresolved); EV/battery, electrical-only, network and synthetic datasets serve only their qualified roles. Never concatenate unrelated installations or treat calculated temperatures as measurements. Data inventory: DOI 10.5281/zenodo.17223516; step-loading DOI 10.3390/en17122898; factory DOI 10.23919/ARWtr54586.2022.9959909.

## 3. Governing discovery algorithm

Qualify sources and partitions → establish physical constraints → compare candidate observation/state representations → assess excitation, observability and identifiability → discover sparse reference dynamics → compare neural architectures on common validation data → check physics, stability and numerical convergence → quantify uncertainty → freeze and evaluate → interpret discoveries and refine title.

A0: forced weak SINDy (interpretable baseline). A1: MLP. A2: fixed Fourier feature network. A3: adaptive Fourier feature network. A4: autoencoder with Neural ODE, conditional on unresolved state representation. A5: physics-constrained Neural SDE, conditional on distinguishing diffusion, observation noise and deterministic discrepancy. Use comparable information, loss functions, numerical tolerances, budgets and validation partitions. Compare measured outputs when latent coordinates differ. Do not claim architecture superiority before evidence.

Use energy balance, dimensional consistency and passive dissipation only in physically qualified coordinates; unknown constitutive functions remain learnable. Prune redundant or inadmissible candidates, prefer inexpensive diagnostics, retain negative findings, and select minimum sufficient complexity on validation evidence. No test-set tuning.

## 4. Findings register — 2026-12-11

### F001 | Measurement qualification

G0 archived results: source hashes recorded; 2024 hourly data and 2023 minute data have different resolution, forcing and operating regimes. First two principal components explain 89.38% and 36.79% of standardized temperature-increment variance respectively. Repeated minute readings motivate weak/integral formulations; these diagnostics establish neither true system dimension nor diffusion. Sensor calibration and switching-time information remain incomplete.

### F002 | Observation-history benchmark

G1–G2: exploratory ridge regression (alpha = 1) using two expanding chronological folds within prior calibration intervals. Six-channel target; normalized RMSE is averaged over channels and folds using training target standard deviations. Known future forcing implies conditional hindcasts. Four common information sets: R1 top oil; R2 six instantaneous temperatures; R3 top oil plus history; R4 six temperatures plus history.

2024 at 6 h: persistence 0.218569; R1 0.114808; R2 0.082843; R3 0.111385; R4 0.076485. 2023 at 1 h (prior mask): persistence 0.089505; R1 0.201938; R2 0.048223; R3 0.195808; R4 0.039059. Relative R4 improvement over R2: 7.67% and 19.00% respectively, calculated from unrounded archived values. Alternative zero-only mask retains the same ordering between R2 and R4.

Interpretation: multichannel histories improve this predictive diagnostic; hidden state existence/dimension and structural observability are not proved. Previously explored periods, fixed history lags, ridge penalty, masks and ill-conditioned features limit inference. No neural architecture trained; no continuous governing function or stochastic dynamics identified.

## 5. Current gate and next action

G0 integrity/temporal checks recorded; G1–G2 exploratory benchmark executed. Next: specify candidate physically admissible state/observation maps; test structural observability, practical identifiability, excitation and conditioning; establish forced weak-form reference dynamics before A1–A3. No architecture selection until this gate is qualified. A4 and A5 remain conditional.

## 6. Evidence and reproducibility

Original numerical artifacts, SHA-256: G0_measurement_audit.json = 4a9614913277c9b6a35dd009c59f8f84c1706f1393541153b4aa100c8fe71ba9; G1_G2_state_benchmark.json = 9b1785a35b894c9835a5a6127dbb4361434c422d271c1e862878cf2626b1201d; Paper2_Discovery_Master_Candidate.ipynb = 6639565fdb78856e8904f57804c6b99e460456525e88db5e1e30fc4d707f08b1. Existing notebook has three executed code cells, no archived error outputs. Results inspected; not freshly rerun during initialization of this log.

Research branch: research/iceee-2027-paper2-discovery. Directory: research/iceee_2027/paper2_discovery/. Preserve raw sources privately; public GitHub contains approved non-sensitive research summaries and reproducibility metadata only unless redistribution rights are verified.

## 7. Mandatory end-of-prompt update protocol

For every subsequent Paper 2 research prompt, reopen this living log and master notebook. Record a dated entry with request, operation, exact findings, evidence paths/hashes, acceptance decision, limitations, next smallest action, and any title change. Clearly distinguish proposals, executed computations and validated claims. Preserve previous entries and original data; no fabricated results. Synchronize the Drive log and GitHub research log and verify both readbacks before reporting completion. For a prompt without new scientific findings, record the decision or no-change status concisely. If a connector or verification fails, disclose the blocker; do not claim synchronization. No main-branch merge, unrelated research expansion or raw-data publication without authorization.

Initial setup entry: Revision 001. Scientific findings and protocol consolidated; no new scientific computation or model fitting performed during log creation.
