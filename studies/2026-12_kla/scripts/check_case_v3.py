#!/usr/bin/env python3
"""v3 (studies/2026-12_kla): D, the pumping direction and the impeller height W from case.json (D 26.2 mm; up-pumping cases
must give F_z < 0 on both impellers); discharge angles measured W/2 + 1 mm below (down) or above (up) each impeller
centre instead of 5 mm (the v3 blades reach 5.9 mm). Otherwise as v2:
Checks and results for one converged steady case of the study (user item 4, 2026-11-20). Writes CASE/checks.json.

Checks (all must pass before a case is trusted):
  mesh         results/mesh_quality.csv flag of the case is not FAIL (WARN is kept, and carried as a mark)
  convergence  torque (each impeller), tank-mean |U| and tank-mean epsilon: change < 0.5 % over the last 20 % of
               iterations = |mean of the window's last 5 % - mean of its first 5 %| / |mean of the window's last 5 %|
               (impeller*Forces/*/moment.dat total_z; tankAverage volFieldValue.dat volAverage(mag(U)), (epsilon))
  energy       P_eps / P_shaft <= 1, P_eps = rho sum(eps V) at the latest iteration (rho of the case: 993.3 for
               37 C water), P_shaft = 2 pi N sum |M_z| (window mean; M_z already in real N m via rhoInf)
  pumping      F_z > 0 on both impellers (force.dat total_z, window mean): they pump down
  logs         no 'nan' / 'FOAM FATAL' in any log.*
  volume       |liquid volume error| <= 1 % (mesh_quality.csv)
Results: N_p lower / upper / total = 2 pi N |M_z| / (rho N^3 D^5) (window mean of the last 20 %), P_shaft, P_eps,
shaft torque, stream-function merging index M (scripts/loops_v3.py, latest iteration, impeller heights of the case),
disc M_disc, discharge angles from straight down below each impeller, y+ (mesh_quality.csv), wall time.
Usage: python3 check_case_v3.py CASE [--id ID] [--zimp 0.024 0.054]
"""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parents[1]
REPO = STUDY.parents[1]
sys.path.insert(0, str(REPO / "scripts" / "post"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import column, read_dat_named, read_internal, time_dirs, wall_time  # noqa: E402

D = 0.026


def window_change(y, frac=0.2, sub=0.05):
    n = len(y)
    w = y[int((1 - frac) * n):]
    k = max(3, int(sub * n))
    a, b = w[:k].mean(), w[-k:].mean()
    return abs(b - a) / abs(b) * 100 if b else float("nan"), w.mean()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--id")
    ap.add_argument("--zimp", nargs=2, type=float)
    a = ap.parse_args()
    case = Path(a.case).resolve()
    cid = a.id or case.name
    info = json.loads((case / "case.json").read_text()) if (case / "case.json").exists() else {}
    rho = info.get("rho", 993.3)
    rpm = abs(info.get("rpm", 300.0))
    N = rpm / 60
    global D
    D = info.get("D", D)
    pump = info.get("pump", "down")
    zimp = a.zimp or info.get("zimp") or [0.024, 0.054]
    res, fails, marks = dict(case=cid, theta=info.get("theta"), t=info.get("t"), w=info.get("w"), rho=rho, rpm=rpm,
                             planform=info.get("planform"), probe=info.get("probe"), pump=pump, zimp=zimp, D=D), [], []
    # mesh flag
    mq = {r["case"]: r for r in csv.DictReader(open(STUDY / "results" / "mesh_quality.csv"))} if (STUDY / "results" / "mesh_quality.csv").exists() else {}
    m = mq.get(cid, {})
    res["mesh_flag"] = m.get("flag", "missing")
    if res["mesh_flag"] == "FAIL":
        fails.append(f"mesh FAIL ({m.get('flag_reasons')})")
    elif res["mesh_flag"] == "WARN":
        marks.append(f"mesh WARN ({m.get('flag_reasons')})")
    elif res["mesh_flag"] == "missing":
        fails.append("no mesh_quality.csv row")
    # torque, forces
    conv = {}
    Mz = {}
    fos = [fo for fo in ("impellerLowerForces", "impellerUpperForces") if (case / "postProcessing" / fo).exists()]
    single = len(fos) == 1
    for fo in fos:
        nm, d = read_dat_named(case, fo, "moment.dat")
        ch, mean = window_change(d[:, column(nm, "total_z")])
        conv[f"torque_{fo[8:13].lower()}"] = ch
        Mz[fo] = mean
        nf, df = read_dat_named(case, fo, "force.dat")
        _, fz = window_change(df[:, column(nf, "total_z")])
        res[f"Fz_{fo[8:13].lower()}_N"] = fz
        if not (fz > 0 if pump == "down" else fz < 0):
            fails.append(f"{fo[8:13].lower()} impeller F_z = {fz:.3e} N (not pumping {pump})")
    nt, dt = read_dat_named(case, "tankAverage", "volFieldValue.dat")
    for key, col in (("mean_magU", "volAverage(mag(U))"), ("mean_eps", "volAverage(epsilon)")):
        ch, mean = window_change(dt[:, column(nt, col)])
        conv[key] = ch
        res[key] = mean
    res["convergence_pct"] = conv
    bad = [k for k, v in conv.items() if not v < 0.5]
    if bad:
        fails.append("not converged: " + ", ".join(f"{k} {conv[k]:.2f} %" for k in bad))
    res["iterations"] = int(d[-1, 0])
    # N_p, power
    res["Np_lower"] = 2 * math.pi * N * abs(Mz["impellerLowerForces"]) / (rho * N**3 * D**5)
    res["Np_upper"] = None if single else 2 * math.pi * N * abs(Mz["impellerUpperForces"]) / (rho * N**3 * D**5)
    res["Np_total"] = res["Np_lower"] + (res["Np_upper"] or 0.0)
    res["P_shaft_W"] = 2 * math.pi * N * sum(abs(v) for v in Mz.values())
    res["single_impeller"] = single
    td = time_dirs(case)[-1]
    V = read_internal(td / "V") if (td / "V").exists() else read_internal(case / "0" / "V")
    eps = read_internal(td / "epsilon")
    res["P_eps_W"] = rho * float(np.sum(eps * V))
    res["P_ratio"] = res["P_eps_W"] / res["P_shaft_W"]
    res["latest_time"] = td.name
    if not res["P_ratio"] <= 1:
        fails.append(f"P_eps/P_shaft = {res['P_ratio']:.3f} > 1")
    if (case / "postProcessing" / "shaftForces").exists():
        nm, d = read_dat_named(case, "shaftForces", "moment.dat")
        _, ms = window_change(d[:, column(nm, "total_z")])
        res["M_shaft_Nm"] = ms
        res["Np_shaft"] = 2 * math.pi * N * abs(ms) / (rho * N**3 * D**5)
    # logs
    badlog = []
    for lf in case.glob("log.*"):
        t = lf.read_text(errors="replace")
        if "FOAM FATAL" in t or re.search(r"\bnan\b", t, re.I):
            badlog.append(lf.name)
    if badlog:
        fails.append("nan / FOAM FATAL in " + ", ".join(badlog))
    # volume
    if m:
        res["V_err_pct"] = float(m["V_err_pct"])
        if abs(res["V_err_pct"]) > 1:
            fails.append(f"volume error {res['V_err_pct']:+.2f} %")
        for k in ("yplus_blades_avg", "yplus_blades_max", "yplus_walls_avg", "yplus_walls_max", "cells"):
            res[k] = m.get(k)
    # flow pattern
    if single:
        marks.append("single impeller: no merging index")
    try:
        if single:
            raise RuntimeError("skipped (single impeller)")
        import loops_v3 as L
        L.set_heights(*zimp)
        L.DISCH_DZ = info.get("W", 0.009) / 2 + 0.001
        L.PUMP = pump
        o = L.analyse(str(case), td.name, 36, D, N, [L.Z_MID - 0.007, L.Z_MID, L.Z_MID + 0.007])
        res["M_streamfunction"] = o["M"]
        res["M_disc_v2"] = o["M_disc"]
        res["disc_Fl"] = {str(k): -v[0] / (N * D**3) for k, v in o["disc"].items()}
        res["discharge_angle_lower_deg"] = o["disch"][0]["angle"]
        res["discharge_angle_upper_deg"] = o["disch"][1]["angle"]
    except Exception as e:  # noqa: BLE001
        marks.append(f"flow-pattern analysis failed: {e}")
    try:
        res["wall_time_h"] = wall_time(case) / 3600
    except Exception:  # noqa: BLE001
        res["wall_time_h"] = None
    res["status"] = "FAILED-CHECKS" if fails else ("OK-WARN" if marks else "OK")
    res["fails"], res["marks"] = fails, marks
    (case / "checks.json").write_text(json.dumps(res, indent=1, default=float))
    for k, v in res.items():
        print(f"{k:28s} {v}")


if __name__ == "__main__":
    main()
