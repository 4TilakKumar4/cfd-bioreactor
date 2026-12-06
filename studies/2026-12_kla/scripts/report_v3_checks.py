#!/usr/bin/env python3
"""report_v3_checks.py: results/geometry_v3_checks.md (user 2026-12-04, item 4) from results/v3_checks.json,
results/blades_v3.json, config/geometry_v3.yaml and each case's case.json / checks.json / tracer.json.
Sections: geometry table with sources; power numbers vs the paper (down 1.58 / 2.12, up 1.34 / 1.90); mixing vs N t_m
37.8 / 57.6 (paper criterion: 95 % of the volume within +-5 %); maps (vertical plane, local theta95). Also writes
results/figures/v3_np.png and results/figures/v3_plane_theta95.png. Usage: python3 report_v3_checks.py
"""
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

ST = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ST / "config" / "geometry_v3.yaml").read_text())
R = json.loads((ST / "results" / "v3_checks.json").read_text()) if (ST / "results" / "v3_checks.json").exists() else {}
B = json.loads((ST / "results" / "blades_v3.json").read_text())
OUT = ST / "results" / "geometry_v3_checks.md"
FIG = ST / "results" / "figures"
CD = ST / "cases" / "v3_checks"
TGT = {("down", False): 1.58, ("down", True): 2.12, ("up", False): 1.34, ("up", True): 1.90}
MIX = {False: 37.8, True: 57.6}


def f(x, n=3):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{n}f}"


def geometry():
    v = lambda k: CFG  # noqa: E731
    imp, bl, hw, vs, pr, inj = CFG["impeller"], CFG["blades"], CFG["hardware"], CFG["vessel"], CFG["ph_probe"], CFG["injection"]
    e, s = B["ellipse"], B["segment"]
    H = []
    for n, c in R.items():
        cj = CD / n / "case.json"
        if cj.exists():
            d = json.loads(cj.read_text())["derived"]
            H.append((n, d.get("H"), d.get("probe_tip")))
    Hb = [h for n, h, _ in H if "z23.8" in n and h]
    Pt = [(h, p) for n, h, p in H if p]
    L = ["## 1. Geometry v3", "",
         "Sources: **paper** = Miranda et al. (2026) Fig. 1c (T = 61 mm) or Fig. 7; **spec** = your instruction of 2026-12-04; "
         "**assumed** = my choice; **derived** = computed; **v2** = unchanged from the 2026-11 study (its own source in brackets). "
         "All values from `config/geometry_v3.yaml`, `results/blades_v3.json` (`scripts/make_ear_v3.py --check`) and the cases' "
         "`case.json`.", "",
         "| item | value | source |", "|---|---|---|",
         f"| impeller diameter D | {imp['D']['value']*1e3:.1f} mm (D/T 0.43) | paper |",
         f"| blades | {imp['blades']['value']}, elephant ear, blade angle α {bl['alpha_deg']['value']}° | paper |",
         f"| impeller height W (vertical extent incl. thickness) | {bl['W']['value']*1e3:.1f} mm (W/D 0.45) | paper |",
         f"| blade thickness t | {bl['t']['value']*1e3:.1f} mm | spec |",
         f"| max chord c = (W − t cos α)/sin α | **{e['chord_mm']:.2f} mm** (c/D {e['chord_over_D']:.3f}) | derived |",
         f"| planform 'ellipse' (current ear) | neck 1 mm, then half-ellipse: semi-axes {e['chord_mm']/2:.2f} mm across × "
         f"{e['a_tip_mm']:.2f} mm along r; one-face area {e['area_mm2']:.0f} mm² | assumed shape (v2 generator) |",
         f"| planform 'segment' (broader ear) | neck 1 mm, full chord to r = {s['r_full_mm']:.2f} mm, then the outline follows the "
         f"swept circle; area {s['area_mm2']:.0f} mm² (+{(s['area_mm2']/e['area_mm2']-1)*100:.0f} %) | assumed shape |",
         f"| blade root | r = {e['r_root_mm']:.1f} mm (0.5 mm inside the hub), root chord {e['root_chord_mm']:.2f} mm so the root edge "
         f"lies inside the hub (max r {e['root_rmax_mm']:.2f} mm, |Δz| {e['root_dz_max_mm']:.2f} mm) | assumed / derived |",
         f"| swept radius / vertical extent (both planforms) | {e['swept_r_mm']:.3f} mm / {e['vertical_extent_mm']:.3f} mm | derived (check) |",
         f"| narrowest gap blade–blade | ellipse {e['gap_blade_blade_mm']:.2f} mm, segment {s['gap_blade_blade_mm']:.2f} mm (near the hub, "
         f"r ≈ 3 mm) | derived (check) |",
         f"| gap blade–shaft | {e['gap_blade_shaft_mm']:.2f} mm where the blade leaves the hub's side wall; "
         f"{e['gap_blade_shaft_beyond_hub_height_mm']:.2f} mm above / below the hub; blade points inside the shaft: "
         f"{e['blade_points_inside_shaft']} | derived (check) |",
         f"| blade STLs closed | ellipse {all(e['stl_closed'])}, segment {all(s['stl_closed'])} | check |",
         f"| impeller centres, baseline | {imp['z']['value'][0]*1e3:.1f} / {imp['z']['value'][1]*1e3:.1f} mm (C/T 0.39; 30 mm spacing) | "
         "paper (C/T); spec (spacing) |",
         f"| impeller centres, sensitivity | {imp['z_sensitivity']['value'][0]*1e3:.0f} / {imp['z_sensitivity']['value'][1]*1e3:.0f} mm | spec |",
         "| rotor zones | r 16 mm; z_imp ± 7.4 mm (W/2 + 1.5 mm): 16.4–31.2 / 46.4–61.2 mm (baseline), 9.6–24.4 / 39.6–54.4 mm (17/47) | "
         "v2 rule, derived |",
         f"| baffles | 4, {vs['baffles']['width']*1e3:.2f} mm wide (v2: 6.25 mm) | paper |",
         f"| hub / shaft / boss | Ø{hw['hub']['r']*2e3:.0f} × {hw['hub']['h']*1e3:.0f} mm / Ø{hw['shaft']['r']*2e3:.0f} mm / cone Ø"
         f"{hw['boss']['r_base']*2e3:.0f} × {hw['boss']['h']*1e3:.0f} mm | v2 (assumed, photos) |",
         "| sparge tube | v2 route (Ø3 mm, vertical at r 26 mm, azimuth 45°, outlet r 8 mm), top 1.25 mm below the lower zone: outlet "
         "centre z 13.65 mm (baseline), 6.85 mm (17/47) | v2 (assumed), derived |",
         f"| pH probe (optional) | Ø{pr['d']['value']*1e3:.0f} mm, axis r {pr['r_axis']['value']*1e3:.0f} mm, azimuth "
         f"{pr['azimuth_deg']['value']}°, from above the surface to the tip at 0.45 H_L"
         + (f" (meshed: tip {Pt[0][1]*1e3:.2f} mm, H_L {Pt[0][0]*1e3:.2f} mm)" if Pt else "") +
         "; 3.5 mm radial clearance to the zones | Ø: assumed; r, tip: spec (paper Fig. 7); azimuth: assumed |",
         f"| liquid | 250 mL ± 0.1 % (surface set per case" + (f": H_L {min(Hb)*1e3:.2f}–{max(Hb)*1e3:.2f} mm, baseline" if Hb else "") +
         "), water at 37 °C (ρ 993.3 kg/m³, ν 6.96 × 10⁻⁷ m²/s) | spec; v2 |",
         f"| speed | 441 rpm (Re = N D²/ν = {441/60*imp['D']['value']**2/6.96e-7:,.0f}) | spec |",
         f"| tracer feed (mixing) | 3 mm below the surface at r = 0.41 T = {inj['r_over_T']['value']*inj['T_paper']['value']*1e3:.1f} mm, "
         f"azimuth {inj['azimuth_deg']['value']}° | r: paper; azimuth, depth: assumed |", "",
         "![blades](figures/blades/v3_planforms.png)", ""]
    return L


def power():
    L = ["## 2. Power numbers (steady MRF, k-ε, 3000 iterations)", "",
         "N_p = 2π N |M_z| / (ρ N³ D⁵) per impeller, window mean of the last 20 % of iterations (`scripts/check_case_v3.py`). Paper "
         "values (Fig. 2, 5; air-bearing torque, water, 250 mL, turbulent plateau): down-pumping **1.58** baffled without internals, "
         "**2.12** with pH probe and sparger line; up-pumping **1.34** / **1.90**. Every model case has the sparge tube (the 'line'), "
         "so 'no probe' sits between the paper's two configurations: the closest paper value is quoted, the other in brackets.", "",
         "| case | heights (mm) | pump | planform | pH probe | N_p lower | N_p upper | **N_p total** | paper | error | P_ε/P_shaft | "
         "lower discharge (°) | cells | mesh | checks |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for n, c in R.items():
        if "Np_total" not in c:
            rows.append(f"| {n} | | | | | | | | | | | | | | {c.get('status', '?')} {c.get('note', '')} |")
            continue
        pump, probe = c["pump"], c["probe"]
        t = TGT[(pump, probe)]
        other = TGT[(pump, not probe)]
        hz = "23.8/53.8" if c["heights"] == "z23.8" else "17/47"
        rows.append(f"| {n} | {hz} | {pump} | {c['planform']} | {'yes' if probe else 'no'} | {f(c['Np_lower'])} | {f(c['Np_upper'])} | "
                    f"**{f(c['Np_total'])}** | {t:.2f} ({other:.2f}) | {(c['Np_total']/t-1)*100:+.1f} % | {f(c['P_ratio'], 2)} | "
                    f"{f(c.get('discharge_angle_lower_deg'), 0)} | {c.get('cells', '')} | {c.get('mesh_flag', '')} | {c['status']} |")
    L += rows
    L += ["", "Discharge angle: flux-weighted direction from straight down (up for up-pumping) of the flow leaving the lower impeller, "
          "W/2 + 1 mm below (above) its centre. For the 17/47 mm cases compare it with the two steady states found on 2026-12-04 in "
          "the 2026-11 study (low 30–45°, high 60–73°).", ""]
    return L


def mixing():
    L = ["## 3. Mixing (frozen steady flow, baseline heights, down-pumping)", "",
         "Passive tracer (C = 1 in a 4 mm sphere 3 mm below the surface at r = 25.0 mm, azimuth 315°) on the frozen flow of each "
         "steady case (`scripts/mixing_v3.py`; D = ν/700 + ν_t/Sc_t, Sc_t 0.7 and 0.9; 15 s). **t_m (paper criterion)** = the time "
         "after which ≥ 95 % of the liquid volume stays within ±5 % of the final concentration (the paper's pixel criterion applied "
         "to cell volumes). Also the whole-volume CoV ≤ 5 % time and the usual probes. N = 7.35 rev/s. Paper (Fig. 5, baffled, "
         "down-pumping, 250 mL, surface addition): N t_m **37.8** without internals, **57.6** with pH probe and sparger line.", "",
         "| case | pH probe | Sc_t | **N t_m (95 % vol.)** | paper | error | N θ₉₅ (CoV) | θ₉₅ floor DO (s) | θ₉₅ between impellers (s) | "
         "θ₉₅ surface wall (s) | mass drift |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, c in R.items():
        tr = c.get("tracer")
        if not tr:
            continue
        N = c.get("tracer_N", 7.35)
        for sc, k in (("0.7", "C07"), ("0.9", "C09")):
            r = tr[k]
            p = MIX[c["probe"]]
            L.append(f"| {n} | {'yes' if c['probe'] else 'no'} | {sc} | **{f(r['N_t_m_paper'], 1)}** | {p} | "
                     f"{f((r['N_t_m_paper']/p-1)*100, 0)} % | {f(r['N_theta95_volume_CoV'], 1)} | {f(r['theta95_floor_DO'], 2)} | "
                     f"{f(r['theta95_between_impellers'], 2)} | {f(r['theta95_surface_wall'], 2)} | {r['mass_drift_pct']:+.2f} % |")
    L += ["", "Frozen steady flow, not time-accurate: in the 2026-11 study the frozen-flow θ₉₅ (3.6 s) was 2.4× shorter than the AMI "
          "run's (8.6 s) for the same geometry, so these numbers are expected to be low (a lower bound, not a prediction).", ""]
    return L


def maps():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    L = ["## 4. Maps: local θ₉₅ on the vertical plane through the pH probe (135°) and the feed (315°)", ""]
    names = [n for n, c in R.items() if c.get("tracer")]
    if not names:
        return L + ["(no tracer results yet)", ""]
    fig, axs = plt.subplots(1, len(names), figsize=(4.2 * len(names), 6.5), squeeze=False)
    rows = ["| case | median local N θ₉₅, upper third | median, lower third | 95th percentile | not mixed at 15 s |", "|---|---|---|---|---|"]
    for ax, n in zip(axs[0], names):
        d = np.load(CD / (n + "_tracer") / "plane_theta95_C07.npz")
        N = R[n].get("tracer_N", 7.35)
        th = d["theta95"] * N
        sc = ax.scatter(d["s"] * 1e3, d["z"] * 1e3, c=th, s=2, cmap="viridis_r", vmin=0, vmax=60)
        if np.isnan(th).any():
            ax.scatter(d["s"][np.isnan(th)] * 1e3, d["z"][np.isnan(th)] * 1e3, c="red", s=2)
        ax.set(aspect="equal", title=n.replace("_z23.8_down", ""), xlabel="← probe side (135°)   mm   feed side (315°) →")
        ax.xaxis.label.set_size(8)
        pl = R[n].get("tracer_plane", {}).get("C07", {})
        rows.append(f"| {n} | {f(pl.get('theta95_median_upper_third', float('nan')) * N, 1)} | "
                    f"{f(pl.get('theta95_median_lower_third', float('nan')) * N, 1)} | {f(pl.get('theta95_p95', float('nan')) * N, 1)} | "
                    f"{pl.get('not_mixed_frac', float('nan')) * 100:.1f} % |")
    axs[0][0].set_ylabel("z (mm)")
    fig.colorbar(sc, ax=axs[0].tolist(), label="local N·θ₉₅ (revolutions), Sc_t 0.7; red = not mixed at 15 s", shrink=0.8)
    fig.suptitle("Frozen steady flow, 250 mL, 441 rpm, down-pumping: local mixing time on the vertical plane 135°/315°")
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "v3_plane_theta95.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    L += ["![plane maps](figures/v3_plane_theta95.png)", "", "Local θ₉₅ = the last time the cell's concentration is outside ±5 % of "
          "the final value (sampled every 0.05 s). Compare qualitatively with the paper's Figs. 7 and 10 (slow upper region at 200 "
          "and 250 mL; slower near the probe and walls with internals).", ""] + rows + [""]
    return L


def np_figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ok = [(n, c) for n, c in R.items() if "Np_total" in c]
    if not ok:
        return
    fig, ax = plt.subplots(figsize=(10, 4))
    x = np.arange(len(ok))
    ax.bar(x, [c["Np_lower"] for _, c in ok], label="lower impeller", color="tab:blue")
    ax.bar(x, [c["Np_upper"] for _, c in ok], bottom=[c["Np_lower"] for _, c in ok], label="upper impeller", color="tab:orange")
    for i, (n, c) in enumerate(ok):
        ax.plot([i - 0.4, i + 0.4], [TGT[(c["pump"], c["probe"])]] * 2, "k-", lw=2)
    ax.plot([], [], "k-", lw=2, label="paper (same pumping direction and probe state)")
    ax.set_xticks(x, [n.replace("_", "\n", 2) for n, _ in ok], fontsize=7)
    ax.set(ylabel="N_p", title="v3 power numbers (steady MRF, k-ε) vs Miranda et al. (2026)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "v3_np.png", dpi=110)
    plt.close(fig)


def main():
    np_figure()
    L = ["# Geometry v3 checks: power numbers and mixing vs Miranda et al. (2026)", "",
         "> Ambr 250 at 250 mL, 441 rpm, water at 37 °C; steady MRF, k-ε. Model results compared with the paper's measured values; "
         "nothing was tuned to them. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/report_v3_checks.py` from `results/v3_checks.json`.", ""]
    L += geometry() + power() + ["![N_p](figures/v3_np.png)", ""] + mixing() + maps()
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
