#!/usr/bin/env python3
"""ra_check.py: does fix attempt 1 (air residualAlpha 1e-6 -> 1e-4, + limitTemperature on air) change the dilute gas field?
(user 2026-12-06 ~12:00; mean holdup is only ~4e-4, so residualAlpha 1e-4 is not negligible a priori.)

  setup  copy cases/twophase/mesh4_s071_2p (original settings) at its 0.2 s state -> cases/twophase/mesh4_s071_2p_racheck:
         processor*/0.2 + constant + system + 0.orig etc.; no later times, no logs, no postProcessing; apply fix 1.
  run    0.2 -> 0.3 s on 4 ranks (same decomposition as the original), watcher + heartbeat (twophase_v3.run).
  compare  original 0.2 -> 0.3 s (same start state, residualAlpha 1e-6) vs the check run:
         holdup (tankAverage: window mean and value at 0.3 s), gas balance over the window (gas in tank at 0.3 s, gas in and out
         over 0.2-0.3 s from spargerGas / topGas), alpha and a by height at 0.3 s (2 mm bins, bins holding >= 2 % of the gas),
         tank-mean a at 0.3 s. FLAG if any of holdup (mean, 0.3 s), gas in tank at 0.3 s, tank-mean a, or a bin differs by > 5 %.
Outputs: results/residual_alpha_check.md and .json ("flag": bool, "use_residualAlpha_air": 1e-4 or 1e-6).
Usage: python3 ra_check.py setup|run|compare|all
"""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import twophase_v3 as T  # noqa: E402
from foamio import read_internal  # noqa: E402

ORIG = ST / "cases" / "twophase" / "mesh4_s071_2p"
CHK = ST / "cases" / "twophase" / "mesh4_s071_2p_racheck"
T0, T1, TOL = 0.2, 0.3, 5.0


def setup():
    if CHK.exists():
        raise SystemExit(f"{CHK} exists")
    CHK.mkdir()
    for n in ("constant", "system", "0.orig", "0.init", "Allrun", "Allclean", "case.json", "README.md"):
        s = ORIG / n
        if s.is_dir():
            shutil.copytree(s, CHK / n)
        elif s.exists():
            shutil.copy2(s, CHK / n)
    for pdir in sorted(ORIG.glob("processor*")):
        d = CHK / pdir.name
        d.mkdir()
        shutil.copytree(pdir / "constant", d / "constant")
        shutil.copytree(pdir / "0.2", d / "0.2")
    # the original's settings first (copied constant/system may already hold fix 1 if attempt 1 changed them): reset, then apply
    pp = CHK / "constant" / "phaseProperties"
    import re
    txt = re.sub(r"residualAlpha\s+0\.0001;\s*// fix attempt 1 \(was 1e-6\)", "residualAlpha   1e-6;", pp.read_text())
    pp.write_text(txt)
    (CHK / "system" / "fvOptions").unlink(missing_ok=True)
    js = json.loads((CHK / "case.json").read_text())
    js.pop("fix1", None)
    js.pop("stop_rule", None)
    js["note"] = "residualAlpha check (ra_check.py): original 0.2 s state rerun to 0.3 s with fix 1"
    (CHK / "case.json").write_text(json.dumps(js, indent=1))
    T.apply_fix1(CHK)
    print(f"set up {CHK}")


def run():
    return T.run(CHK, T1, heartbeat=T.beat(CHK, T1))


def window(case, fo, fname, colname, lo, hi):
    d = T.read_mon(case, fo, fname)
    t, y = d["Time"], T.col(d, colname)
    m = (t > lo + 1e-9) & (t <= hi + 1e-9)
    return t[m], y[m]


def profile(case, td, V, z, edges):
    al = read_internal(case / td / "alpha.air")
    d = read_internal(case / td / "d.air") if (case / td / "d.air").exists() else T.D_B0
    d = np.full_like(al, float(d)) if np.size(d) == 1 else d
    idx = np.clip(np.digitize(z, edges) - 1, 0, len(edges) - 2)
    Vb = np.bincount(idx, weights=V, minlength=len(edges) - 1)
    g = np.bincount(idx, weights=al * V, minlength=len(edges) - 1)
    a = np.bincount(idx, weights=6 * al / d * V, minlength=len(edges) - 1)
    return g / np.maximum(Vb, 1e-30), a / np.maximum(Vb, 1e-30), g, float(np.sum(6 * al / d * V) / V.sum())


def compare():
    import subprocess
    subprocess.run(["openfoam", "-c", "reconstructPar -newTimes > log.reconstructPar.check 2>&1"], cwd=CHK)
    R = {}
    for tag, case in (("original (residualAlpha 1e-6)", ORIG), ("fix 1 (residualAlpha 1e-4 + T limit)", CHK)):
        th, h = window(case, "tankAverage", "volFieldValue.dat", "alpha.air", T0, T1)
        tg, vg = window(case, "gasVolume", "volFieldValue.dat", "alpha.air", T0, T1)
        ts, qi = window(case, "spargerGas", "surfaceFieldValue.dat", "alphaPhi.air", T0, T1)
        tt, qo = window(case, "topGas", "surfaceFieldValue.dat", "alphaPhi.air", T0, T1)
        R[tag] = dict(t_last=float(th[-1]), holdup_mean=float(np.mean(h)), holdup_end=float(h[-1]), V_gas_end_mm3=float(vg[-1] * 1e9),
                      gas_in_mm3=float(np.trapezoid(-qi, ts) * 1e9), gas_out_mm3=float(np.trapezoid(qo, tt) * 1e9),
                      V_gas_change_mm3=float((vg[-1] - vg[0]) * 1e9))
    ref = ORIG / "0.3"
    V = read_internal(ref / "V")
    z = read_internal(ref / "Cz")
    edges = np.arange(0.0, z.max() + 2e-3, 2e-3)
    a0, A0, g0, at0 = profile(ORIG, "0.3", V, z, edges)
    a1, A1, g1, at1 = profile(CHK, "0.3", V, z, edges)
    keys = list(R)
    R[keys[0]]["a_tank_0p3"], R[keys[1]]["a_tank_0p3"] = at0, at1
    big = g0 >= 0.02 * g0.sum()
    bins = [dict(z_lo_mm=edges[i] * 1e3, alpha_orig=a0[i], alpha_fix1=a1[i], a_orig=A0[i], a_fix1=A1[i],
                 diff_pct=100 * (A1[i] / A0[i] - 1) if A0[i] else None, counted=bool(big[i])) for i in range(len(edges) - 1)]
    d = {q: 100 * (R[keys[1]][q] / R[keys[0]][q] - 1) for q in ("holdup_mean", "holdup_end", "V_gas_end_mm3", "a_tank_0p3")}
    bin_max = max((abs(b["diff_pct"]) for b in bins if b["counted"] and b["diff_pct"] is not None), default=0.0)
    flag = any(abs(v) > TOL for v in d.values()) or bin_max > TOL
    out = dict(generated=datetime.now().isoformat(timespec="minutes"), window_s=[T0, T1], runs=R, diff_pct=d, bin_max_abs_diff_pct=bin_max,
               flag=flag, use_residualAlpha_air=1e-6 if flag else 1e-4, bins=bins)
    (ST / "results" / "residual_alpha_check.json").write_text(json.dumps(out, indent=1, default=float))
    L = ["# Fix attempt 1: does air residualAlpha 1e-4 change the dilute gas field? (F 300 rpm, 0.2–0.3 s)", "",
         f"Generated {out['generated']} by `scripts/ra_check.py`. Same start state (the original run at 0.2 s, 4 ranks, same "
         "decomposition), run to 0.3 s once with the original settings (residualAlpha 1e-6; `cases/twophase/mesh4_s071_2p`, the run "
         "that later diverged at 0.388 s) and once with fix 1 (residualAlpha 1e-4 + limitTemperature on air 300–320 K; "
         "`cases/twophase/mesh4_s071_2p_racheck`). Flag rule (user): any difference > 5 %. Model vs model.", "",
         f"**{'FLAG: the fix changes the gas field by more than 5 % -> production uses residualAlpha 1e-6 (keeps the temperature limit)' if flag else 'No difference above 5 % -> production keeps residualAlpha 1e-4'}.**", "",
         "| quantity | original | fix 1 | difference |", "|---|---|---|---|"]
    lab = dict(holdup_mean="holdup, mean over 0.2–0.3 s", holdup_end="holdup at 0.3 s", V_gas_end_mm3="gas in tank at 0.3 s (mm³)",
               a_tank_0p3="tank-mean a at 0.3 s (m²/m³)")
    for q, nm in lab.items():
        L.append(f"| {nm} | {R[keys[0]][q]:.4g} | {R[keys[1]][q]:.4g} | {d[q]:+.2f} % |")
    for q, nm in (("gas_in_mm3", "gas in over the window (mm³)"), ("gas_out_mm3", "gas out at the top over the window (mm³)"),
                  ("V_gas_change_mm3", "change of gas in tank (mm³)")):
        L.append(f"| {nm} | {R[keys[0]][q]:.4g} | {R[keys[1]][q]:.4g} | {100 * (R[keys[1]][q] / R[keys[0]][q] - 1) if R[keys[0]][q] else float('nan'):+.2f} % (not in the rule) |")
    L += ["", f"α and a by height at 0.3 s (2 mm bins; bins holding ≥ 2 % of the gas count for the rule; largest difference there "
          f"{bin_max:.2f} %):", "", "| z (mm) | α original | α fix 1 | a original | a fix 1 | difference | counted |", "|---|---|---|---|---|---|---|"]
    for b in bins:
        if b["alpha_orig"] > 0:
            dtxt = "-" if b["diff_pct"] is None else f"{b['diff_pct']:+.1f} %"
            L.append(f"| {b['z_lo_mm']:.0f}–{b['z_lo_mm'] + 2:.0f} | {b['alpha_orig']:.2e} | {b['alpha_fix1']:.2e} | {b['a_orig']:.3g} | "
                     f"{b['a_fix1']:.3g} | {dtxt} | {'yes' if b['counted'] else ''} |")
    L += ["", "The gas out at the top is small this early (the plume has only just reached the surface), so its relative "
          "difference is noisy and is reported, not used. Over a 0.1 s window the differences mix the residualAlpha effect with "
          "run-to-run chaos of the transient; a small difference is evidence that the fix does not bias the dilute field."]
    (ST / "results" / "residual_alpha_check.md").write_text("\n".join(L) + "\n")
    print(("FLAG" if flag else "OK") + f": {d}, bins max {bin_max:.2f} %")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("setup", "all"):
        setup()
    if cmd in ("run", "all"):
        rc = run()
        if rc:
            raise SystemExit(f"run rc {rc}")
    if cmd in ("compare", "all"):
        compare()
