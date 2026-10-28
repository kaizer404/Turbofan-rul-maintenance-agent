# NASA C-MAPSS Sensor Reference

This document describes the 21 sensor channels recorded in the NASA C-MAPSS
turbofan degradation simulation dataset (Saxena et al., 2008), with specific
notes on the FD001 subset used in this project.

## Dataset context

FD001 simulates a fleet of 100 turbofan engines operating under a single
flight condition, degrading toward failure under a single fault mode:
**High-Pressure Compressor (HPC) degradation**. Each engine's full run-to-failure
history is recorded as 21 sensor readings and 3 operating settings per cycle.

## Full sensor table

| # | Symbol | Description | Units |
|---|--------|-------------|-------|
| sensor_1 | T2 | Total temperature at fan inlet | °R |
| sensor_2 | T24 | Total temperature at LPC outlet | °R |
| sensor_3 | T30 | Total temperature at HPC outlet | °R |
| sensor_4 | T50 | Total temperature at LPT outlet | °R |
| sensor_5 | P2 | Pressure at fan inlet | psia |
| sensor_6 | P15 | Total pressure in bypass-duct | psia |
| sensor_7 | P30 | Total pressure at HPC outlet | psia |
| sensor_8 | Nf | Physical fan speed | rpm |
| sensor_9 | Nc | Physical core speed | rpm |
| sensor_10 | epr | Engine pressure ratio (P50/P2) | — |
| sensor_11 | Ps30 | Static pressure at HPC outlet | psia |
| sensor_12 | phi | Ratio of fuel flow to Ps30 | pps/psi |
| sensor_13 | NRf | Corrected fan speed | rpm |
| sensor_14 | NRc | Corrected core speed | rpm |
| sensor_15 | BPR | Bypass ratio | — |
| sensor_16 | farB | Burner fuel-air ratio | — |
| sensor_17 | htBleed | Bleed enthalpy | — |
| sensor_18 | Nf_dmd | Demanded fan speed | rpm |
| sensor_19 | PCNfR_dmd | Demanded corrected fan speed | rpm |
| sensor_20 | W31 | HPT coolant bleed | lbm/s |
| sensor_21 | W32 | LPT coolant bleed | lbm/s |

Sensors 1, 5, 10, 16, 18, 19 are constant or near-constant in FD001 (the
engine operates at a single fixed condition, so these settings-dependent
values don't vary) and are typically dropped during feature engineering.

## Degradation behavior of key retained sensors

### sensor_3 (T30) — Total temperature at HPC outlet
As HPC blades and seals wear, compression efficiency drops. The compressor
must work harder to reach the same pressure ratio, raising the temperature
of the air leaving the HPC. **T30 rises steadily as HPC degradation
progresses** — one of the clearest direct indicators of the fault mode.

### sensor_4 (T50) — Total temperature at LPT outlet
Downstream of the HPC and combustor, T50 reflects accumulated thermal
effects of upstream inefficiency. As the HPC degrades and runs hotter,
more thermal energy propagates downstream, and **T50 tends to rise over
an engine's life**, often with a smoother trend than T30 since it
averages effects from upstream stages.

### sensor_7 (P30) — Total pressure at HPC outlet
In the FD001 data, P30 declines over an engine's life (about -2.3 psia on
average between the first and last 10 cycles). This is consistent with the
HPC becoming less effective at building pressure.


### sensor_9 (Nc) — Physical core speed
The engine's control system tries to maintain commanded thrust even as
the HPC degrades. To compensate for lost compression efficiency, the
core often has to **spin faster (Nc rises)** to produce the same output,
making this an indirect but meaningful compensation signal.

### sensor_11 (Ps30) — Static pressure at HPC outlet
Unlike P30, Ps30 rises slightly over an engine's life in the FD001 data
(about +0.75 psia on average). Pressure channels at the same station do
not all move in the same direction, so trends must be read from observed
data, not assumed from general compressor intuition.

### sensor_12 (phi) — Fuel flow / Ps30 ratio
In the FD001 data, phi declines over an engine's life (about -2.0 pps/psi
on average).

## Why this matters for RUL prediction

In FD001, the sensors with the largest and most consistent drift over an
engine's life are T50, T30, Nc, NRc (rising) and P30, phi (falling).
Feature importance that highlights sensors in this group is consistent
with genuine degradation signal, not a spurious correlation.

## Observed trends in FD001 (first 10 vs last 10 cycles, fleet average)

Rising: sensor_9 (Nc) +39.5, sensor_14 (NRc) +27.8, sensor_4 (T50) +24.7,
sensor_3 (T30) +14.6, sensor_17 +3.8, sensor_2 +1.2, sensor_11 (Ps30) +0.75.
Falling: sensor_7 (P30) -2.3, sensor_12 (phi) -2.0, sensor_20 -0.46,
sensor_21 -0.28.

## References

Saxena, A., Goebel, K., Simon, D., & Eklund, N. (2008). Damage propagation
modeling for aircraft engine run-to-failure simulation. *International
Conference on Prognostics and Health Management (PHM)*.