# rung3_ambrBlades1p — Ambr250 target vessel, single phase, meshed PBT impellers

This rung adds real impeller blades to rung 2 (`../rung2_ambrBladeless1p`, the bladeless MRF version).
Everything else is the same: steady `simpleFoam`, standard k–ε, water (ν = 1×10⁻⁶ m²/s), the 200 mL
tapered vessel with 4 baffles, the sparge outlet closed off as a wall, a `symmetryPlane` top, and two
MRF zones at 300 rpm.

**Status:** files created and not yet run. Only the STL geometry functions have been checked, in
memory.

## What's new compared with rung 2

| item | value | file |
|---|---|---|
| impellers | 2 × 3-blade 45° pitched-blade turbine, D = 26 mm (swept), at z = 17 and 47 mm | `../../scripts/make_pbt_stl.py` |
| blades | blade height W = 0.2D = 5.2 mm along the blade (3.68 mm vertical), zero thickness | same |
| hub | closed cylinder on the axis, r = 2.5 mm, height 5.2 mm; no shaft | same |
| meshing | rung-2 blockMesh background → `snappyHexMesh` (blades → baffles, hub removed) | `system/snappyHexMeshDict` |
| refinement | level 1 inside the MRF cylinders, level 2 at blades/hubs (~0.27 × 0.27 × 0.36 mm) | same |
| MRF zones | r = 16 mm, z = 9–25 and 39–55 mm, +31.416 rad/s about +z, **down-pumping** | `constant/MRFProperties` |
| forces | `impellerLowerForces` on `impellerLower.*`, `impellerUpperForces` on `impellerUpper.*` | `system/controlDict` |
| numerics | `limited corrected 0.5` Laplacian/snGrad, 1 non-orthogonal corrector (snappy cells) | `system/fvSchemes`, `fvSolution` |

**Patches after meshing.** Each impeller gets three patches, all walls in the groups
`impellerLower`/`impellerUpper` and `rotatingWalls`:
- `impeller<Lower|Upper>_blades` — one face of each blade;
- `..._blades_slave` — the other face;
- `..._hub` — the hub.

The fields cover all of them with the single regex entry `"impeller.*"`.

**Pumping direction.** At +ω about +z, the blades' leading edge is the higher one, so the leading
face pushes liquid down. To check this after a run, look at the impeller forces: the axial force
should be **F_z > 0** (reaction to pushing liquid down) and the moment **M_z < 0** (liquid resists the
rotation). If you change the sign of ω, regenerate the STLs with `--omega-sign -1` to keep pumping
down.

## Meshing order (`Allmesh`)

1. `make_target_mesh.py` writes the rung-2 `blockMeshDict` and `topoSetDict`.
2. `scripts/make_pbt_stl.py` writes `constant/triSurface/impeller{Lower,Upper}_{blades,hub}.stl`.
3. `blockMesh` → `surfaceFeatureExtract` → `snappyHexMesh -overwrite`.
4. `topoSet` → `createBaffles -overwrite` → `checkMesh -allGeometry`, then copy `0.orig` to `0`.

**Why the tank baffles come after snappy:** snappy then only has to deal with a plain blockMesh, and
`createBaffles` works on faces snappy doesn't move. The tank baffles are at r ≥ 25 mm, beyond the
refinement around the MRF cylinders. The sparge-outlet plane (z = 10.16 mm) is 4 mm below the lower
hub.

**What to check in the logs:**
- **`log.snappyHexMesh`:** the final mesh passes the quality checks, and both impellers' patches exist.
- **`log.topoSet`:**
  - `baffleFacesZone` has 576 faces (as in rung 2);
  - `spargerFacesZone` has 4 faces, or a multiple of 4 if level-1 refinement split the outlet faces;
  - the two rotating zones are larger than rung 2's 7,168 and 6,880 cells, because of the refinement.
- **`log.checkMesh`:** `Mesh OK`. Non-orthogonality near the blades will be well above rung 2's 36°.

## Running

```sh
openfoam ./Allmesh     # mesh only (check the logs above)
openfoam ./Allrun      # meshes if needed, then simpleFoam (up to 6000 iterations)
./Allclean             # back to inputs only
```

## Assumptions to confirm

- **Blade height** 0.2D is measured along the pitched blade, giving a vertical extent of 3.68 mm.
  This matches the convention in `make_target_mesh.py`. If you meant 0.2D vertically, run the STL
  script with `--width-ratio 0.283`.
- **Hub** radius 2.5 mm and height 5.2 mm. The request only said "hub on the axis".
- **No shaft**, and the blades have zero thickness.
