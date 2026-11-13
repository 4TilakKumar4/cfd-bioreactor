# rung1_toyMixer — single-phase toy mixer with meshed blades

A steady, single-phase (water) k–ε simulation of a 4-blade paddle in a square tank. It's used to set up
and check the impeller-torque → power-number workflow before applying it to the Ambr250 vessel.

## Geometry and setup

| item | value | where it is set |
|---|---|---|
| tank | square 60 × 60 mm, 68 mm tall, completely filled | `make_mesh.py` (`L`, `H`) |
| blades | 4 flat radial plates on the x = 0 and y = 0 planes, r ≤ 16 mm (D = 32 mm), z = 12–22 mm | `make_mesh.py` (`R_BLADE`, `Z_BLADE`) |
| MRF zone | cylinder r = 19 mm, z = 9–25 mm, 300 rpm about +z | `make_mesh.py` (`R_MRF`, `Z_MRF`), `constant/MRFProperties` |
| fluid | water, ν = 1×10⁻⁶ m²/s; ρ = 1000 kg/m³ for forces only | `constant/transportProperties`, `system/controlDict` |
| model | `simpleFoam`, standard k–ε with wall functions, SIMPLEC | `constant/turbulenceProperties`, `system/fv*` |
| patches | `walls` (side walls + floor), `impeller` (both faces of every blade), `top` (symmetryPlane) | |
| Reynolds number | Re = N D²/ν = 5 × 0.032² / 10⁻⁶ ≈ 5,100 | |

**Assumptions** (the request gave the dimensions above, but the notes file with the full spec wasn't
available):
- blades are zero-thickness baffles;
- there is no shaft or hub;
- the MRF zone extends 3 mm above and below the blades, the same margin as radially;
- the top is a rigid frictionless lid.

All of these are set in `make_mesh.py` / `0.orig`.

**Blades are real walls.** They are meshed as zero-thickness walls and lie inside the MRF zone without
being listed in `nonRotatingPatches`, so MRF gives them the rotating-wall velocity ω × r. The
`impellerForces` function object integrates pressure and viscous forces on `impeller.*` and writes the
moment about the z-axis to `postProcessing/impellerForces/0/moment.dat`.

## Mesh

`make_mesh.py --cells N` writes `system/blockMeshDict` and `system/topoSetDict`. The block structure is
split at x, y = −16, 0, 16 mm and z = 12, 22 mm, so the blade planes, blade tips and blade top and bottom
fall exactly on mesh faces at every resolution. The blade diameter is therefore exactly 32 mm on every
mesh.

## Running

```sh
openfoam ./Allrun 40        # cells across the 60 mm width (default 40); ./Allclean to reset
```

`Allrun` runs these steps in order: `make_mesh.py` → `blockMesh` → `topoSet` → `createBaffles -overwrite`
→ `checkMesh` → `simpleFoam` (3000 iterations).

## Mesh study

- This folder is the 40-cells-across level.
- `meshStudy/n30` and `meshStudy/n60` are identical copies run at 30 and 60 cells across.
- N_p = 2πN·|M_z| / (ρN³D⁵), with D = 0.032 m and N = 5 rev/s, averaged over the last 10 % of
  iterations:

```sh
python3 scripts/power_number.py --rung rung1_toyMixer --D 0.032 --rpm 300 \
    30=cases/rung1_toyMixer/meshStudy/n30 40=cases/rung1_toyMixer 60=cases/rung1_toyMixer/meshStudy/n60 \
    --csv results/ladder.csv
```
