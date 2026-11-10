# Failure Mode: High-Pressure Compressor (HPC) Degradation

This document describes HPC degradation in general turbofan engines —
the fault mode simulated in the NASA C-MAPSS FD001 and FD002 datasets —
in FMEA (Failure Mode and Effects Analysis) style, for use in grounding
maintenance recommendations.

## What the HPC does

The High-Pressure Compressor sits downstream of the fan and low-pressure
compressor, raising incoming air to the high pressure needed for
efficient combustion. It consists of multiple stages of rotating blades
and stationary vanes. Because it operates at the highest pressures and
near-highest temperatures in the engine core, it is one of the most
mechanically stressed sections of a turbofan.

## Common root causes of HPC degradation

- **Blade erosion** — sand, dust, or particulate ingestion gradually
  wears down blade leading edges, reducing aerodynamic efficiency
- **Fouling** — deposits (oil residue, atmospheric contaminants) build
  up on blade and vane surfaces, disrupting airflow
- **Tip clearance increase** — wear or thermal cycling increases the
  gap between blade tips and the casing, allowing air to leak around
  blades instead of being compressed
- **Seal wear** — degraded seals allow internal air leakage, reducing
  effective compression
- **Thermal/mechanical fatigue** — repeated thermal cycling and
  centrifugal stress over thousands of flight cycles gradually degrades
  blade material properties
- **In the FD001 data, phi (fuel flow / Ps30) declines** over an engine's
  life, so a falling phi is consistent with HPC degradation here

## Observable symptoms (effects)

As HPC efficiency declines:
- **HPC outlet total pressure (P30) declines** relative to a healthy
  engine, while static pressure (Ps30) rises slightly in the FD001 data
- **HPC outlet temperature rises**, since more work input is needed to
  achieve the same (now lower) pressure rise, and that inefficiency
  shows up as waste heat (rising T30)
- **Downstream turbine temperatures rise** as the thermal effect
  propagates through the engine core (rising T50)
- **Core spool speed increases** as the engine control system
  compensates to maintain commanded thrust despite reduced compressor
  effectiveness (rising Nc)
- **In the FD001 data, phi (fuel flow / Ps30) declines** over an engine's life, so a falling phi is consistent with HPC degradation here and is not an anomaly
- **Specific fuel consumption increases** — more fuel is needed to
  produce the same thrust, since the compression stage is less
  efficient
This combination — falling P30, rising T30/T50, rising core speed (Nc)
and corrected core speed (NRc) — is the characteristic multi-sensor
signature of HPC degradation in FD001, as opposed to a single-sensor
anomaly.

## Severity progression

- **Early stage**: subtle drift in HPC outlet pressure/temperature,
  often within normal operational noise; difficult to detect from any
  single reading
- **Mid stage**: consistent, accelerating trend across the pressure and
  temperature signature; compensating rise in core speed becomes
  noticeable
- **Late stage**: efficiency loss becomes severe enough to risk
  exceeding exhaust gas temperature limits, surge margin reduction, or
  failure to meet thrust demand — this is the point at which the engine
  is considered to be approaching end-of-life in a run-to-failure
  simulation

## Typical maintenance actions

- **Borescope inspection** — visual inspection of HPC blades and vanes
  through access ports, to assess erosion, fouling, or physical damage
  without full disassembly
- **Compressor wash** — for fouling-dominant degradation, an on-wing
  water or chemical wash can partially restore efficiency by removing
  surface deposits
- **Blade/vane replacement** — for erosion, fatigue cracking, or
  tip-clearance issues beyond wash-restorable levels, affected stages
  require component replacement during heavier maintenance
- **Full HPC module overhaul** — for advanced degradation, the entire
  compressor module may require removal and overhaul

## Relevance to predictive maintenance

A model that flags declining Remaining Useful Life alongside this
sensor signature (falling HPC outlet pressure, rising HPC/downstream
temperatures, rising core speed) can be matched to this known failure
mode with reasonable confidence, allowing a maintenance recommendation
to reference the *specific* likely degradation mechanism rather than a
generic "engine health declining" alert.