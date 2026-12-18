#!/usr/bin/env python3
"""final_figures.py: the final figures (user 2026-12-09) -> results/figures/final/.

  fig1_kla_pred_vs_measured.png   predicted vs measured kLa: S2 and S2b, both calibrations (Table 2, Fig. 1a), medians with 95 %
                                  intervals, at 300 / 400 / 500 rpm (10 mL/min) and 450 rpm at 6 and 20 mL/min
  fig2_bubble_surface_split.png   bubble / surface split by speed: (a) data-implied (Fig. 1b: sparger - headspace-only) vs the
                                  models on the same estimator; (b) the models' own split (bubble share of the true sum)
  fig3_f300_vs_oneway.png         F 300 (two-phase) vs the one-way model: alpha by height, whole tank and without the excluded cells
  fig4_Ntm_vs_miranda.png         N t_m (95 % volume criterion) of the frozen-flow mixing runs vs Miranda et al. (2026)
  figure_data.json                every plotted number with its source (the table view)
Colours: reference palette slots 1-3 (blue, orange, aqua; listed there as passing all pairs); measured data in black;
calibration by marker fill. Model results; nothing here is called validated.
"""
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ST = HERE.parent
R = ST / "results"
OUT = R / "figures" / "final"
BLUE, ORANGE, AQUA, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200})
MOD = {"S2 fixed d_b": ("S2 (fixed d_b)", BLUE), "S2b break-up, cap 4 mm": ("S2b (break-up, 4 mm cap)", ORANGE)}
DATA = {}


def foot(fig, text):
    fig.text(0.01, 0.005, text, fontsize=6.5, color=INK2, ha="left", va="bottom", wrap=True)


def fig1():
    s2b = json.loads((R / "s2b_breakup.json").read_text())["results"]
    s3 = json.loads((R / "s3_gas_rate.json").read_text())["results"]
    conds = ["300 rpm\n10 mL/min", "400 rpm\n10 mL/min", "500 rpm\n10 mL/min", "450 rpm\n6 mL/min", "450 rpm\n20 mL/min"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    D = {}
    for ax, cal in zip(axes, ("Table 2", "Fig. 1a")):
        meas_done = False
        for k, (m, (lab, col)) in enumerate(MOD.items()):
            key = f"{cal} | {m}"
            e = next(x for x in s2b[key] if x["yh0_pct_air"] == 5.0)
            e3 = next(x for x in s3[key] if x["yh0_pct_air"] == 5.0)
            rows = e["rows"] + e3["rows"]
            xs = [i + (k - 0.5) * 0.22 for i in range(5)]
            med = [r["pred_median"] for r in rows]
            lo = [r["pred_median"] - r["pred_lo"] for r in rows]
            hi = [r["pred_hi"] - r["pred_median"] for r in rows]
            filled = [not r.get("calibration") for r in rows]
            ax.errorbar(xs, med, yerr=[lo, hi], fmt="none", ecolor=col, elinewidth=2, capsize=0)
            ax.scatter([x for x, f in zip(xs, filled) if f], [v for v, f in zip(med, filled) if f], s=36, color=col, zorder=3,
                       edgecolor="white", linewidth=1, label=f"{lab}, median, 95 %")
            ax.scatter([x for x, f in zip(xs, filled) if not f], [v for v, f in zip(med, filled) if not f], s=36, facecolor="white",
                       edgecolor=col, linewidth=1.5, zorder=3, label=f"{lab}: calibration point (fitted)")
            D[key] = [dict(cond=c.replace("\n", " "), median=r["pred_median"], lo=r["pred_lo"], hi=r["pred_hi"], calibration=bool(r.get("calibration")))
                      for c, r in zip(conds, rows)]
            if not meas_done:
                mv = [r["kla"] for r in rows]
                me = [r["sigma_total"] for r in rows]
                ax.errorbar(range(5), mv, yerr=me, fmt="s", color=INK, ms=5, elinewidth=1, capsize=3, zorder=4,
                            label="measured, Xu et al. 2017 (± σ_total)")
                D[f"measured | {cal}"] = [dict(cond=c.replace("\n", " "), kla=v, sigma_total=s) for c, v, s in zip(conds, mv, me)]
                meas_done = True
        ax.axvline(2.5, color=INK2, lw=0.6, ls=":")
        ax.set_xticks(range(5), conds)
        ax.set_title(f"Calibrated on {cal} at 300 rpm" + (" (10 mL/min: Table 2; 450 rpm: Fig. 1a)" if cal == "Table 2" else " (all points Fig. 1a)"),
                     fontsize=9, color=INK, loc="left")
    axes[0].set_ylabel("kLa (h⁻¹)")
    axes[0].set_ylim(0, None)
    h, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h, l_, loc="upper center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0.06, 1, 0.88))
    foot(fig, "Model medians and 95 % intervals (Monte Carlo, 500 draws, seed 20261207), y_h(0) = 5 % of air; open marker = the 300 rpm "
              "point each model was fitted to; all other points are predictions. Sources: results/s2b_breakup.json, results/s3_gas_rate.json. "
              "Measured: Xu et al. (2017) Table 2 / Fig. 1a; error bars ± σ_total (reading + 6 %).")
    fig.savefig(OUT / "fig1_kla_pred_vs_measured.png")
    DATA["fig1"] = D


def fig2():
    J = json.loads((R / "s2b_breakup.json").read_text())
    fb, ms = J["fig1b_split"], J["model_split"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9))
    rp = sorted(int(k) for k in fb)
    a1.errorbar(rp, [fb[str(r)]["bubble"] for r in rp], yerr=[fb[str(r)]["sigma"] for r in rp], fmt="s", color=INK, ms=5, capsize=3,
                label="data-implied bubble part (Fig. 1b: sparger − headspace-only)")
    a1.plot(rp, [fb[str(r)]["headspace"] for r in rp], "s--", color=INK2, ms=4, lw=1, mfc="white",
            label="measured headspace-only (surface part)")
    for m, (lab, col) in MOD.items():
        rr = sorted(int(k) for k in ms[m])
        a1.plot(rr, [ms[m][str(r)]["bubble_est"] for r in rr], "o-", color=col, lw=2, ms=6, mec="white", label=f"{lab}: bubble part, same estimator")
    rr = sorted(int(k) for k in ms["S2 fixed d_b"])
    a1.plot(rr, [ms["S2 fixed d_b"][str(r)]["headspace"] for r in rr], "^", color=AQUA, ms=7, mec="white", label="models: headspace-only (S1)")
    a1.set_xlabel("rpm")
    a1.set_ylabel("kLa part (h⁻¹)")
    a1.set_ylim(0, 3.2)
    a1.set_title("(a) Fig. 1b split, data vs models (Table 2 calibration)", fontsize=9, loc="left", color=INK)
    a1.legend(fontsize=6.8, loc="upper left")
    s2b = J["results"]
    D = dict(fig1b_data=fb, model_split=ms, true_split={})
    for cal, ls in (("Table 2", "-"), ("Fig. 1a", "--")):
        for m, (lab, col) in MOD.items():
            e = next(x for x in s2b[f"{cal} | {m}"] if x["yh0_pct_air"] == 5.0)
            xs = [r["rpm"] for r in e["rows"]]
            ys = [r["bubble_share_pct"] for r in e["rows"]]
            a2.plot(xs, ys, linestyle=ls, color=col, lw=2, marker="o" if cal == "Table 2" else "D", ms=6, mec="white" if cal == "Table 2" else col,
                    mfc=col if cal == "Table 2" else "white", label=f"{lab}, {cal}")
            D["true_split"][f"{cal} | {m}"] = [dict(rpm=r["rpm"], kLa_b=r["kLa_b_nominal"], kLa_s=r["kLa_s_nominal"], bubble_share_pct=r["bubble_share_pct"]) for r in e["rows"]]
    a2.set_xticks([300, 400, 500])
    a2.set_xlabel("rpm")
    a2.set_ylabel("bubble share of the true kLa_b + kLa_s (%)")
    a2.set_ylim(0, 100)
    a2.set_title("(b) the models' own split, 10 mL/min", fontsize=9, loc="left", color=INK)
    a2.legend(fontsize=6.8, loc="upper left", handlelength=3.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    foot(fig, "(a) Same estimator for data and models: bubble part = sparger kLa − headspace-only kLa (additivity), 10 mL/min; data ± σ. "
              "(b) Nominal true parts of the models (before the simulated measurement), y_h(0) = 5 %. Source: results/s2b_breakup.json "
              "(fig1b_split, model_split, results). Data: Xu et al. (2017) Fig. 1b.")
    fig.savefig(OUT / "fig2_bubble_surface_split.png")
    DATA["fig2"] = D


def fig3():
    C = json.loads((R / "bubble_oneway_compare.json").read_text())
    pr = [p for p in C["profile"] if p["alpha_F"] > 1e-6 or p["alpha_1way"] > 1e-6]
    z = [(p["z_lo_mm"] + p["z_hi_mm"]) / 2 for p in pr]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.5, 4.6), sharey=True)
    for ax, suf, ttl in ((a1, "", "(a) whole tank"), (a2, "_excl", f"(b) without outlet, inlet and trapped cells ({C['n_excluded']})")):
        ax.plot([p[f"alpha_F{suf}"] * 1e4 for p in pr], z, "-", color=AQUA, lw=2, label="F 300 (two-phase, window 0.78–1.28 s)")
        ax.plot([p[f"alpha_1way{suf}"] * 1e4 for p in pr], z, "-", color=BLUE, lw=2, label="one-way model (frozen flow, d_b 3 mm)")
        for zi in (23.8, 53.8):
            ax.axhline(zi, color=INK2, lw=0.6, ls=":")
        ax.set_xlabel("α, 2 mm height bins (×10⁻⁴)")
        ax.set_title(ttl, fontsize=9, loc="left", color=INK)
        ax.set_xlim(0, None)
    a1.text(0, 24.5, " lower impeller", fontsize=7, color=INK2)
    a1.text(0, 54.5, " upper impeller", fontsize=7, color=INK2)
    a1.set_ylabel("height z (mm)")
    a1.legend(fontsize=7, loc="upper right")
    S = C["summary"]
    txt = "; ".join(f"{t}: holdup one-way/F {v['ratio_holdup']:.2f}, a {v['ratio_a']:.2f}" for t, v in S.items())
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    foot(fig, f"300 rpm, 10 mL/min, mesh 0.71, same source flow. {txt}. Source: results/bubble_oneway_compare.json "
              "(scripts/oneway_check.py). Model vs model: F is the reference for the one-way model, not measured data.")
    fig.savefig(OUT / "fig3_f300_vs_oneway.png")
    DATA["fig3"] = dict(summary=S, profile=pr)


def fig4():
    t = (R / "geometry_v3_checks.md").read_text().split("## 3. Mixing")[1].split("## 4.")[0]
    rows = []
    for line in t.splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 6 and c[1].endswith("_down"):
            rows.append(dict(case=c[1], probe=c[2] == "yes", Sc=float(c[3]), Ntm=float(re.sub(r"[*]", "", c[4])), paper=float(c[5])))
    cases = []
    for r in rows:
        if r["case"] not in cases:
            cases.append(r["case"])
    cases.sort(key=lambda c: ("probe" in c and "noprobe" not in c, c))
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    for i, c in enumerate(cases):
        rr = [r for r in rows if r["case"] == c]
        v = {r["Sc"]: r["Ntm"] for r in rr}
        col = BLUE if c.startswith("segment") else ORANGE
        ax.plot([v[0.7], v[0.9]], [i, i], "-", color=col, lw=2)
        ax.scatter([v[0.7]], [i], s=40, color=col, edgecolor="white", zorder=3)
        ax.scatter([v[0.9]], [i], s=40, facecolor="white", edgecolor=col, lw=1.5, zorder=3)
        p = rr[0]["paper"]
        ax.scatter([p], [i], marker="|", s=200, color=INK, lw=2, zorder=4, label="Miranda et al. 2026 (measured)" if i == 0 else None)
    ax.set_yticks(range(len(cases)), [c.replace("_z23.8_down", "").replace("_", ", ") for c in cases])
    ax.set_xlabel("N · t_m (95 % of the volume within ±5 %)")
    ax.set_xlim(0, 65)
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], marker="o", ls="", color=INK2, mec="white", ms=7, label="model, Sc_t 0.7"),
          Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, mew=1.5, ms=7, label="model, Sc_t 0.9"),
          Line2D([], [], marker="o", ls="", color=BLUE, ms=7, label="segment blades"),
          Line2D([], [], marker="o", ls="", color=ORANGE, ms=7, label="ellipse blades"),
          Line2D([], [], marker="|", ls="", color=INK, ms=12, mew=2, label="Miranda et al. 2026 (measured)")]
    ax.legend(handles=hs, fontsize=7, loc="lower left")
    ax.set_title("N·t_m vs Miranda et al. (2026): 250 mL, 441 rpm, down-pumping", fontsize=9, loc="left", color=INK)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    foot(fig, "Frozen steady flow (k-ε, mesh 1.0), passive tracer, scripts/mixing_v3.py; source results/geometry_v3_checks.md section 3. "
              "Frozen-flow mixing times are expected to be low (2026-11 study: 2.4× shorter than a time-accurate AMI run), so these are "
              "lower bounds, not predictions. Paper: 37.8 without, 57.6 with the pH probe and sparger line.")
    fig.savefig(OUT / "fig4_Ntm_vs_miranda.png")
    DATA["fig4"] = rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    fig3()
    fig4()
    (OUT / "figure_data.json").write_text(json.dumps(DATA, indent=1, default=float))
    print("written:", *sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
