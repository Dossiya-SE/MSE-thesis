# ICEEE 2027 — First-principles thermal–electrical component equivalence

Research record, 11 December 2026. Purpose: strengthen Section II of the unified manuscript without changing the frozen model, parameters, data or numerical results. Based on the approved preceding discussion and the original electrothermal circuit development record.

## 1. Fundamental component equivalence

| Electrical component | Electrical law | Thermal counterpart | Thermal law |
|---|---|---|---|
| Resistor | $i_R=(V_1-V_2)/R$ | Heat-transfer resistance | $\dot Q_R=(T_1-T_2)/R_{\rm th}$ |
| Capacitor | $i_C=C_e\,dV/dt_s$ | Thermal storage | $\dot Q_C=C\,dT/dt_s$ |
| Ideal current source | $i=I_s(t)$ | Prescribed heat-generation rate | $\dot Q_{\rm gen}=P_0+Kq$ |
| Ideal voltage source | $V=V_s(t)$ | Prescribed boundary temperature | $T=T_a(t)$ |

Temperature corresponds to voltage; heat-flow rate (W), not load current (A), corresponds to current. Thermal resistance has units K/W and capacitance J/K. The capacitor is connected to a fixed reference, not to varying ambient temperature. Kirchhoff current balance corresponds to thermal energy conservation.

## 2. Physical constitutive laws

| Mechanism | Constitutive equation | Equivalent component |
|---|---|---|
| Heat storage | $C=mc_p$ (uniform homogeneous body, constant specific heat) | Capacitor |
| Planar conduction | $R_{\rm cond}=L/(kA)$ (constant conductivity, one-dimensional steady conduction) | Resistor |
| Convection | $R_{\rm conv}=1/(hA)$ (given effective coefficient and area) | Resistor |
| Copper losses | $P_{\rm cu}\propto I^2R_w$ | Heat-current source |
| Core/no-load losses | $P_{\rm fe}\approx P_0$ under approximate constant excitation | Heat-current source |
| Ambient | $T_a(t)$ | Ideal temperature/voltage source |

These laws motivate effective coefficients; they do not independently identify the asset's material properties. The two loss sources are effective, not measured. $q=(I/I_{\rm ref})^2$ is dimensionless and not actual electrical loss or active energy. The component-level equations are mathematical analogies, not an equivalence of units.

## 3. General nonlinear thermal network

```text
                     T (effective top-oil node)
      +----------+----------+----------[ R_th(T-Ta) ]----+
      |          |          |                           |
     (↑)        (↑)        ---                         (+)
      | P0       | Kq       --- C                       ( ) Ta(t)
      |          |          |                          (-)
      +----------+----------+---------------------------+
                            fixed reference
```

Both heat-current sources inject into the same node. The storage branch connects to the fixed reference; the rejection branch connects to the prescribed ambient node. The signed flux is positive outward when $T>T_a$. Conservation gives

$$C\frac{dT}{dt_s}=P_0+Kq-\dot Q_{\rm out}.$$

A dimensionally consistent candidate law is

$$\dot Q_{\rm out}=G_*\Delta T_*\operatorname{sgn}(z)|z|^p,\qquad z=(T-T_a)/\Delta T_*,$$

with $G_*>0$ (W/K), $\Delta T_*>0$ (K), $p>0$. For nonzero temperature difference the effective resistance is $R_{\rm th}=1/(G_*|z|^{p-1})$; use the signed flux law at zero difference rather than evaluating a singular resistance. Natural convection can be nonlinear; no nonlinear model was fitted or evaluated here.

## 4. Retained linear effective model

```text
                     T
      +----------+----------+----------[ 1/G ]----------+
      |          |          |                           |
     (↑)        (↑)        ---                         (+)
      | P0       | Kq       --- C                       ( ) Ta(t)
      |          |          |                          (-)
      +----------+----------+---------------------------+
                            fixed reference
```

Setting $p=1$ and $G=G_*$ yields $\dot Q_{\rm out}=G(T-T_a)$ and

$$C\frac{dT}{dt_s}=P_0+Kq-G(T-T_a).$$

This is the frozen scalar approximation. The assumption $p=1$ is not a demonstrated ONAN constitutive property. Measured top-to-bottom oil differences reject uniform oil temperature; a numerical component Biot criterion is not established.

## 5. Normalized mathematical circuit

With $t_s=3600t$, $\tau=C/(3600G)$, $d=P_0/G$, $g=K/G$,

$$\tau\dot T=T_a+d+gq-T.$$

| Physical component | Normalized analogue |
|---|---|
| $C$ | $\tau$ |
| $R_{\rm th}=1/G$ | Unit resistance |
| $P_0$ | $d$ |
| $Kq$ | $gq$ |
| $T_a$ | $T_a$ |

The normalized flow variable has temperature units, not watts; this is not another physical thermal network. Only the three ratios are identified; simultaneous common positive scaling of $C,G,P_0,K$ leaves the dynamics invariant.

## 6. Foundational references and their role

- Swift, Molinski and Lehn (2001), Part I: component analogy, nonlinear heat rejection and circuit construction. DOI: https://doi.org/10.1109/61.915478
- Swift et al. (2001), Part II: field verification and estimation on a 250 MVA OFAF transformer; its parameters are not transferable to the ONAN asset without evidence. DOI: https://doi.org/10.1109/61.915479
- Shadab et al. (2023): data excitation and parameter identification; distinguish prediction and parameter convergence. DOI: https://doi.org/10.1016/j.ijepes.2022.108639

Source working record: https://drive.google.com/file/d/16hs9amXif-zLGfGxK98wZv_u7Uul-s1u/view. These are the likely three studied papers identified in that record; handwritten annotations have not been inspected. The references establish the analogy, not novelty of the circuit or validity of our linear model.

## 7. Manuscript implementation decision

Component equivalence → constitutive laws → general thermal circuit → linear approximation → effective parameter identification → analytical contribution. Use compact paired diagrams and a shared circuit topology; identify nonlinear versus linear resistor constitutive laws explicitly. Keep all 12 numbered equations, historical numerical results and data graphics. No new physical subsystem, calibration, bootstrap, or scientific computation is authorized. The normalized analogy is an interpretation of the same circuit. This archive precedes manuscript revision.
