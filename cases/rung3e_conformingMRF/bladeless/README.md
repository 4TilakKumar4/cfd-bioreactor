# Rung 3e bladeless: the rung 2 null test on conforming MRF zones

**Purpose.** Rung 2 (bladeless, staircase MRF zones) dissipates 9.6 mW with no shaft power, and rung 2b (ω = 0)
dissipates ~0. If the staircase causes that energy, then snapped cylindrical zones with no blades should
dissipate almost nothing. Pass: P_ε < 10 % of rung 2's 9.6 mW.

**Geometry.** The cylindrical-interface mesh pipeline of `../../rung3f_ambrBladesAMI/mesh` **without the impeller
STLs** (`Allmesh` here): same background, same rotor interfaces, rims and level-1 refinement, no sparge plate.
219,199 cells; `checkMesh`: Mesh OK.

**Models.** steady `simpleFoam`, k–ε, water. MRF on `rotorLower` and `rotorUpper` at 300 rpm (same
`MRFProperties` as rung 3e). `0.orig` from rung 2 (patches `walls`, `freeSurface`). 6000 iterations, as rung 2.

**What changed from rung 2:**
- the mesh (snapped cylindrical zones and level-1 refinement inside and around them; rung 2 had none);
- schemes and solution as rung 3e: `limited corrected 0.5` laplacian and snGrad, and 1 non-orthogonal corrector
  (rung 2: `corrected`, 0 correctors), because the snapped interface faces reach 65° non-orthogonality;
- function objects from `../../../common/functions` without the forces objects (as rung 2's postFunctions).

Run: `openfoam ./Allrun` (~30 min serial). Results: `results/rung3e_report.md`.
