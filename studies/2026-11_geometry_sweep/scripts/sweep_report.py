#!/usr/bin/env python3
"""Sweep analysis (GEOMETRY_SWEEP.md 3.3, user items 3 and 5) -> results/geometry_sweep_report.md (sweep part),
results/mesh_quality_report.md, results/candidates.json, figures in results/figures/sweep/.

1. Sanity pass: check_case_v2.py is rerun on every completed sweep case (mesh not FAIL, convergence < 0.5 %,
   P_eps/P_shaft <= 1, F_z > 0, no nan/FATAL, volume within +-1 %); blade_sweep.csv is updated from the fresh checks.
2. Main effects (mean N_p at each level) and interactions (theta x w at each t; theta x t; t x w).
3. Response surfaces on coded variables x in [-1, 1]: a full quadratic (least squares) and a Gaussian process
   (squared-exponential ARD kernel + noise, hyperparameters by maximum marginal likelihood, scipy). Fit quality: R^2
   and leave-one-out RMSE (quadratic: PRESS via the hat matrix; GP: closed-form LOO).
4. Matching sets: cases within +-5 % of 1.34 and of 1.47 (total N_p), and the share of the (theta, t, w) box the fits
   put in each band; iso-curves N_p = 1.34 and 1.47 in (theta, w) at each t (both fits).
5. Outlier check: each N_p against its neighbours at the same (t, w): linear interpolation between the adjacent theta
   values (end points: extrapolation from the two nearest); |deviation| > 5 % is flagged. Each flag is investigated
   with its leave-one-out residual against the quadratic surface (fitted to all other cases): only a case that also
   breaks the surface is called a likely outlier; its mesh quality and convergence are listed.
6. Mesh-quality report: the table of all cases, distributions across the sweep, and N_p against max non-orthogonality
   and against the skewed-face count (WARN cases marked in every table).
7. Candidates (user rule): within +-5 % of 1.34, mesh PASS, converged, P_eps/P_shaft <= 1; spread: the smallest and the
   largest matching theta, then up to two more with a different w. If fewer than two match, the four closest to 1.34.
Usage: python3 sweep_report.py
"""
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402

ST = G.STUDY
FIG = ST / "results" / "figures" / "sweep"
TARGETS = (1.34, 1.47)
LEV = G.CFG["blades_ear"]
THS, TS, WS = LEV["theta_deg"]["levels"], [t * 1e3 for t in LEV["t"]["levels"]], LEV["w_over_D"]["levels"]
BOX = np.array([[min(THS), max(THS)], [min(TS), max(TS)], [min(WS), max(WS)]])


def code(X):
    return 2 * (X - BOX[:, 0]) / (BOX[:, 1] - BOX[:, 0]) - 1


def quad_terms(Xc):
    x1, x2, x3 = Xc.T
    return np.column_stack([np.ones(len(Xc)), x1, x2, x3, x1 * x1, x2 * x2, x3 * x3, x1 * x2, x1 * x3, x2 * x3])


def fit_quad(X, y):
    A = quad_terms(code(X))
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    Hm = A @ np.linalg.pinv(A.T @ A) @ A.T
    res = y - A @ beta
    loo = res / (1 - np.diag(Hm))
    return beta, dict(R2=1 - res.var() / y.var(), loo_rmse=float(np.sqrt(np.mean(loo**2))), loo_max=float(np.abs(loo).max()), loo=loo)


def gp_fit(X, y):
    Xc = code(X)
    mu, sd = y.mean(), y.std()
    z = (y - mu) / sd

    def K(A, B, p):
        ls, sf = np.exp(p[:3]), np.exp(p[3])
        d2 = (((A[:, None, :] - B[None, :, :]) / ls) ** 2).sum(-1)
        return sf**2 * np.exp(-0.5 * d2)

    def nll(p):
        Kxx = K(Xc, Xc, p) + (np.exp(p[4]) ** 2 + 1e-8) * np.eye(len(z))
        try:
            L = np.linalg.cholesky(Kxx)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(L.T, np.linalg.solve(L, z))
        return 0.5 * z @ a + np.log(np.diag(L)).sum()
    best = None
    for p0 in ([0, 0, 0, 0, -3], [0.5, 1, 0.5, 0, -4], [-0.5, 0.5, -0.5, 0.3, -2]):
        r = minimize(nll, np.array(p0, float), method="L-BFGS-B", bounds=[(-3, 3)] * 3 + [(-3, 3), (-8, 0)])
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    Kxx = K(Xc, Xc, p) + (np.exp(p[4]) ** 2 + 1e-8) * np.eye(len(z))
    Ki = np.linalg.inv(Kxx)
    alpha = Ki @ z
    loo = (alpha / np.diag(Ki)) * sd                  # closed-form LOO residuals
    pred = lambda Xn: mu + sd * (K(code(Xn), Xc, p) @ alpha)  # noqa: E731
    return pred, dict(lengthscales_coded=np.exp(p[:3]).round(3).tolist(), noise_sd=float(np.exp(p[4]) * sd),
                      loo_rmse=float(np.sqrt(np.mean(loo**2))), loo_max=float(np.abs(loo).max()))


def main():
    global FIG
    test = "--test" in sys.argv                  # test mode: no rechecks, no CSV write, outputs to the scratch folder
    out_dir = Path(sys.argv[sys.argv.index("--test") + 1]) if test else ST / "results"
    if test:
        FIG = out_dir / "figures" / "sweep"
    FIG.mkdir(parents=True, exist_ok=True)
    import os
    csv_path = Path(os.environ["SWEEP_CSV"]) if (test and os.environ.get("SWEEP_CSV")) else ST / "results" / "blade_sweep.csv"
    allrows = list(csv.DictReader(open(csv_path)))
    rows = [r for r in allrows if r.get("height_mm", "") in ("", "24")]          # 24/54 mm sweep only (17/47 rows kept on write-back)
    other = [r for r in allrows if not (r.get("height_mm", "") in ("", "24"))]
    mq = {r["case"]: r for r in csv.DictReader(open(ST / "results" / "mesh_quality.csv"))}
    # 1. sanity pass
    san = []
    for r in rows:
        case = ST / "cases" / "sweep" / r["id"]
        if r["checks_status"] in ("FAILED", "SKIPPED") or not (case / "checks.json").exists():
            continue
        if test:
            continue
        subprocess.run([sys.executable, str(ST / "scripts" / "check_case_v2.py"), str(case), "--id", r["id"]],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        c = json.loads((case / "checks.json").read_text())
        r.update(checks_status=c["status"], converged="yes" if all(v < 0.5 for v in c["convergence_pct"].values()) else "no",
                 P_ratio=f"{c['P_ratio']:.4f}", Np_total=f"{c['Np_total']:.5f}", Np_lower=f"{c['Np_lower']:.5f}",
                 Np_upper=f"{c['Np_upper']:.5f}", notes="; ".join(c["fails"] + c["marks"]))
        san.append((r["id"], c["status"], c["fails"], c["marks"]))
    if not test:
        with open(ST / "results" / "blade_sweep.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(allrows[0].keys()))
            w.writeheader()
            w.writerows(rows + other)
    ok = [r for r in rows if r["checks_status"] in ("OK", "OK-WARN")]
    X = np.array([[float(r["theta"]), float(r["t_mm"]), float(r["w"])] for r in ok])
    y = np.array([float(r["Np_total"]) for r in ok])
    o = ["## Blade sweep: elephant-ear blades on the B2 hardware (200 mL, 300 rpm, 37 °C water)\n",
         f"Generated by `scripts/sweep_report.py` from `results/blade_sweep.csv` (one row per case; the checks are those of "
         f"`scripts/check_case_v2.py`, rerun on every case for the sanity pass). {len(rows)} cases in the CSV, {len(ok)} "
         "completed with all checks passed. N_p = total of both impellers. Nothing here is validated.\n"]
    # sweep table
    o.append("### Sweep table\n")
    o.append("| θ (°) | t (mm) | w/D | H (mm) | cells | mesh | N_p lower | N_p upper | **N_p total** | vs 1.34 | P_ε/P_shaft | stream-function M | discharge lower / upper (°) | converged | checks |")
    o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (float(r["t_mm"]), float(r["w"]), float(r["theta"]))):
        npt = r.get("Np_total") or ""
        vs = f"{(float(npt) / 1.34 - 1) * 100:+.1f} %" if npt else ""
        mk = " **(WARN)**" if r.get("mesh_flag") == "WARN" else ""
        o.append(f"| {r['theta']} | {r['t_mm']} | {r['w']} | {r.get('H_mm', '')} | {r.get('cells', '')} | {r.get('mesh_flag', '')}{mk} | "
                 f"{r.get('Np_lower', '')} | {r.get('Np_upper', '')} | **{npt}** | {vs} | {r.get('P_ratio', '')} | {r.get('M_streamfunction', '')} | "
                 f"{r.get('disch_lower_deg', '')} / {r.get('disch_upper_deg', '')} | {r.get('converged', '')} | {r['checks_status']} |")
    o.append("\n**Disc-monitor merging index M_disc** (v2 discs, Q_down(39 mm) / Q_down(48 mm), from the final fields; not interchangeable with the stream-function M above):\n")
    o.append("| θ (°) | t (mm) | w/D | M_disc |\n|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (float(r["t_mm"]), float(r["w"]), float(r["theta"]))):
        if r.get("M_disc_v2"):
            o.append(f"| {r['theta']} | {r['t_mm']} | {r['w']} | {r['M_disc_v2']} |")
    o.append("")
    if len(ok) < 6:
        o.append("_Too few completed cases for the analysis._\n")
        (out_dir / "geometry_sweep_sweep_part.md").write_text("\n".join(o) + "\n")
        print("\n".join(o))
        return
    # 2. main effects + interactions
    f, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    me = {}
    for j, (lab, levs) in enumerate((("θ (°)", THS), ("t (mm)", TS), ("w/D", WS))):
        m = [y[np.isclose(X[:, j], v)].mean() if np.isclose(X[:, j], v).any() else np.nan for v in levs]
        me[lab] = m
        ax[j].plot(levs, m, "o-")
        for tg in TARGETS:
            ax[j].axhline(tg, ls=":", color="r" if tg == 1.34 else "m", lw=0.8)
        ax[j].set(xlabel=lab, ylabel="mean total N_p", title=f"main effect of {lab}")
        ax[j].grid(alpha=0.3)
    f.tight_layout(); f.savefig(FIG / "main_effects.png", dpi=120); plt.close(f)
    f, ax = plt.subplots(1, len(TS), figsize=(4.3 * len(TS), 3.8), squeeze=False)
    for k, tv in enumerate(TS):
        for wv in WS:
            s = np.isclose(X[:, 1], tv) & np.isclose(X[:, 2], wv)
            if s.any():
                idx = np.argsort(X[s, 0])
                ax[0, k].plot(X[s, 0][idx], y[s][idx], "o-", label=f"w = {wv:.2f}")
        for tg in TARGETS:
            ax[0, k].axhline(tg, ls=":", color="r" if tg == 1.34 else "m", lw=0.8)
        ax[0, k].set(xlabel="θ (°)", ylabel="total N_p", title=f"t = {tv:g} mm")
        ax[0, k].grid(alpha=0.3); ax[0, k].legend(fontsize=8)
    f.tight_layout(); f.savefig(FIG / "interactions_theta_w.png", dpi=120); plt.close(f)
    o.append("### Main effects and interactions\n")
    for lab, m in me.items():
        o.append(f"- {lab}: " + ", ".join(f"{v:g}: {x:.3f}" for v, x in zip({'θ (°)': THS, 't (mm)': TS, 'w/D': WS}[lab], m)))
    o.append("\n![main effects](figures/sweep/main_effects.png)\n\n![θ × w at each t](figures/sweep/interactions_theta_w.png)\n")
    # 3. response surfaces
    beta, qfit = fit_quad(X, y)
    gpred, gfit = gp_fit(X, y)
    qpred = lambda Xn: quad_terms(code(Xn)) @ beta  # noqa: E731
    o.append("### Response surfaces (coded variables)\n")
    o.append(f"- Quadratic, 10 terms: R² = {qfit['R2']:.4f}; leave-one-out RMSE {qfit['loo_rmse']:.4f} (max {qfit['loo_max']:.4f}) in N_p.")
    o.append(f"- Gaussian process (SE-ARD): length scales (coded; θ, t, w) {gfit['lengthscales_coded']}; noise sd {gfit['noise_sd']:.4f}; "
             f"leave-one-out RMSE {gfit['loo_rmse']:.4f} (max {gfit['loo_max']:.4f}).")
    names = ["1", "θ", "t", "w", "θ²", "t²", "w²", "θt", "θw", "tw"]
    o.append("- Quadratic coefficients (coded): " + ", ".join(f"{n} {b:+.4f}" for n, b in zip(names, beta)) + "\n")
    # 4. matching sets + iso-curves
    o.append("### Geometries matching the reference power numbers\n")
    cand_pool = []
    for tg in TARGETS:
        m = [(r, float(r["Np_total"])) for r in ok if abs(float(r["Np_total"]) / tg - 1) <= 0.05]
        o.append(f"**Within ±5 % of {tg}** ({len(m)} cases):\n")
        if m:
            o.append("| θ | t (mm) | w/D | N_p total | deviation | mesh | P_ε/P_shaft |\n|---|---|---|---|---|---|---|")
            for r, v in sorted(m, key=lambda x: (float(x[0]["theta"]), float(x[0]["w"]))):
                o.append(f"| {r['theta']} | {r['t_mm']} | {r['w']} | {v:.4f} | {(v / tg - 1) * 100:+.1f} % | {r['mesh_flag']}"
                         f"{' **(WARN)**' if r['mesh_flag'] == 'WARN' else ''} | {r['P_ratio']} |")
        if tg == 1.34:
            cand_pool = m
        g = np.stack(np.meshgrid(np.linspace(*BOX[0], 31), np.linspace(*BOX[1], 13), np.linspace(*BOX[2], 21), indexing="ij"), -1).reshape(-1, 3)
        for lab, pr in (("quadratic", qpred), ("GP", gpred)):
            band = np.abs(pr(g) / tg - 1) <= 0.05
            o.append(f"\n- {lab} fit: {band.mean() * 100:.0f} % of the (θ, t, w) box lies within ±5 % of {tg}; θ range in that band "
                     f"{g[band, 0].min() if band.any() else float('nan'):.1f}–{g[band, 0].max() if band.any() else float('nan'):.1f}°, "
                     f"w range {g[band, 2].min() if band.any() else float('nan'):.2f}–{g[band, 2].max() if band.any() else float('nan'):.2f}.")
        o.append("")
    f, ax = plt.subplots(1, len(TS), figsize=(4.3 * len(TS), 3.8), squeeze=False)
    TT, WW = np.meshgrid(np.linspace(*BOX[0], 61), np.linspace(*BOX[2], 41))
    for k, tv in enumerate(TS):
        P = np.column_stack([TT.ravel(), np.full(TT.size, tv), WW.ravel()])
        for pr, ls, lab in ((qpred, "-", "quadratic"), (gpred, "--", "GP")):
            Z = pr(P).reshape(TT.shape)
            cs = ax[0, k].contour(TT, WW, Z, levels=[1.34, 1.47], colors=["r", "m"], linestyles=ls)
            ax[0, k].clabel(cs, fmt={1.34: "1.34", 1.47: "1.47"}, fontsize=7)
        s = np.isclose(X[:, 1], tv)
        sc = ax[0, k].scatter(X[s, 0], X[s, 2], c=y[s], cmap="viridis", vmin=y.min(), vmax=y.max(), s=40, edgecolor="k")
        ax[0, k].set(xlabel="θ (°)", ylabel="w/D", title=f"t = {tv:g} mm: N_p = 1.34 (red), 1.47 (magenta); solid quadratic, dashed GP")
        ax[0, k].title.set_fontsize(8)
    f.colorbar(sc, ax=ax[0, :].tolist(), label="total N_p (cases)")
    f.savefig(FIG / "iso_Np.png", dpi=120, bbox_inches="tight"); plt.close(f)
    o.append("![iso-curves](figures/sweep/iso_Np.png)\n")
    o.append("**N_p alone does not identify a unique geometry.** Along each iso-curve, a steeper pitch with a narrower blade "
             "gives the same N_p as a shallower pitch with a wider blade. The matching set is a band across (θ, w) at every thickness, "
             "not a point (the widths are given above). An independent target such as mixing time (section 3.4) is needed to choose within it.\n")
    # 5. outliers
    o.append("### Outlier check (neighbours at adjacent θ, same t and w; flag > 5 %; investigated against the response surface)\n")
    flags = []
    loo_by_id = {r["id"]: qfit["loo"][k] for k, r in enumerate(ok)}
    for tv in TS:
        for wv in WS:
            s_ = [r for r in ok if np.isclose(float(r["t_mm"]), tv) and np.isclose(float(r["w"]), wv)]
            s_.sort(key=lambda r: float(r["theta"]))
            th = np.array([float(r["theta"]) for r in s_])
            v = np.array([float(r["Np_total"]) for r in s_])
            for ii in range(len(s_)):
                oth = [jj for jj in range(len(s_)) if jj != ii]
                if len(oth) < 2:
                    continue
                lo = [jj for jj in oth if th[jj] < th[ii]]
                hi = [jj for jj in oth if th[jj] > th[ii]]
                a_, b_ = (lo[-1], hi[0]) if (lo and hi) else ((oth[0], oth[1]) if not lo else (oth[-2], oth[-1]))
                pred = v[a_] + (v[b_] - v[a_]) * (th[ii] - th[a_]) / (th[b_] - th[a_])   # adjacent-theta neighbours
                dev = v[ii] / pred - 1
                if abs(dev) > 0.05:
                    flags.append((s_[ii], v[ii], pred, dev))
    if flags:
        o.append("| case | N_p | neighbour prediction | deviation | leave-one-out residual vs the quadratic surface | mesh flag / non-orth max / skewed faces | convergence (max change) | finding |")
        o.append("|---|---|---|---|---|---|---|---|")
        for r, v, pred, dev in flags:
            m = mq.get(r["id"], {})
            try:
                c = json.loads((ST / "cases" / "sweep" / r["id"] / "checks.json").read_text())
                cm = max(c["convergence_pct"].values())
            except (OSError, ValueError):
                cm = float("nan")
            lr = loo_by_id[r["id"]] / v
            surface_break = abs(lr) > 0.05
            numeric = m.get("flag") not in ("PASS", None) or (cm == cm and cm > 0.25)
            if surface_break:
                finding = ("likely outlier (also breaks the surface); mesh / convergence suspect" if numeric else
                           "likely outlier (also breaks the surface); mesh PASS and converged, so no numerical cause found")
            else:
                finding = "consistent with the surface: flagged through a neighbour or the trend's curvature, not itself an outlier"
            o.append(f"| {r['id']} | {v:.4f} | {pred:.4f} | {dev * 100:+.1f} % | {lr * 100:+.1f} % | {m.get('flag')} / {m.get('nonortho_max')} / {m.get('n_skew')} | {cm:.3f} % | {finding} |")
    else:
        o.append("No case breaks the trend in θ by more than 5 %.")
    o.append("")
    # sanity pass summary
    bad = [s for s in san if s[1].startswith("FAILED")]
    o.append("### Sanity pass\n")
    o.append(f"All {len(san)} completed cases were rechecked. {len(san) - len(bad)} pass all checks (mesh not FAIL, convergence < 0.5 %, "
             f"P_ε/P_shaft ≤ 1, F_z > 0, no nan / FATAL, volume within ±1 %)."
             + (" Failing: " + "; ".join(f"{i}: {', '.join(fl)}" for i, _, fl, _ in bad) if bad else "") + "\n")
    # 6. mesh-quality report
    mesh_report(rows, mq, out_dir)
    o.append("Mesh quality of every case: `results/mesh_quality_report.md` (with N_p against max non-orthogonality and against the skewed-face count).\n")
    # 7. candidates
    pool = [(r, v) for r, v in cand_pool if r["mesh_flag"] == "PASS" and r["converged"] == "yes" and float(r["P_ratio"]) <= 1]
    sel, why = [], ""
    if len(pool) >= 2:
        pool.sort(key=lambda x: (float(x[0]["theta"]), abs(x[1] / 1.34 - 1)))
        lo_, hi_ = pool[0], max(pool, key=lambda x: (float(x[0]["theta"]), -abs(x[1] / 1.34 - 1)))
        sel = [lo_] + ([hi_] if hi_[0]["id"] != lo_[0]["id"] else [])
        used_w = {s[0]["w"] for s in sel}
        for r, v in sorted(pool, key=lambda x: abs(x[1] / 1.34 - 1)):
            if len(sel) >= 4:
                break
            if r["id"] not in {s[0]["id"] for s in sel} and r["w"] not in used_w:
                sel.append((r, v)); used_w.add(r["w"])
        extra = []
        for r, v in sorted(pool, key=lambda x: abs(x[1] / 1.34 - 1)):
            if len(sel) >= 4:
                break
            if r["id"] not in {s_[0]["id"] for s_ in sel}:
                sel.append((r, v)); extra.append(r["id"])
        why = (f"{len(pool)} cases are within ±5 % of 1.34 with mesh PASS, converged and P_ε/P_shaft ≤ 1. The candidates are the smallest "
               f"and largest matching θ, plus up to two more with a different w (closest to 1.34 first)."
               + (f" The matching set does not offer enough distinct θ / w, so the remaining slots go to the next closest matching cases "
                  f"({', '.join(extra)})." if extra else ""))
    else:
        alln = sorted([(r, float(r["Np_total"])) for r in ok if r["mesh_flag"] == "PASS" and r["converged"] == "yes" and float(r["P_ratio"]) <= 1],
                      key=lambda x: abs(x[1] / 1.34 - 1))
        sel = alln[:4]
        why = (f"Fewer than two cases ({len(pool)}) match 1.34 within ±5 % with all checks passed, so the four closest to 1.34 are used "
               "instead (by the rule).")
    cands = [dict(id=r["id"], theta=float(r["theta"]), t=float(r["t_mm"]) * 1e-3, w=float(r["w"]), Np_total_200mL=v) for r, v in sel]
    (out_dir / "candidates.json").write_text(json.dumps(dict(rule=why, candidates=cands), indent=1))
    o.append("### Candidate selection for section 3.4\n")
    o.append(why + "\n")
    o.append("| candidate | θ | t (mm) | w/D | N_p total (200 mL, 300 rpm) | deviation from 1.34 |\n|---|---|---|---|---|---|")
    for c in cands:
        o.append(f"| {c['id']} | {c['theta']:g} | {c['t'] * 1e3:g} | {c['w']:.2f} | {c['Np_total_200mL']:.4f} | {(c['Np_total_200mL'] / 1.34 - 1) * 100:+.1f} % |")
    s = "\n".join(o) + "\n"
    (out_dir / "geometry_sweep_sweep_part.md").write_text(s)
    print(s)


def mesh_report(rows, mq, out_dir):
    cases = ["B1", "B2", "B2_clear1.00", "B2_fixedSurface", "B2a", "B2b", "B2c"] + [r["id"] for r in rows]
    keys = ["cells", "V_liquid_mL", "V_err_pct", "H_mm", "nonortho_max", "nonortho_mean", "n_gt65", "n_gt70", "skew_max", "n_skew",
            "aspect_max", "vol_min", "n_small_det", "n_concave", "n_failed", "if_lower_frac01", "if_upper_frac01", "if_lower_max",
            "if_upper_max", "blade_h_min_mm", "blade_h_med_mm", "blade_h_p95_mm", "yplus_blades_avg", "yplus_blades_max",
            "yplus_walls_avg", "yplus_walls_max", "clr_tube_zone_mm", "clr_tube_zone_layers", "clr_zone_surface_mm",
            "clr_zone_surface_layers", "flag", "flag_reasons"]
    o = ["# Mesh quality, all study cases (PROVISIONAL)\n",
         "Generated by `scripts/sweep_report.py` from `results/mesh_quality.csv` (`scripts/mesh_quality_v2.py`: checkMesh "
         "-allGeometry -allTopology on the final mesh; interface |n·θ̂| from the zone-boundary faces; clearances in mm and cell "
         "layers; y⁺ from the converged run). Flags: FAIL (negative volume, |volume error| > 1 %, clearance violation), WARN "
         "(non-orthogonality > 70°, > 10 skewed faces, interface area fraction with |n·θ̂| > 0.1 above 2× rung 3e), PASS otherwise. "
         "WARN cases are marked **(WARN)**.\n",
         "| case | θ | t | w | " + " | ".join(keys) + " |", "|---|---|---|---|" + "---|" * len(keys)]
    for c in cases:
        m = mq.get(c)
        if not m:
            continue
        mark = " **(WARN)**" if m.get("flag") == "WARN" else ""
        o.append(f"| {c}{mark} | {m.get('theta')} | {m.get('t')} | {m.get('w')} | " + " | ".join(str(m.get(k, "")) for k in keys) + " |")
    sw = [mq[r["id"]] for r in rows if r["id"] in mq]

    def num(k):
        v = []
        for m in sw:
            try:
                v.append(float(m[k]))
            except (ValueError, KeyError, TypeError):
                pass
        return np.array(v)
    o.append("\n## Distributions across the sweep\n")
    o.append("| metric | min | median | max |\n|---|---|---|---|")
    for k in ("cells", "V_err_pct", "nonortho_max", "n_gt65", "n_gt70", "skew_max", "n_skew", "aspect_max", "if_lower_frac01",
              "if_upper_frac01", "blade_h_med_mm", "yplus_blades_avg", "yplus_walls_avg", "clr_tube_zone_mm", "clr_zone_surface_mm"):
        v = num(k)
        if len(v):
            o.append(f"| {k} | {v.min():.4g} | {np.median(v):.4g} | {v.max():.4g} |")
    o.append(f"\nFlags across the sweep: " + ", ".join(f"{fl} {sum(1 for m in sw if m.get('flag') == fl)}" for fl in ("PASS", "WARN", "FAIL")) + ".\n")
    xs = {r["id"]: r for r in rows}
    pts = [(float(mq[i]["nonortho_max"]), float(mq[i]["n_skew"]), float(xs[i]["Np_total"]), float(xs[i]["theta"]), mq[i]["flag"])
           for i in xs if i in mq and xs[i].get("Np_total") not in (None, "")]
    if pts:
        P = np.array([p[:4] for p in pts])
        f, ax = plt.subplots(1, 2, figsize=(10, 3.8))
        for j, lab in enumerate(("max non-orthogonality (°)", "skewed faces (count)")):
            sc = ax[j].scatter(P[:, j], P[:, 2], c=P[:, 3], cmap="viridis", s=30, edgecolor="k")
            ax[j].set(xlabel=lab, ylabel="total N_p", title=f"N_p against {lab}")
            ax[j].grid(alpha=0.3)
        f.colorbar(sc, ax=ax.tolist(), label="θ (°)")
        f.savefig(FIG / "Np_vs_mesh.png", dpi=120, bbox_inches="tight"); plt.close(f)
        corr = [np.corrcoef(P[:, j], P[:, 2])[0, 1] if P[:, j].std() > 0 else float("nan") for j in (0, 1)]
        o.append("![N_p against mesh quality](figures/sweep/Np_vs_mesh.png)\n")
        o.append(f"Correlation of total N_p with max non-orthogonality {corr[0]:+.2f} and with the skewed-face count "
                 f"{corr[1]:+.2f} (colour = θ, which drives N_p). A strong correlation that does not follow θ would point "
                 "to mesh-driven values.\n")
    (out_dir / "mesh_quality_report.md").write_text("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
