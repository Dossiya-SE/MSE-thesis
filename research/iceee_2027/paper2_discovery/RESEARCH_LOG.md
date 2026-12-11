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

### F003 | G3 — State representation and conditional observability | 2026-12-11

Revision 002. Request: identify the minimum sufficient state representation and qualify observability before A0–A3. Executed 132 diagnostic evaluations (11 representations × 12 fold/mask/horizon combinations) on checksum-verified sources, using prior calibration slices and training-only standardization/PCA. Tested 1, 2, 3, 4, 5, 6, 8, 12, 18, 24 PCA coordinates of six current plus three lagged six-channel observations, and six instantaneous measurements. Fit forced discrete linear transitions with ridge alpha=1 on valid adjacent states. Known future measured forcing gives conditional rollouts, not forecasts. An initial one-dimensional Ridge coefficient-shape exception was corrected before successful execution.

Exploratory criterion: direct conditional normalized RMSE within 5% of the 24-coordinate reference in every fold/horizon/mask. Smallest tested passing PCA dimensions: annual 24 (18 gives worst ratio 1.0833); step 18 (12 gives 1.3871, 18 gives 1.0236). This is not a proven minimum dimension; full rotated/scaled PCA changes the ridge penalty relative to the earlier R4 reference. All fitted discrete observability matrices have full numerical rank and spectral radius below 1. Worst singular-value ratios sigma_min/sigma_max: annual 24 = 1.4e-5; step 18 = 5e-6 approximately. Thus full rank does not establish robust latent-state recovery.

Six instantaneous measured temperatures: H=I in standardized coordinates; directly observed, not proved Markov-sufficient. Worst direct error ratio versus full PCA: annual 1.3174; step 1.3003. Minimum observability singular-value ratios 0.3158 and 0.5946 respectively. Annual mean rollout NRMSE 0.06497 versus persistence 0.13151; beats persistence in all 4 combinations. Step mean rollout 0.06028 versus persistence 0.05853; fails consistent improvement across 8 combinations. Mean scores aggregate different horizons/masks; they are not independent samples. No tested representation is established as a physical state or sufficient governing model.

Decision: retain six local temperature measurements as the interpretable observation baseline, not a final state dimension. G3 partially qualified; physical nonlinear observability and structural identifiability remain unresolved. Next smallest action: qualify step energization and radiator-channel semantics, then test compact history augmentation preserving measured temperatures and assess whether residual memory remains. Do not implement A0–A3 yet; A4/A5 conditional; no title change, no neural training. No Paper 1 changes.

Evidence: master notebook updated in place (8 prior cells unchanged, 3 appended, new code executed); SHA-256 e2e7253a1ce75c1dbce3555338c04098acb0f1508543237f23cc4d08787a3b1b. Numerical results G3_state_observability.json SHA-256 83e32dae6899efa2fb720fe9b8fd2c215827773ca3446f4ab883334cb4bcd0d8. Both Drive readbacks passed. Full earlier cells were preserved, not rerun in this gate. Raw data unchanged.

### F004 | G4 — External forcing and compact observation history | 2026-12-11

Revision 003. Reopened G3 master and Madshaven et al. (2024), DOI 10.3390/en17122898, §§2–3, Fig. 5; verified raw CSV SHA-256. Annual mean voltage 17.67692 kV, CV 0.74762%, measured current 8.4125–75.1025 A, no zero-current records. I² is load proxy; V² is optional excitation proxy, not measured loss. Step apparent power 0–22 MVA; rated 40 MVA. Publication distinguishes energization from loading; 16 kW no-load and 120 kW rated load losses. Nonzero-load transitions at indices 2187,5039,7940,10828,13666,15189. O4 nominal 6460 and alternate 6630 are uncertain scenarios, 170 min apart, not switch-log observations. Zero-load but conditionally energized rows in calibration: 1480/1310 respectively. All 15841 recorded radiator outlet-minus-inlet differences positive, range 0.7–13.9 K; do not infer physical flow orientation, heat-flow rate or measured bulk states. O1/O8 outside calibration.

Executed 176 matched conditional rollout evaluations on G3 folds, masks, horizons and calibration intervals; no reserved holdout accessed. Shared complete-history support; standardization training-only; ridge alpha=1 fits increments. Preserve six measured temperatures. Compare 6,7,9,12 coordinates using causal exponential memory (time constants 2 h annual/20 min step; reset across invalid observations/gaps), and 24 explicit delay features with internally propagated buffer (not 24-dimensional Markov state). Annual q,Ta with/without V²; step q,Ta with no e and two e scenarios. Radiator models predict two extra sensor channels, not future measured radiator values. Known measured future inputs imply conditional hindcasts. Retrospective centered mask and zero-only sensitivity retained; no raw edits.

Mean six-channel normalized rollout RMSE (annual q,Ta / step nominal e): persistence .131122/.058178; instant6 .064965/.049953; ema7 .065381/.044498; ema9 .065495/.044020; ema12 .061210/.044777; delay24 .058568/.042500. Annual EMA12 improves baseline 5.78%, worst ratio to delay reference 1.082721; step nominal EMA9 improves baseline 11.88%, worst ratio 1.336065. Adding voltage squared gives negligible reference improvement (.058453 vs .058568), not consistent improvement across representations. Step nominal radiator8 .051249, radiator+3 memory .049590: no clear advantage. Step no-e EMA12 meets exploratory 5% relative threshold and persistence improvement, but maximum fitted spectral radius 1.000082; late and nominal e fail 5%. Full delay reference beats persistence across all scenarios; its buffer stability has not been qualified. No compact model passes joint criteria robustly.

One-step mean absolute lag-one residual autocorrelation annual instant6 .710943, EMA12 .531251; step nominal instant6 .094858, EMA9 .141502. History can improve rollout without eliminating residual dependence. This is not evidence of a unique latent dimension or diffusion. Scaling, history constants, 5% tolerance and linear ridge form are exploratory analyst choices; timing and observation semantics remain unresolved. Numerical observability/stability apply only to fitted discrete surrogates. Conditional evaluation is not fresh independent validation.

Decision: G4 executed, forcing partially qualified; retain six measured observations and full-delay predictive reference, reject adoption of compact physical state. Next: specify restricted observable-coordinate weak/integral-form candidate library and input scenario policy; test excitation and recoverability on synthetic controls and training folds before A0–A3. No nonlinear governing equation or neural model accepted; no A0–A5 training, no title or Paper 1 change.

Evidence: master notebook in place, 11 old cells preserved and 3 appended (one executed code cell); earlier cells not rerun. SHA-256 6193fcc638f46668da6b5165d345582d1e8f490e9c3d2a6181317ac343dfdf00. G4_forcing_history.json SHA-256 e62b62ffb07e6aa16592c44094ac241ff36bb88854b9370080537959f26713c7. Drive checksums verified. Results and code retained in master and evidence JSON; public GitHub log contains summary, not raw data.

### F005 | G5 — Weak-form functional library and recoverability | 2026-12-11

Revision 004. Reopened checksum-verified G4 master and original measured CSVs. Retain six local temperatures, nondimensionalized as (T−0 °C)/10 K, time in hours. Per output i, nested linear library comprises 1, q, optional e, ambient minus yi, and five other temperature differences yj−yi (8 terms annual/step without e, 9 with e). Extended library adds six signed-square differences d|d| (14 or 15 terms). These are phenomenological proxies; literal heat fluxes, positive coefficients and energy conservation in sensor coordinates are not established. Use smooth sine-squared test functions with vanishing endpoints, trapezoid quadrature and half-overlapping contiguous complete windows. Weak A=integral(phi*Theta) and b=−integral(phi_dot*yi); no derivative of noisy measurements.

Synthetic controls: known three-node network with symmetric internal heat exchange and ambient rejection; independent smooth heating inputs versus exact q=e alias; 240 h simulated, 1 min/1 h observation, two weak-window lengths per resolution, noiseless versus illustrative 0.1 K independent noise plus 0.1 K rounding. 48 design evaluations and 144 sequential thresholded least-squares fits (thresholds .005,.01,.025 of target norm for normalized columns). At fixed .01, independent-input minute noiseless exact support 6/6, median relative coefficient error .000491, truth weak defect .000495. Minute noisy exact support 0/6, error .034961; hourly noiseless 0/6, error .048425; hourly noisy 0/6, error .302840. All independent-input designs full numerical rank. All aliased-input designs rank deficient; only the sum of their coefficients is recoverable for otherwise fixed basis. Illustrative noise is not calibrated sensor uncertainty; results depend on synthetic trajectory, basis, threshold and quadrature.

Experimental training-only matrix audit: 504 designs, two prior expanding training fractions (60%,80% within frozen calibration intervals), two step masks and q,Ta with omitted e/nominal e/late e. Annual windows 6,12,24 h, step .5,1,2 h; current squared normalized by fold training median, step apparent power by rating. No validation or reserved holdout used. All 504 designs full numerical rank after uncentered column L2 normalization. Linear median singular-value ratios: annual .005965, step nominal .010127, late .010205, omitted e .010879. Extended ratios: .001780, .003298, .003557, .004069 respectively. Six of 252 extended designs have ratio below exploratory 1e-3; zero linear designs below it. Worst annual extended .000582; smallest step nominal extended .000863. Weakest directions involve correlated LV mid-spot/hot-spot differences. Maximum absolute column cosine .999914 annual/.997952 step. Full rank in sampled designs does not prove structural identifiability of actual nonlinear latent dynamics; overlapping windows not independent evidence.

Decision: retain linear proxy library as primary candidate, signed-square extension only conditional. G5 library/design audit executed; experimental coefficient recovery and nonlinear state closure remain unresolved. No experimental coefficients estimated; no A0 experimental governing model fitted, no A1–A5 training. Next: restricted weak-form A0 pilot with grouped collinear-term sensitivity, regularization and perturbation analysis, common validation rollouts against G4 and persistence; reject unsupported governing terms. Title and Paper 1 unchanged. Window grid, scaling, threshold grid and illustrative noise are exploratory analyst choices, not calibrated tolerances.

Evidence: 14 original notebook cells preserved; 3 appended, new code executed from a fresh kernel (earlier cells not rerun). Master SHA-256 7dbc673e4f1f9a6e1d870db6fd8288d24020e42fa491510bed134535dca5a7d1. G5_weak_library.json SHA-256 1b2ce5c8ac4fbf5ccbf0b93849f46fdf69b9bb8402899991e9cd07646a495ca1. Both Drive checksums verified. Original data unchanged; public GitHub retains research summary only.

### Learning note L001 | Mathematical foundations for original methods | 2026-12-11

Research-learning roadmap: proof techniques and real analysis; abstract linear algebra and spectral theory; metric topology and functional analysis; ordinary differential equations and dynamical systems; measure theory and probability; differential geometry and nonlinear observability; harmonic analysis; calculus of variations. Abstract algebra and symmetry theory are useful secondary foundations. Bridge these with approximation theory, inverse problems, numerical analysis, convex/nonconvex optimization, statistical learning and stochastic analysis.

Immediate study applications: weak formulations by integration by parts, Hilbert-space projection, singular-value perturbation and identifiable combinations, local Lipschitz well-posedness and stability of learned vector fields, and Fourier approximation. Develop methods from definitions, assumptions, derivations, proofs or counterexamples, synthetic verification and qualified experimental evaluation. This is a proposed learning sequence, not a new scientific finding. No computation or notebook change; G5 decision, next A0 pilot, scope and title unchanged.
