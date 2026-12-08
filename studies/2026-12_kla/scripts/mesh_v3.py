#!/usr/bin/env python3
"""v3 (studies/2026-12_kla): with the pH probe the hardware STLs are regenerated at each pass's H, so the probe tip stays at
0.45 H_L of the final surface; the target volume is the case's fill_mL (250 mL here). Otherwise as v2:
Mesh a geometry-v2 case with the free surface set for 200 mL of liquid (user 2026-11-20: liquid volume =
frustum minus all internals = target within +-0.1 %).

Loop (at most --passes): openfoam ./Allmesh -> liquid volume from log.checkMesh ('Total volume') -> if
|V/V_target - 1| > tolerance: H += (V_target - V) / (pi R(H)^2) (R(H) = vessel radius at the surface), regenerate
system/blockMeshDict (make_target_mesh_v3.py --H) and remesh. The final H is written to case.json (derived.H,
derived.surface_clearance) and printed; the STLs of the shaft / tube already reach 3-4 mm above the configured
surface. Exit code 0 when within tolerance, 2 otherwise.
Usage: python3 mesh_v3.py CASE [--passes 3]
"""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402


def total_volume(case):
    t = (case / "log.checkMesh").read_text(errors="replace")
    return float(re.search(r"Total volume = ([-+0-9.eE]+?)\.\s", t).group(1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--passes", type=int, default=3)
    a = ap.parse_args()
    case = Path(a.case).resolve()
    info = json.loads((case / "case.json").read_text())
    import os
    if info.get("mesh_scale", 1.0) != 1.0:
        os.environ["V3_MESH_SCALE"] = repr(info["mesh_scale"])
    for _k, _e in (("probe_d", "V3_PROBE_D"), ("probe_r", "V3_PROBE_R")):
        if info.get(_k):
            os.environ[_e] = repr(info[_k])
    if info.get("zone_r") and abs(info["zone_r"] - G.v("rotor_zones.r")) > 1e-9:
        os.environ["V3_ZONE_R"] = repr(info["zone_r"])
    if info.get("zimp"):
        G.set_zimp(info["zimp"])         # heights of this case (sensitivity test 17/47 mm) for make_target_mesh_v3.py
    Vt = info.get("fill_mL", 200.0) * 1e-6
    tol = G.v("mesh_checks.volume_tolerance")
    H = info["derived"]["H"]
    R0, s = G.v("vessel.R0"), G.v("vessel.slope")
    for k in range(a.passes):
        subprocess.run([sys.executable, str(Path(__file__).parent / "make_target_mesh_v3.py"), "--case", str(case), "--H", repr(H)],
                       check=True, stdout=subprocess.DEVNULL)
        if info.get("probe"):           # v3: probe tip at 0.45 H of this pass (the other hardware only reaches above the surface)
            hargs = ["--probe", "--H", repr(H), "--r-out", repr(info["r_out"])] + [f"--no-{h}" for h in ("shaft", "boss") if h not in info["hardware"]] \
                + (["--no-tube"] if "sparge" not in info["hardware"] else [])
            o = subprocess.run([sys.executable, str(Path(__file__).parent / "make_hardware_stl_v3.py"), "--out", str(case / "constant" / "triSurface"),
                                *hargs], check=True, capture_output=True, text=True).stdout
            info["hardware_report"] = o.strip().splitlines()
        # OpenFOAM's runApplication skips a step whose log exists: clear the mesh logs, the old mesh and 0/ (C, V)
        import shutil
        for lg in ("blockMesh", "surfaceFeatureExtract", "snappyHexMesh", "topoSet", "createBaffles", "checkMesh",
                   "writeCellCentres", "writeCellVolumes0"):
            (case / f"log.{lg}").unlink(missing_ok=True)
        for dd in ("constant/polyMesh", "constant/extendedFeatureEdgeMesh", "0"):
            if (case / dd).is_dir():
                shutil.rmtree(case / dd)
        with open(case / f"mesh.pass{k + 1}.out", "w") as f:
            rc = subprocess.run(["openfoam", "./Allmesh"], cwd=case, stdout=f, stderr=subprocess.STDOUT).returncode
        if rc:
            print(f"pass {k + 1}: Allmesh failed (rc {rc}); see {case.name}/mesh.pass{k + 1}.out")
            sys.exit(1)
        V = total_volume(case)
        H_mesh = H
        err = V / Vt - 1
        print(f"pass {k + 1}: H = {H * 1e3:.3f} mm, liquid volume {V * 1e6:.4f} mL ({err * 100:+.3f} %)")
        if abs(err) <= tol:
            break
        H += (Vt - V) / (math.pi * (R0 + s * H) ** 2)
    H = H_mesh                          # the surface of the mesh actually built (v2 stored the next pass's guess if out of tolerance)
    info["derived"]["H"] = H
    info["derived"]["surface_clearance"] = H - info["derived"]["zone_upper"][1]
    info["derived"]["V_liquid_mL"] = V * 1e6
    if info.get("probe"):
        info["derived"]["probe_tip"] = G.CFG["ph_probe"]["tip_frac_HL"]["value"] * H
    (case / "case.json").write_text(json.dumps(info, indent=1, default=str))
    print(f"final H = {H * 1e3:.3f} mm, liquid {V * 1e6:.4f} mL ({err * 100:+.3f} %)")
    sys.exit(0 if abs(err) <= tol else 2)


if __name__ == "__main__":
    main()
