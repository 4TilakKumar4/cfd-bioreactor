#!/usr/bin/env python3
"""surface_kl.py: surface mass-transfer coefficient per speed (user 2026-12-05, item 6a; KLA_PLAN_V2.md section 3.3).

  k_L,s = c_s sqrt(D) (eps/nu)^(1/4)          (eddy-cell / surface-renewal form, Lamont & Scott 1970)
  kLa_s = k_L,s A_s / V_L

Inputs
  results/speed_sweep_200mL.csv (step C): per case planform, rpm, eps_surf (area-weighted eps of the cell layer under the free
  surface, surface_turb.py), eps_surf_vol, status, source (case folder). A_s from the case's surface_turb.json (area_mm2, the
  meshed free-surface area); V_L 200 mL.
  AMI correction (optional): cases/ami/*_AMI/ami.json ratio_eps_surf_ami_steady (time-accurate / steady near-surface eps,
  volume means over the same layer; step D). Measured at 300 rpm only: applying it at other speeds assumes it does not
  depend on speed (stated in the output).
Constants: D_O2 = 3.05e-9 m2/s at 37 C (Xing et al. 2024), nu = 6.96e-7 m2/s (config/geometry_v3.yaml, water 37 C).
c_s is the calibration constant (S1, fit_s1.py). This script reports k_L,s / c_s and kLa_s / c_s (i.e. for c_s = 1), and the
values for a given --cs.

Usage: python3 surface_kl.py [--planform segment|ellipse] [--cs 1.0] [--csv PATH] [--ami PATH|none] [--out-prefix PATH]
Outputs: results/surface_kl.csv, results/surface_kl.md (or --out-prefix .csv/.md); importable table(...).
"""
import argparse
import csv
import json
import math
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
D_O2 = 3.05e-9
NU = 6.96e-7
V_L = 200e-6
CSV = ST / "results" / "speed_sweep_200mL.csv"


def gate_outline():
    g = ST / "results" / "gate_v3.json"
    return json.loads(g.read_text()).get("chosen") if g.exists() else None


def find_ami():
    c = sorted((ST / "cases" / "ami").glob("*_AMI/ami.json"), key=lambda p: p.stat().st_mtime)
    return c[-1] if c else None


def area_m2(row):
    src = row.get("source", "").split(" ")[0]
    for base in (REPO, ST.parents[1]):
        f = base / src / "surface_turb.json"
        if src and f.exists():
            return json.loads(f.read_text()).get("area_mm2", float("nan")) * 1e-6, str(f.relative_to(REPO))
    return float("nan"), "surface_turb.json not found"


def kl_per_cs(eps):
    return math.sqrt(D_O2) * (eps / NU) ** 0.25


def table(csv_path=CSV, planform=None, ami=None, cs=1.0):
    rows = list(csv.DictReader(open(csv_path)))
    planform = planform or gate_outline()
    ratio, ami_src = None, None
    if ami not in ("none", None) or (ami is None and find_ami()):
        p = Path(ami) if ami not in (None, "none") else find_ami()
        a = json.loads(p.read_text())
        ratio, ami_src = a.get("ratio_eps_surf_ami_steady"), str(p.relative_to(REPO)) if str(p).startswith(str(REPO)) else str(p)
    out = []
    for r in rows:
        if planform and r.get("planform") != planform:
            continue
        if r.get("heights", "23.8/53.8") != "23.8/53.8" or str(r.get("status", "")).startswith(("FAILED", "SKIPPED")):
            continue
        eps = float(r["eps_surf"])
        A, a_src = area_m2(r)
        kl = kl_per_cs(eps)
        d = dict(case=r["case"], planform=r["planform"], rpm=float(r["rpm"]), eps_surf=eps, eps_surf_vol=float(r.get("eps_surf_vol", "nan")),
                 A_s_m2=A, A_source=a_src, kLs_per_cs=kl, kLas_per_cs_h=kl * A / V_L * 3600, status=r.get("status"))
        d["kLs"] = cs * kl
        d["kLas_h"] = cs * d["kLas_per_cs_h"]
        if ratio:
            d["ami_ratio_eps"] = ratio
            d["kLs_per_cs_ami"] = kl * ratio ** 0.25
            d["kLas_per_cs_h_ami"] = d["kLas_per_cs_h"] * ratio ** 0.25
            d["kLas_h_ami"] = cs * d["kLas_per_cs_h_ami"]
        out.append(d)
    out.sort(key=lambda d: d["rpm"])
    return out, dict(planform=planform, ami_ratio=ratio, ami_source=ami_src, cs=cs, csv=str(Path(csv_path)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--planform")
    ap.add_argument("--cs", type=float, default=1.0)
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--ami", help="ami.json path, or 'none' (default: newest cases/ami/*_AMI/ami.json if any)")
    ap.add_argument("--out-prefix", default=str(ST / "results" / "surface_kl"))
    a = ap.parse_args()
    if not Path(a.csv).exists():
        raise SystemExit(f"{a.csv} does not exist yet (step C writes it)")
    T, meta = table(a.csv, a.planform, a.ami, a.cs)
    if not T:
        raise SystemExit(f"no usable rows for planform {meta['planform']} in {a.csv}")
    keys = list(T[0].keys())
    with open(a.out_prefix + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(T)
    L = ["# Surface mass-transfer coefficient per speed (item 6a)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/surface_kl.py` from `{Path(a.csv).name}` ({meta['planform']} outline, "
         "baseline heights, 200 mL). k_L,s = c_s √D (ε/ν)^¼ with D = 3.05e-9 m²/s, ν = 6.96e-7 m²/s; ε = area-weighted ε of the "
         "cell layer under the free surface (steady MRF k-ε); kLa_s = k_L,s A_s / V_L with the meshed surface area and V_L = 200 mL. "
         "c_s is not calibrated yet (S1): values are per unit c_s. Model output only.", ""]
    if meta["ami_ratio"]:
        L += [f"AMI correction: ε × {meta['ami_ratio']:.3f} (near-surface ε, AMI / steady, `{meta['ami_source']}`; measured at 300 rpm "
              f"only, assumed speed-independent) -> k_L,s × {meta['ami_ratio'] ** 0.25:.3f}.", ""]
    else:
        L += ["AMI correction: not available yet (step D has not produced ami.json).", ""]
    L += ["| rpm | ε_surf (m²/s³) | A_s (cm²) | k_L,s / c_s (m/s) | kLa_s / c_s (h⁻¹) | with AMI ratio: k_L,s / c_s | kLa_s / c_s (h⁻¹) |",
          "|---|---|---|---|---|---|---|"]
    for d in T:
        L.append(f"| {d['rpm']:.0f} | {d['eps_surf']:.3g} | {d['A_s_m2'] * 1e4:.2f} | {d['kLs_per_cs']:.3e} | {d['kLas_per_cs_h']:.3f} | "
                 + (f"{d['kLs_per_cs_ami']:.3e} | {d['kLas_per_cs_h_ami']:.3f} |" if "kLs_per_cs_ami" in d else "- | - |"))
    L += ["", "Cases: " + ", ".join(f"`{d['case']}`" for d in T) + "; A_s from each case's surface_turb.json."]
    Path(a.out_prefix + ".md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
