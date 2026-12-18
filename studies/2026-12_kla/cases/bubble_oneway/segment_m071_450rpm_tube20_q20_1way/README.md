# One-way bubble model on `segment_m071_450rpm_tube20`

Purpose: gas holdup and interfacial area a = 6 alpha / d_b from the frozen single-phase flow (item 6c, user 2026-12-05), to
compare with the two-phase run F on the same mesh. Geometry and mesh: those of `/Users/saros/research/cfd-bioreactor/studies/2026-12_kla/cases/twophase_refs/segment_m071_450rpm_tube20` (copied). Model: see
`scripts/bubble_oneway.py` docstring (alpha transported by phi + u_slip e_z, u_slip 0.2985 m/s = Schiller-Naumann terminal
velocity of a 3.0 mm bubble; D = nut / 0.7; sparger 20 mL/min of gas; gas leaves at the free surface).
Changed from the single-phase case: freeSurface and sparger retyped to patch; flow frozen at iteration 3000.
