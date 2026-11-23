# Cylindrical-interface mesh for rungs 3e and 3f (RUNG3F_AMI.md Phase 1)

`openfoam ./Allmesh` builds it (~30 s); `./Allclean` removes it. Not a solver case. Rung 3e copies
`constant/polyMesh` from here unchanged, and rung 3f (`..`) turns its faceZones into cyclicAMI pairs.

**Pipeline:** rung 3 L2's, with three changes:
- `make_target_mesh.py` (same background block mesh), then `scripts/make_pbt_stl.py` (same blades, defaults).
- **Rotor interfaces:** in `system/snappyHexMeshDict` the two rung 3 MRF-zone cylinders (r = 16 mm, z = 9–25 and
  39–55 mm) are refinement surfaces at level 1. Each is a `faceZone` with a `cellZone` inside
  (`cellZoneInside inside`), named `rotorLower` and `rotorUpper`. Rung 3 used them only as refinement regions and
  made its zones afterwards with `cylinderToCell`. The refinement regions inside them (level 1) are unchanged.
- **Rim feature edges:** a `searchableCylinder` has no feature edges, so the cap rims got rounded and twisted
  (max |n·θ̂| 0.69 without them). `make_rotor_rims.py` writes closed 720-segment cylinder STLs, used **only** so
  that `surfaceFeatureExtract` gives the four rim circles as features at level 1.
- **No sparger:** `system/topoSetDict.tank` keeps only the tank-baffle actions of the generated topoSetDict, and
  `createBafflesDict` makes only the tank baffles. The sparge-outlet plate is gone (ordinary fluid), and so are
  the `cylinderToCell` zones.

Results are in `results/rung3e_report.md` ("Mesh"). Interface check: `python3 scripts/mesh_interface_check.py
cases/rung3f_ambrBladesAMI/mesh`.
