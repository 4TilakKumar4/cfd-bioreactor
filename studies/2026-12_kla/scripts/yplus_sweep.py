#!/usr/bin/env python3
"""yplus_sweep.py: blade y+ per speed from step C (+ the 350 rpm add-on) against the N_p trend (user 2026-12-06).

Per case of results/speed_sweep_200mL.csv: y+ on the blade faces of both impellers (patches impeller*_blades) from the final
yPlus field (<case>/<latest>/yPlus, written by the yPlus function object at the last iteration): area-weighted mean,
face min / 5th / 95th percentile / max, and the blade area share with y+ above 11.53 (the log-law branch of
nutkWallFunction, stepwise blending; below it the wall treatment is laminar). Torque split into pressure and viscous parts
from postProcessing/impeller*Forces/0/moment.dat (z moment, mean over the last 20 % of iterations), applied to the N_p in the
CSV. Re = N D^2 / nu (D 26.2 mm, nu 6.96e-7 m2/s).
Comparison: Miranda et al. (2026) report N_p flat above Re ~ 2000 (user's summary of the paper); every sweep speed is above it.
Output: results/speed_sweep_200mL.md (sweep table + y+ section), results/yplus_sweep.json. Model results only. No git.
"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from mesh_interface_check import face_geometry, read_faces, read_points  # noqa: E402

YLAM = 11.53
D, NU = 0.0262, 6.96e-7


def latest(case):
    return max((p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"\d+(\.\d+)?", p.name) and p.name != "0"), key=lambda p: float(p.name))


def boundary(P):
    t = (P / "boundary").read_text()
    out = {}
    for m in re.finditer(r"(\w+)\s*\{([^}]*)\}", t):
        n = re.search(r"nFaces\s+(\d+);", m.group(2))
        s = re.search(r"startFace\s+(\d+);", m.group(2))
        if n and s:
            out[m.group(1)] = (int(s.group(1)), int(n.group(1)))
    return out


def patch_values(fld, patch, n):
    t = fld.read_text(errors="replace")
    i = t.index(f"\n    {patch}\n")
    blk = t[i:t.index("\n    }", i)]
    m = re.search(r"value\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(([^)]*)\)", blk)
    if m:
        return np.array(m.group(2).split(), float)
    u = re.search(r"value\s+uniform\s+([-\deE.+]+)", blk)
    return np.full(n, float(u.group(1)))


def torque_split(case):
    out = {}
    for imp in ("impellerLowerForces", "impellerUpperForces"):
        f = case / "postProcessing" / imp / "0" / "moment.dat"
        a = np.loadtxt(f, comments="#")
        a = a[int(0.8 * len(a)):]
        out[imp] = dict(total=float(a[:, 3].mean()), pressure=float(a[:, 6].mean()), viscous=float(a[:, 9].mean()))
    return out


def one(case):
    P = case / "constant" / "polyMesh"
    B = boundary(P)
    blades = [p for p in B if p.endswith("_blades")]
    pts = read_points(P)
    faces = read_faces(P)
    td = latest(case)
    ys, As = [], []
    for p in blades:
        s, n = B[p]
        _, S = face_geometry(pts, faces[s:s + n])
        ys.append(patch_values(td / "yPlus", p, n))
        As.append(np.linalg.norm(S, axis=1))
    y, A = np.concatenate(ys), np.concatenate(As)
    tq = torque_split(case)
    tot = sum(v["total"] for v in tq.values())
    visc = sum(v["viscous"] for v in tq.values())
    return dict(yplus_mean_area=float(np.sum(y * A) / A.sum()), yplus_min=float(y.min()), yplus_p5=float(np.percentile(y, 5)),
                yplus_p95=float(np.percentile(y, 95)), yplus_max=float(y.max()), share_area_loglaw_pct=float(100 * A[y > YLAM].sum() / A.sum()),
                n_faces=int(len(y)), field=str(td.relative_to(REPO)), viscous_share_pct=float(100 * visc / tot) if tot else None, torque=tq)


def main():
    rows = [r for r in csv.DictReader(open(ST / "results" / "speed_sweep_200mL.csv"))]
    R = {}
    for r in rows:
        case = REPO / r["source"].split(" ")[0]
        d = one(case)
        d.update(case=r["case"], heights=r["heights"], rpm=float(r["rpm"]), Np_total=float(r["Np_total"]), Np_lower=float(r["Np_lower"]),
                 Np_upper=float(r["Np_upper"]), Re=float(r["rpm"]) / 60 * D ** 2 / NU, status=r["status"], P_ratio=r.get("P_ratio"),
                 eps_surf=r.get("eps_surf"))
        d["Np_viscous"] = d["Np_total"] * d["viscous_share_pct"] / 100
        d["Np_pressure"] = d["Np_total"] - d["Np_viscous"]
        R[r["case"]] = d
        print(f"{r['case']}: y+ mean {d['yplus_mean_area']:.2f}, range {d['yplus_min']:.2f}-{d['yplus_max']:.1f}, log-law {d['share_area_loglaw_pct']:.1f} %, viscous {d['viscous_share_pct']:.1f} %", flush=True)
    (ST / "results" / "yplus_sweep.json").write_text(json.dumps(R, indent=1))
    write_md(R)


def fit_slope(x, y):
    return float(np.polyfit(np.log(x), np.log(y), 1)[0])


def write_md(R):
    L = ["# Speed sweep at 200 mL (step C, mesh 1.41): N_p and blade y⁺", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/yplus_sweep.py` from `results/speed_sweep_200mL.csv` (cases in "
         "`cases/sweep200/`; steady MRF k-ε, segment outline, pH probe, down-pumping, water 37 °C, 3000 iterations, mesh background "
         "scale 1.41). 350 rpm cases: the add-on of 2026-12-06. y⁺ from each case's final `yPlus` field on the blade faces of both "
         "impellers (area-weighted mean; face min, 5th and 95th percentiles, max). Torque split from the forces function objects "
         "(z moment, mean of the last 20 % of iterations). Model results only.", ""]
    for hk, hname in (("23.8/53.8", "baseline heights 23.8/53.8 mm"), ("17/47", "heights 17/47 mm")):
        S = sorted((d for d in R.values() if d["heights"] == hk), key=lambda d: d["rpm"])
        if not S:
            continue
        L += [f"## {hname}", "",
              "| rpm | Re | N_p total | N_p lower / upper | N_p pressure | N_p viscous | viscous share | blade y⁺ mean | y⁺ min – p5 – p95 – max | blade area with y⁺ > 11.53 | status |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for d in S:
            L.append(f"| {d['rpm']:.0f} | {d['Re']:.0f} | {d['Np_total']:.3f} | {d['Np_lower']:.3f} / {d['Np_upper']:.3f} | {d['Np_pressure']:.3f} | "
                     f"{d['Np_viscous']:.3f} | {d['viscous_share_pct']:.1f} % | {d['yplus_mean_area']:.2f} | {d['yplus_min']:.2f} – {d['yplus_p5']:.2f} – "
                     f"{d['yplus_p95']:.1f} – {d['yplus_max']:.1f} | {d['share_area_loglaw_pct']:.1f} % | {d['status']} |")
        lo, hi = S[0], S[-1]
        L += ["", f"150 → 650 rpm: N_p {lo['Np_total']:.2f} → {hi['Np_total']:.2f} ({(hi['Np_total'] / lo['Np_total'] - 1) * 100:+.0f} %); "
              f"pressure part {lo['Np_pressure']:.2f} → {hi['Np_pressure']:.2f} ({(hi['Np_pressure'] / lo['Np_pressure'] - 1) * 100:+.0f} %), viscous part "
              f"{lo['Np_viscous']:.2f} → {hi['Np_viscous']:.2f} ({(hi['Np_viscous'] / lo['Np_viscous'] - 1) * 100:+.0f} %); blade y⁺ mean "
              f"{lo['yplus_mean_area']:.1f} → {hi['yplus_mean_area']:.1f}; log-law share of the blade area {lo['share_area_loglaw_pct']:.0f} % → "
              f"{hi['share_area_loglaw_pct']:.0f} %. Log-log slopes vs Re: N_p {fit_slope([d['Re'] for d in S], [d['Np_total'] for d in S]):+.3f}, "
              f"pressure part {fit_slope([d['Re'] for d in S], [d['Np_pressure'] for d in S]):+.3f}, viscous part "
              f"{fit_slope([d['Re'] for d in S], [d['Np_viscous'] for d in S]):+.3f}.", ""]
    b = sorted((d for d in R.values() if d["heights"] == "23.8/53.8"), key=lambda d: d["rpm"])
    L += ["## Comparison with Miranda et al. (2026)", "",
          f"Miranda et al. report N_p flat above Re ≈ 2000 (fully turbulent). The whole sweep is above that: Re {b[0]['Re']:.0f} at 150 rpm to "
          f"{b[-1]['Re']:.0f} at 650 rpm. The model's N_p falls by {(1 - b[-1]['Np_total'] / b[0]['Np_total']) * 100:.0f} % over this range "
          f"({b[0]['Np_total']:.2f} → {b[-1]['Np_total']:.2f}), so the model does not reproduce the flat trend.", "",
          "What the torque split shows (baseline heights):",
          f"- **The pressure part of N_p is flat**: {b[0]['Np_pressure']:.2f} at 150 rpm, {b[-1]['Np_pressure']:.2f} at 650 rpm (log-log slope vs Re "
          f"{fit_slope([d['Re'] for d in b], [d['Np_pressure'] for d in b]):+.3f}), as Miranda et al. find for N_p as a whole.",
          f"- **The whole decline is in the viscous (skin-friction) part**: {b[0]['Np_viscous']:.2f} → {b[-1]['Np_viscous']:.2f}, slope "
          f"{fit_slope([d['Re'] for d in b], [d['Np_viscous'] for d in b]):+.2f} vs Re (close to a laminar-boundary-layer Re^-0.5 scaling). Its share of "
          f"N_p falls from {b[0]['viscous_share_pct']:.0f} % at 150 rpm to {b[-1]['viscous_share_pct']:.0f} % at 650 rpm.",
          f"- **Blade y⁺ is low**: area mean {b[0]['yplus_mean_area']:.1f} at 150 rpm to {b[-1]['yplus_mean_area']:.1f} at 650 rpm, max "
          f"{b[-1]['yplus_max']:.0f}. {100 - b[-1]['share_area_loglaw_pct']:.0f}–{100 - b[0]['share_area_loglaw_pct']:.0f} % of the blade area is below "
          "y⁺ 11.53, where the stepwise nutkWallFunction uses its laminar branch (ν_t,wall = 0). The wall shear is then the laminar "
          "ν ∂u/∂n from a first cell at y⁺ 2–5: the boundary layer is neither resolved (y⁺ ~ 1) nor wall-function modelled (y⁺ > 30).",
          "- Reading: a viscous share of 15–32 % is high for a pitched-blade impeller at these Re, where form drag usually dominates; "
          "the Re-dependent part of the model's N_p comes from this near-wall treatment, while the pressure part behaves as the "
          "measurements do. This is an interpretation of model output, not a measured split. Testing it needs a near-wall change "
          "(for example k-ω SST with the blade layer resolved to y⁺ ~ 1, or continuous wall-function blending) at two speeds: "
          "not run, because that changes the turbulence model / wall treatment and needs your decision.",
          "- Consequence for the gate: at 441 rpm the model's total N_p is 15 % below the paper with the probe (results/gate_v3.md); "
          "if the friction part is overpredicted, the pressure part is further below the paper than the total suggests.",
          "", "Notes: y⁺ is face-based at the final iteration (steady MRF). N_p from check_case_v3.py (both impellers; the shaft is not "
          "included). At 17/47 mm the viscous part falls the same way, and the pressure part also drops (−15 % from 150 to 650 rpm)."]
    L += ["", "Sparge tube: C (and S1, which uses C) keeps the original tube with its outlet at r = 8 mm. The two-phase work (F, its references and the one-way runs) moved the outlet to r = 20 mm on 2026-12-06 (results/sparger_move_proposal.md); the tube changes N_p by under 2 % (2026-11 bridge runs, studies/2026-11_geometry_sweep/results/bridge_splits_report.md: tube +1.7 %, outlet r 15 -> 8 mm +0.1 %)."]
    (ST / "results" / "speed_sweep_200mL.md").write_text("\n".join(L) + "\n")
    print("results/speed_sweep_200mL.md")


if __name__ == "__main__":
    if "--md-only" in sys.argv:
        write_md(json.loads((ST / "results" / "yplus_sweep.json").read_text()))
    else:
        main()
