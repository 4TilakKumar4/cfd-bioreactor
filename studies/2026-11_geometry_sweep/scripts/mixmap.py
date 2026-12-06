#!/usr/bin/env python3
"""mixmap.py: local mixing-time map from the SAVED tracer fields of the two AMI runs (user 2026-12-03, item 1; no new runs).

Cases: cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI (24/54 mm, fields every 1.0 s after injection) and
       cases/candidates/th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI (17/47 mm, every 0.5 s). Tracers C07 / C09 (Sc_t 0.7 / 0.9).
Definitions (same criterion as the probes and the whole volume in scripts/mixing_v2.py / ami_v2.py):
  deviation d = C / C_inf - 1, C_inf = the conserved volume mean (ami.json); "mixed" = |d| <= 0.05.
  theta95 of a series = the last saved time with |d| > 0.05, moved forward to the linear-interpolated crossing with the next
  saved time; a series still outside +-5 % at the last save is reported as "> t_end".
  r-z map: cells binned by (r, z) (2 mm x 2 mm); per bin the volume-weighted azimuthal mean of C at each save -> theta95.
    The azimuthal mean hides azimuthal non-uniformity, so a bin's value is a lower bound of its cells' values.
  volume fraction mixed by 4.4 s: (a) cells whose own theta95 <= 4.4 s (mixed from 4.4 s on), (b) cells within +-5 % at
    4.4 s (linear interpolation between saves). Rotor cells move with the mesh but keep r and z (rotation about the axis).
  region theta95 (layer above the upper impeller = z above the upper blades' top; rest = below): the last time the region's
    volume-weighted RMS of d exceeds 0.05 (for the whole volume this equals the CoV used in ami.json).
  Time resolution = the save interval (1.0 s / 0.5 s): the whole-volume value from the saves is printed beside the
  time-resolved ami.json value as a check.
Writes results/mixing_map.md, results/figures/mixmap/{mixmap_<z>_<C>.png, mixmap_<z>_<C>.csv, mixmap_summary.json}.
Usage: python3 mixmap.py
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pyvista as pv

ST = Path(__file__).resolve().parents[1]
CAND = ST / "cases" / "candidates"
FIG = ST / "results" / "figures" / "mixmap"
OUT = ST / "results" / "mixing_map.md"
TARGET = 4.4
TOL = 0.05
DR = DZ = 0.002
CASES = {"24/54 mm": dict(dir="th30_t1.5_w0.40_250mL_441rpm_AMI", zu=0.054),
         "17/47 mm": dict(dir="th30_t1.5_w0.40_250mL_441rpm_z17_47_AMI", zu=0.047)}
TR = {"C07": "Sc_t 0.7", "C09": "Sc_t 0.9"}


def theta95_series(t, d):
    """t (n,), d (n, m) deviations -> theta95 (m,) from injection; nan where still outside at the end (-> '> t_end')."""
    bad = np.abs(d) > TOL
    n = len(t)
    out = np.full(d.shape[1], np.nan)
    anybad = bad.any(0)
    out[~anybad] = t[0]
    last = n - 1 - np.argmax(bad[::-1], axis=0)                 # index of the last bad save
    ok = anybad & (last < n - 1)
    i = last[ok]
    a, b = np.abs(d[i, ok]), np.abs(d[i + 1, ok])
    frac = np.clip((a - TOL) / np.maximum(a - b, 1e-30), 0, 1)
    out[ok] = t[i] + frac * (t[i + 1] - t[i])
    return out


def wpct(x, w, p):
    """volume-weighted percentile; x may hold inf (not mixed by the last save)"""
    o = np.argsort(x)
    cw = np.cumsum(w[o]) / w.sum()
    return float(x[o][np.searchsorted(cw, p / 100)])


def load(case):
    (case / "case.foam").touch(exist_ok=True)
    r = pv.POpenFOAMReader(str(case / "case.foam"))
    r.case_type = "decomposed"
    tinj = json.loads((case / "case.json").read_text())["tracer"]["t_inj"]
    times = [tv for tv in sorted(r.time_values) if tv >= tinj - 1e-6]
    r.disable_all_patch_arrays()
    r.enable_patch_array("internalMesh")                  # internalMesh is listed as a "patch" array
    r.enable_all_cell_arrays()
    for nm in list(r.cell_array_names):
        if nm not in TR:
            r.disable_cell_array(nm)
    vol = cen = None
    C = {k: [] for k in TR}
    for tv in times:
        r.set_active_time_value(tv)
        m = r.read()["internalMesh"]
        if vol is None:
            vol = np.abs(m.compute_cell_sizes(length=False, area=False, volume=True).cell_data["Volume"])
            cen = m.cell_centers().points
        for k in TR:
            C[k].append(np.asarray(m.cell_data[k], float))
    return np.array(times) - tinj, vol, cen, {k: np.array(v) for k, v in C.items()}


def analyse(name, c):
    case = CAND / c["dir"]
    aj = json.loads((case / "ami.json").read_text())
    t, vol, cen, C = load(case)
    rr, zz = np.hypot(cen[:, 0], cen[:, 1]), cen[:, 2]
    ib, jb = (rr / DR).astype(int), (zz / DZ).astype(int)
    nb_r, nb_z = ib.max() + 1, jb.max() + 1
    key = ib * nb_z + jb
    vb = np.bincount(key, vol, nb_r * nb_z)
    top = c["zu"] + json.loads((case / "case.json").read_text())["blade_report"]["total_vertical_mm"] / 2e3   # top of the upper blades
    layer = zz > top
    res = dict(t_end=float(t[-1]), dt_save=float(np.median(np.diff(t))), n_saves=len(t), z_layer_bottom_mm=top * 1e3,
               layer_volume_frac=float(vol[layer].sum() / vol.sum()), cells=int(len(vol)))
    for k, lab in TR.items():
        cinf = aj[k]["C_inf"]
        d = C[k] / cinf - 1                                        # (nt, ncell)
        # r-z map of azimuthal means
        cb = np.array([np.bincount(key, vol * C[k][i], nb_r * nb_z) for i in range(len(t))]) / np.where(vb > 0, vb, np.nan)
        thb = theta95_series(t, np.nan_to_num(cb / cinf - 1, nan=0.0)).reshape(nb_r, nb_z)
        thb[(vb == 0).reshape(nb_r, nb_z)] = np.nan
        # cells
        thc = theta95_series(t, d)
        thc_f = np.where(np.isnan(thc), np.inf, thc)
        frac_a = float(vol[thc_f <= TARGET].sum() / vol.sum())
        i = np.searchsorted(t, TARGET)
        w = (TARGET - t[i - 1]) / (t[i] - t[i - 1])
        d44 = (1 - w) * d[i - 1] + w * d[i]
        frac_b = float(vol[np.abs(d44) <= TOL].sum() / vol.sum())
        reg = {}
        for rn, msk in (("whole volume", np.ones_like(layer)), ("layer above the upper impeller", layer), ("rest (below)", ~layer)):
            rms = np.sqrt((d[:, msk] ** 2 * vol[msk]).sum(1) / vol[msk].sum())
            reg[rn] = float(theta95_series(t, rms[:, None])[0])
        res[k] = dict(C_inf=cinf, theta95_volume_ami=aj[k]["theta95_volume_CoV"], frac_mixed_from_4p4=frac_a,
                      frac_within_at_4p4=frac_b, theta95_regions=reg,
                      cell_theta95_pct={p: wpct(thc_f, vol, p) for p in (50, 90, 99)},      # volume-weighted; inf = not mixed by the end
                      cells_not_mixed_at_end_frac=float(vol[~np.isfinite(thc_f)].sum() / vol.sum()))
        # outputs
        FIG.mkdir(parents=True, exist_ok=True)
        tag = name.split()[0].replace("/", "_")
        with open(FIG / f"mixmap_z{tag}_{k}.csv", "w") as f:
            f.write("r_mid_mm,z_mid_mm,theta95_s\n")
            for a in range(nb_r):
                for b in range(nb_z):
                    if vb[a * nb_z + b] > 0:
                        v_ = thb[a, b]
                        f.write(f"{(a + .5) * DR * 1e3:.1f},{(b + .5) * DZ * 1e3:.1f},{'' if np.isnan(v_) else f'{v_:.3f}'}\n")
        res[k]["map"] = thb
    res["grid"] = (nb_r, nb_z)
    return res


def plot(R):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 4, figsize=(15, 5.2), sharey=True, constrained_layout=True)
    vmax = max(np.nanmax(np.where(np.isnan(R[n][k]["map"]), 0, R[n][k]["map"])) for n in R for k in TR)
    for ax, (n, k) in zip(axs, [(n, k) for n in R for k in TR]):
        m = R[n][k]["map"]
        nb_r, nb_z = m.shape
        mm = np.ma.masked_invalid(m)
        im = ax.pcolormesh(np.arange(nb_r + 1) * DR * 1e3, np.arange(nb_z + 1) * DZ * 1e3, mm.T, vmin=0, vmax=vmax, cmap="viridis")
        ax.contour((np.arange(nb_r) + .5) * DR * 1e3, (np.arange(nb_z) + .5) * DZ * 1e3, mm.T, levels=[TARGET], colors="w", linewidths=1.2)
        ax.axhline(R[n]["z_layer_bottom_mm"], color="r", lw=0.8, ls="--")
        ax.set_title(f"{n}, {TR[k]}\n(white: θ95 = {TARGET} s; red: top of upper blades)", fontsize=9)
        ax.set_xlabel("r (mm)")
    axs[0].set_ylabel("z (mm)")
    fig.colorbar(im, ax=axs, label="θ95 of the azimuthal mean (s after injection)")
    fig.savefig(FIG / "mixmap_rz.png", dpi=130)
    plt.close(fig)


def fmt(x):
    return "> end" if x != x else f"{x:.2f} s"


def main():
    R = {n: analyse(n, c) for n, c in CASES.items()}
    plot(R)
    L = ["# Local mixing-time map from the saved tracer fields (24/54 and 17/47 mm AMI runs)", "",
         "> Impeller heights 17/47 mm are a **sensitivity test**, not a geometry estimate; 24/54 mm results are conditional on those "
         "heights. Model results only (nothing compared with measured data); 4.4 s is the reference value. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/mixmap.py` from the saved fields (no new runs).", "",
         "**Method.** Deviation d = C/C∞ − 1 (C∞ the conserved volume mean); mixed = |d| ≤ 5 %. θ95 = the last saved time with |d| > 5 %, "
         "moved to the interpolated crossing with the next save. r–z map: volume-weighted azimuthal means in 2 mm × 2 mm bins "
         "(a bin's θ95 is a lower bound for its cells, because the azimuthal mean hides azimuthal non-uniformity). Region θ95: the last "
         "time the region's volume-weighted RMS of d exceeds 5 % (equal to the CoV criterion for the whole volume). "
         "**Time resolution is the save interval**: 1.0 s at 24/54 mm, 0.5 s at 17/47 mm; the whole-volume value from the saves is "
         "shown beside the time-resolved value (ami.json) as a check.", "",
         "## Summary", "",
         "| quantity | " + " | ".join(f"{n} {TR[k]}" for n in R for k in TR) + " |", "|---|" + "---|" * 4]
    cols = [(n, k) for n in R for k in TR]
    row = lambda lab, f: L.append(f"| {lab} | " + " | ".join(f(R[n], R[n][k]) for n, k in cols) + " |")   # noqa: E731
    row("saves after injection (interval)", lambda a, b: f"{a['n_saves']} ({a['dt_save']:.1f} s), to {a['t_end']:.1f} s")
    row("θ95 whole volume, time-resolved (ami.json)", lambda a, b: f"{b['theta95_volume_ami']:.2f} s")
    row("θ95 whole volume, from the saves", lambda a, b: fmt(b["theta95_regions"]["whole volume"]))
    row("θ95 layer above the upper impeller", lambda a, b: fmt(b["theta95_regions"]["layer above the upper impeller"]))
    row("θ95 rest (below the top of the upper blades)", lambda a, b: fmt(b["theta95_regions"]["rest (below)"]))
    row("layer: z from / share of volume", lambda a, b: f"{a['z_layer_bottom_mm']:.2f} mm / {a['layer_volume_frac']*100:.0f} %")
    row("**volume mixed from 4.4 s on** (cell θ95 ≤ 4.4 s)", lambda a, b: f"{b['frac_mixed_from_4p4']*100:.0f} %")
    row("volume within ±5 % at 4.4 s (instantaneous)", lambda a, b: f"{b['frac_within_at_4p4']*100:.0f} %")
    row("cell θ95 reached by 50 / 90 / 99 % of the volume", lambda a, b: " / ".join("> end" if b["cell_theta95_pct"][p] == float("inf") else f"{b['cell_theta95_pct'][p]:.1f}" for p in (50, 90, 99)) + " s")
    row("volume not mixed at the last save", lambda a, b: f"{b['cells_not_mixed_at_end_frac']*100:.1f} %")
    L += ["", "![r–z map](figures/mixmap/mixmap_rz.png)", "",
          "Per-bin values: `results/figures/mixmap/mixmap_z<heights>_<C>.csv` (r, z bin centres in mm, θ95 in s; empty = not mixed "
          "by the last save)."]
    OUT.write_text("\n".join(L) + "\n")
    FIG.mkdir(parents=True, exist_ok=True)
    js = {n: {k: (v if k not in TR else {kk: vv for kk, vv in v.items() if kk != "map"}) for k, v in R[n].items() if k != "grid"} for n in R}
    (FIG / "mixmap_summary.json").write_text(json.dumps(js, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
