#!/usr/bin/env python3
"""oneway_check.py: one-way bubble model vs the two-phase run F at the same speed, and the plan's 15 % rule (user 2026-12-06).

Both models run on the same mesh (the mesh-0.71 single-phase source case), so cells match one to one.
  two-phase F : cases/twophase/<src>_2p, fields alpha.air and d.air (or d from p, isothermal) written in F's averaging window
                (twophase.json avg_window_s, the stop rule's last two 0.25 s windows; reconstructed by twophase_v3.analyse).
  one-way     : cases/bubble_oneway/<src>_1way, alpha written in its last 1 s (bubble.json fields_used), d_b fixed (3 mm).
Sparger-outlet cells: the cells where the one-way time-mean alpha exceeds 1 (gas held at the outlet by the forced inflow and
the hindered slip; an artefact of the linear transport). "Without the outlet cells" removes the SAME cells from both models.
Quantities: holdup = volume-mean alpha over the liquid domain; a = 6 alpha / d volume-mean; both whole tank and without the
outlet cells; and alpha and a in 2 mm height bins (with and without the outlet cells).
15 % rule (plan "Final Plan - Reproducing Xu 2017 kLa with Headspace", Mon 7: one-way validated within 15 % or F at 400 rpm
is queued). Applied here conservatively: PASS only if holdup AND a agree within 15 % both for the whole tank and without the
outlet cells (four comparisons); the height profiles are reported but not part of the rule.
Outputs: results/bubble_oneway_compare.md and .json ({"rule": {"pass": bool, "summary": str}, ...}). Model vs model only.
Usage: python3 oneway_check.py cases/twophase/mesh4_s071_2p [--oneway cases/bubble_oneway/mesh4_s071_1way]
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
from foamio import read_internal  # noqa: E402
import twophase_v3 as T  # noqa: E402

TOL = 15.0
BIN = 2e-3


def rel(p):
    p = Path(p).resolve()
    return str(p.relative_to(REPO)) if str(p).startswith(str(REPO)) else str(p)


def latest_src(src):
    tds = [p for p in Path(src).iterdir() if p.is_dir() and p.name.replace(".", "").isdigit() and (p / "C").exists()]
    return max(tds, key=lambda p: float(p.name))


def two_phase(case):
    tj = json.loads((case / "twophase.json").read_text()) if (case / "twophase.json").exists() else {}
    tds = T.time_dirs(case)
    if tj.get("avg_window_s"):
        lo = tj["avg_window_s"][0] - 1e-9
        tds = [p for p in tds if float(p.name) >= lo]
    tds = [p for p in tds if (p / "alpha.air").exists()] or [p for p in T.time_dirs(case) if (p / "alpha.air").exists()][-1:]
    al, a = [], []
    for td in tds:
        x = read_internal(td / "alpha.air")
        if (td / "d.air").exists():
            d = read_internal(td / "d.air")
            d = np.full_like(x, float(d)) if np.ndim(d) == 0 or np.size(d) == 1 else d
        else:
            d = T.D_B0 * (T.P0 / read_internal(td / "p")) ** (1 / 3)
        al.append(x)
        a.append(6 * x / d)
    return np.mean(al, axis=0), np.mean(a, axis=0), [p.name for p in tds], tj


def one_way(dest):
    B = json.loads((dest / "bubble.json").read_text())
    info = json.loads((dest / "bubble_case.json").read_text())
    al = np.mean([read_internal(dest / t / "alpha") for t in B["fields_used"]], axis=0)
    return al, 6 * al / info["d_b"], B["fields_used"], B, info


def stats(al, a, V, keep):
    Vk = V[keep].sum()
    return dict(holdup=float(np.sum(al[keep] * V[keep]) / Vk), a=float(np.sum(a[keep] * V[keep]) / Vk))


def profile(z, V, al, a, keep, edges):
    idx = np.clip(np.digitize(z, edges) - 1, 0, len(edges) - 2)
    w = V * keep
    Vb = np.bincount(idx, weights=w, minlength=len(edges) - 1)
    return (np.bincount(idx, weights=al * w, minlength=len(edges) - 1) / np.maximum(Vb, 1e-30),
            np.bincount(idx, weights=a * w, minlength=len(edges) - 1) / np.maximum(Vb, 1e-30), Vb)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case2p")
    ap.add_argument("--oneway")
    ap.add_argument("--out-prefix", default=str(ST / "results" / "bubble_oneway_compare"))
    a_ = ap.parse_args()
    case = Path(a_.case2p).resolve()
    ci = json.loads((case / "case.json").read_text())
    rpm = int(round(float(ci.get("rpm", 300))))
    src = Path(ci["src"]) if Path(ci["src"]).is_absolute() else ST / ci["src"]
    dest = Path(a_.oneway).resolve() if a_.oneway else ST / "cases" / "bubble_oneway" / f"{src.name}_1way"
    alF, aF, tF, FJ = two_phase(case)
    alB, aB, tB, BJ, binfo = one_way(dest)
    ref = latest_src(src)
    z = T.read_cc_z(ref / "C")
    V = read_internal(ref / "V")
    if not (len(alF) == len(alB) == len(V)):
        raise SystemExit(f"cell counts differ: F {len(alF)}, one-way {len(alB)}, source {len(V)}: not the same mesh")
    outlet = alB > 1.0
    # user 2026-12-07: also without F's trapped cells (time-mean alpha > 0.3) and F's inlet cells (owner cells of the sparger faces)
    inlet = np.zeros_like(V, bool)
    inlet[T.inlet_cells(case)] = True
    trap = (alF > T.TRAP_ALPHA) & ~inlet
    excl = outlet | inlet | trap
    allc, keep = np.ones_like(V, bool), ~excl
    S = {}
    for tag, mask in (("whole tank", allc), ("without outlet, inlet and trapped cells", keep)):
        f_, b_ = stats(alF, aF, V, mask), stats(alB, aB, V, mask)
        S[tag] = dict(F=f_, oneway=b_, ratio_holdup=b_["holdup"] / f_["holdup"], ratio_a=b_["a"] / f_["a"])
    checks = [(t, q, 100 * (S[t][f"ratio_{q}"] - 1)) for t in S for q in ("holdup", "a")]
    ok = all(abs(d) <= TOL for _, _, d in checks)
    worst = max(checks, key=lambda c: abs(c[2]))
    summary = (f"one-way {'PASSES' if ok else 'FAILS'} the 15 % rule: " + ", ".join(f"{q} {t} {d:+.0f} %" for t, q, d in checks)
               + ("" if ok else f" (worst: {worst[1]} {worst[0]} {worst[2]:+.0f} %)"))
    if rpm == 300:  # rule of 2026-12-06 (F 400 on a failed 300 rpm check); at 500 rpm the ratio check decides (user 2026-12-07)
        summary += " -> F 400 rpm not needed" if ok else " -> F 400 rpm runs"
    H = float(z.max()) + 1e-3
    edges = np.arange(0.0, H + BIN, BIN)
    prof = []
    pF, pB = profile(z, V, alF, aF, allc, edges), profile(z, V, alB, aB, allc, edges)
    qF, qB = profile(z, V, alF, aF, keep, edges), profile(z, V, alB, aB, keep, edges)
    for i in range(len(edges) - 1):
        if pF[2][i] <= 0:
            continue
        prof.append(dict(z_lo_mm=edges[i] * 1e3, z_hi_mm=edges[i + 1] * 1e3,
                         alpha_F=pF[0][i], alpha_1way=pB[0][i], a_F=pF[1][i], a_1way=pB[1][i],
                         alpha_F_excl=qF[0][i], alpha_1way_excl=qB[0][i], a_F_excl=qF[1][i], a_1way_excl=qB[1][i],
                         outlet_cells=int(np.sum(excl & (np.clip(np.digitize(z, edges) - 1, 0, len(edges) - 2) == i)))))
    gas_out_F = float(np.sum((alF * V)[excl]) / np.sum(alF * V) * 100)
    gas_out_B = float(np.sum((alB * V)[excl]) / np.sum(alB * V) * 100)
    R = dict(generated=datetime.now().isoformat(timespec="minutes"), rpm=rpm, two_phase=rel(case), one_way=rel(dest), source=rel(src),
             fields_F=tF, fields_1way=tB, F_avg_window_s=FJ.get("avg_window_s"), F_holdup_monitor=FJ.get("holdup_mean_window"),
             F_a_tank_json=FJ.get("a_tank_m2_m3"), n_outlet_cells=int(outlet.sum()), n_inlet_cells=int(inlet.sum()), n_trapped_cells=int(trap.sum()), n_excluded=int(excl.sum()), gas_share_outlet_cells_pct=dict(F=gas_out_F, oneway=gas_out_B),
             summary=S, profile=prof, rule=dict(tol_pct=TOL, pass_=ok, summary=summary, checks=[dict(region=t, quantity=q, diff_pct=d) for t, q, d in checks]))
    R["rule"]["pass"] = ok
    Path(a_.out_prefix + ".json").write_text(json.dumps(R, indent=1, default=float))
    f = lambda x, s="{:.3g}": "-" if x is None else s.format(x)  # noqa: E731
    L = [f"# One-way bubble model vs the two-phase run F at {rpm} rpm (15 % rule)", "",
         f"Generated {R['generated']} by `scripts/oneway_check.py`. Two-phase `{R['two_phase']}` (fields {', '.join(tF)} s; "
         f"F's averaging window {f(FJ.get('avg_window_s'), '{}')}); one-way `{R['one_way']}` (fields {', '.join(tB)} s). Same mesh and "
         f"source flow (`{R['source']}`), 10 mL/min. d: F's d.air field (pressure-dependent, 3 mm at 1 bar); one-way fixed "
         f"{binfo['d_b'] * 1e3:g} mm. Both are model results: F is the reference for the one-way model, not measured data.", "",
         f"Excluded cells ({int(excl.sum())}): one-way outlet cells (time-mean α > 1: {int(outlet.sum())}), F's inlet cells (owner cells of "
         f"the sparger faces: {int(inlet.sum())}) and F's trapped cells (time-mean α > {T.TRAP_ALPHA}, not inlet: {int(trap.sum())}). They "
         f"hold {gas_out_B:.1f} % of the one-way gas and {gas_out_F:.1f} % of F's gas. 'Without' removes the same cells from both models.", "",
         "## 15 % rule", "",
         f"**{summary}.**", "",
         "Rule (plan, Mon 7: one-way within 15 % of F, otherwise F at 400 rpm is queued), applied conservatively: holdup and a must "
         "both agree within 15 %, for the whole tank and without the excluded (outlet, inlet, trapped) cells.", "",
         "| region | holdup F | holdup one-way | one-way / F | a F (m²/m³) | a one-way (m²/m³) | one-way / F |", "|---|---|---|---|---|---|---|"]
    for t, s in S.items():
        L.append(f"| {t} | {s['F']['holdup']:.3e} | {s['oneway']['holdup']:.3e} | {s['ratio_holdup']:.3f} | {s['F']['a']:.3g} | "
                 f"{s['oneway']['a']:.3g} | {s['ratio_a']:.3f} |")
    L += ["", f"(F holdup from its tank monitor over the window: {f(FJ.get('holdup_mean_window'), '{:.3e}')}; from the fields above "
          "the value can differ slightly because only the written times are averaged.)", "",
          "## By height (2 mm bins)", "",
          "| z (mm) | α F | α one-way | a F | a one-way | ratio a | α F (excl.) | α one-way (excl.) | a F (excl.) | a one-way (excl.) | ratio a (excl.) | excluded cells |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rr = lambda x, y: "-" if not y else f"{x / y:.2f}"  # noqa: E731
    for p in prof:
        L.append(f"| {p['z_lo_mm']:.0f}–{p['z_hi_mm']:.0f} | {p['alpha_F']:.2e} | {p['alpha_1way']:.2e} | {p['a_F']:.3g} | {p['a_1way']:.3g} | "
                 f"{rr(p['a_1way'], p['a_F'])} | {p['alpha_F_excl']:.2e} | {p['alpha_1way_excl']:.2e} | {p['a_F_excl']:.3g} | "
                 f"{p['a_1way_excl']:.3g} | {rr(p['a_1way_excl'], p['a_F_excl'])} | {p['outlet_cells'] or ''} |")
    L += ["", "Notes:", "- The one-way model has no gas-liquid momentum coupling and a fixed d_b; F (two-way, Euler-Euler) also changes "
          "the liquid flow. A pass means the one-way model can stand in for F at the other conditions within 15 % on these quantities.",
          "- The outlet cells are defined from the one-way field; F has no α > 1 cells (its α ≤ 1 by construction)."]
    Path(a_.out_prefix + ".md").write_text("\n".join(L) + "\n")
    print(summary)


if __name__ == "__main__":
    main()
