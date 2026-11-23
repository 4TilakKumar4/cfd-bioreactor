#!/usr/bin/env python3
"""Rung 4 morning report: run status, convergence, down-pumping, power, gas, provisional kLa -> markdown.

Reads cases/rung4_ambrBlades2p (or CASE) and writes results/rung4_report.md plus figures in
results/figures/rung4_ambrBlades2p/. With --csv, also writes the ladder rows (results/ladder.csv).

Everything from this run is PROVISIONAL: the MRF zones inject energy (rung 2: 9.6 mW with no blades; rung 2b,
omega = 0: none), so epsilon, and everything derived from it (kLa), is affected. The report header says so.

Sources of every number (all relative to CASE):
  run status    log.reactingTwoPhaseEulerFoam* (time steps, ExecutionTime, FOAM FATAL), run.pid, controlDict
  torque/forces postProcessing/impeller{Lower,Upper}Forces/*/{force,moment}.dat (coded impellerForces2p:
                p_rgh pressure + alpha_w mu_eff viscous, N and N m)
  holdup, eps   postProcessing/tankAverage/*/volFieldValue.dat (volAverage alpha.air, epsilon.water)
  gas balance   postProcessing/spargerGas, topGas (sum alphaPhi.air, m^3/s; inflow < 0)
  down-pumping  postProcessing/belowLowerDisc, belowUpperDisc (areaAverage U.water over the MRF-zone disc
                r < 16 mm at z = 12.01 / 42.01 mm), postProcessing/belowImpellerProbes/*/U.water (rings)
  slices        postProcessing/surfaces/<latest>/yNormal.vtp
  kLa           latest time folder: alpha.air, epsilon.water (cell values) x cell volumes V (CASE/0/V,
                written by Allrun with writeCellVolumes)
  top influx    postProcessing/topGasMag (sumMag alphaPhi.*): influx = (sumMag - sum) / 2

Gates (RUNG4_TWOWAY.md Phase C) are tabulated first: G-top, G-pump, G-arrive, G-balance, G-drift (0.5 s and
2 s windows), G-gassed (gassed / ungassed N_p on the same mesh, rung 3 L1).

Statistics: averages over the last --window seconds of simulated time (default 0.5 s). Drift = change between
the means of the two halves of that window, in % of the first half; pass if |drift| < 5 %. If the run is
shorter than 2 windows' worth of meaningful data, the check is reported as NOT EVALUABLE, never as passed.

Usage:
  python3 scripts/post/rung4_morning.py [CASE] [--window 2.0] [--csv]
"""
import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import (REPO, append_ladder, column, ladder_row, mrf_rpm, n_cells, read_dat_named, read_internal,
                    rel, time_dirs, wall_time_info)  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LOG = "log.reactingTwoPhaseEulerFoam"
D_IMP = 0.026            # impeller diameter, m (rung 3, make_pbt_stl.py)
RHO_W = 1027.11          # case water density (volume mean of thermo:rho.water; rho0 1027 + p/(R T))
NU_W = 1.027e-3 / 1027.0 # mu / rho0
D_O2 = 3.05e-9           # m^2/s (reference case: nu/(Pr Le))
D_B = 3e-3               # bubble diameter, m (phaseProperties d0)
Q_SET = 10e-6 / 60       # 10 mL/min in m^3/s
NP_REF_TOTAL = 1.34      # Xu Table 1, both impellers together (professor, 2026-11-13)
KLA_XU = 2.0             # 1/h, Xu Table 2 kLa model, 300 rpm, 0.04 vvm
HOLDUP_REF = 1.638e-4    # reference case volAverage(alpha.air) at t = 8 s (its postProcessing/monitor)
# Ungassed reference ON THE SAME MESH (rung 3 L1, cases/rung3_ambrBlades1p/meshStudy/L1; results/ladder.csv)
RUNG3 = {"Np_impellerLower": 0.800797, "Np_impellerUpper": 0.742208, "Np_total": 1.54301}
RUNG3_MESH = "rung 3 L1 (blade level 1)"
G_TOP_FRAC = 0.01        # G-top: air influx through the top < 1 % of the sparge rate
G_ARRIVE = 0.5           # G-arrive: top outflow > 50 % of inflow
G_BAL = 0.08             # G-balance: |out/in - 1| < 8 % over the last 0.5 s (Xing et al. 2024)
G_DRIFT = 5.0            # G-drift: < 5 % over the last 0.5 s, then the last 2 s
T_SKIP = 0.002           # whole-run gates ignore the first 2 ms after EVERY start or restart: step 1
                         # re-initialises p (F_z ~ -5.6 N for one step at t = 0, also seen in Phase 2)
TORQUE_WARN = 0.25       # warn (never stop) if per-impeller N_p is more than +-25 % from ungassed rung 3 L1


def start_times(case, fo):
    """Start times of the run segments that wrote postProcessing/<fo> (its numeric sub-folder names)."""
    base = Path(case) / "postProcessing" / fo
    return sorted(float(d.name) for d in base.iterdir() if d.is_dir()) if base.exists() else []


def keep_mask(t, starts, skip=None):
    """True where t is NOT within the first `skip` s (default T_SKIP) after the start of any run segment:
    each start or restart re-initialises the pressure, and the first steps are not physical."""
    skip = T_SKIP if skip is None else skip
    m = np.ones(len(t), bool)
    for s in starts:
        m &= ~((t >= s) & (t < s + skip))
    return m


def torque_ratios(case, t_end, win, N):
    """Gassed / ungassed (rung 3 L1) N_p per impeller from impeller*Forces moment.dat (pure-water reference),
    mean over the last `win` s (start-up steps excluded). {imp: (Np, ratio)}."""
    out = {}
    for imp in ("Lower", "Upper"):
        nm, m = dat(case, f"impeller{imp}Forces", "moment.dat")
        if m is None:
            continue
        keep = keep_mask(m[:, 0], start_times(case, f"impeller{imp}Forces")) & (m[:, 0] >= t_end - win)
        if keep.sum() < 3:
            continue
        mz = m[keep, column(nm, "total_z")].mean()
        npi = 2 * math.pi * N * abs(mz) / (RHO_W * N**3 * D_IMP**5)
        out[imp] = (npi, npi / RUNG3[f"Np_impeller{imp}"])
    return out


def fnum(x, f=".4g"):
    return "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else format(x, f)


def window_stats(t, y, t_end, win):
    """Mean over [t_end - win, t_end], drift between halves (%). None if the window is not covered."""
    if len(t) == 0 or t[0] > t_end - win + 1e-9:
        return None
    m = t >= t_end - win
    h = t >= t_end - win / 2
    a, b = y[m & ~h], y[h]
    if len(a) < 3 or len(b) < 3:
        return None
    return dict(mean=y[m].mean(), drift=(b.mean() / a.mean() - 1) * 100 if a.mean() != 0 else float("nan"),
                n=int(m.sum()))


def dat(case, fo, fname):
    """(names, rows) over all start-time folders. Names are expanded for vector columns written as
    '(x y z)' (surfaceFieldValue/volFieldValue headers list one name per vector): 'f' -> f_x f_y f_z.
    Folders whose headers differ (a field added to a monitor between segments) are aligned by column name;
    a column missing from a folder is NaN there. When a time appears twice, the later folder wins."""
    base = Path(case) / "postProcessing" / fo
    if not base.exists():
        return None, None
    segs = []
    for d in sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name)):
        f = d / fname
        if not f.exists():
            continue
        names, rows = None, []
        for line in f.read_text().splitlines():
            if line.startswith("#"):
                h = line[1:].split()
                if h and h[0] == "Time":
                    names = h
                continue
            if not line.strip():
                continue
            if names and "(" in line and len(names) < len(line.replace("(", " ").replace(")", " ").split()):
                parts = re.findall(r"\([^)]*\)|\S+", line)
                exp = []
                for nm, p in zip(names, parts):
                    exp += [f"{nm}_{c}" for c in "xyz"] if p.startswith("(") else [nm]
                names = exp
            rows.append([float(v) for v in line.replace("(", " ").replace(")", " ").split()])
        if rows:
            n = len(rows[-1])
            rows = [r for r in rows if len(r) == n]          # drop a half-written last line
            if names is None or len(names) != n:
                names = ["Time"] + [f"col{i}" for i in range(1, n)]
            segs.append((names, rows))
    if not segs:
        return None, None
    names = max((s[0] for s in segs), key=len)
    if any(s[0] != names and not set(s[0]) <= set(names) for s in segs):
        names = segs[-1][0]                                  # incompatible headers: keep the last folder's
    byt = {}
    for nm, rows in segs:
        idx = [nm.index(c) if c in nm else None for c in names]
        for r in rows:
            byt[r[0]] = [r[i] if i is not None else float("nan") for i in idx]
    return names, np.array([byt[k] for k in sorted(byt)])


def run_status(case):
    logs = sorted(case.glob(LOG + "*"))
    txt = "\n".join(p.read_text(errors="replace") for p in logs if not p.name.endswith("timingTest"))
    times = sorted(float(x) for x in re.findall(r"^Time = ([-\deE.+]+)", txt, re.M))
    fatal = re.findall(r"FOAM FATAL.*?\n(?:.*\n){0,6}", txt)
    fpe = bool(re.search(r"sigFpe::sigHandler|^\[\d+\] #\d+ .*sigFpe|Floating point exception \(core", txt, re.M))
    cur = case / LOG
    ended = bool(re.search(r"^End\s*$", cur.read_text(errors="replace"), re.M)) if cur.exists() else False
    ctrl = (case / "system" / "controlDict").read_text()
    end_time = float(re.search(r"^endTime\s+([-\deE.+]+);", ctrl, re.M).group(1))
    alive = False
    pidf = case / "run.pid"
    if pidf.exists():
        pid = pidf.read_text().strip()
        alive = subprocess.run(["ps", "-p", pid], capture_output=True).returncode == 0
    co = re.findall(r"Courant Number mean: \S+ max: (\S+)", txt)
    ur = re.findall(r"Max Ur Courant Number = (\S+)", txt)
    dts = re.findall(r"^deltaT = (\S+)", txt, re.M)
    return dict(t=times[-1] if times else 0.0, steps=len(times), fatal=fatal, fpe=fpe, ended=ended,
                end_time=end_time, alive=alive, logs=[p.name for p in logs],
                co_max=max(map(float, co[-200:])) if co else None,
                ur_max=max(map(float, ur[-200:])) if ur else None,
                dt_last=float(dts[-1]) if dts else None)


def fig_series(path, series, ylabel, title, zero=True):
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for lab, (t, y) in series.items():
        ax.plot(t, y, lw=0.9, label=lab)
    if zero:
        ax.axhline(0, color="k", lw=0.6)
    ax.set_xlabel("simulated time (s)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def slice_figs(case, figdir):
    """U.water (|U|, U_z) and log10(alpha.air) on the y = 0 plane, latest surfaces folder."""
    try:
        import matplotlib.tri as mtri
        import pyvista as pv
    except ImportError:
        return None, "pyvista not installed"
    base = case / "postProcessing" / "surfaces"
    if not base.exists():
        return None, "no postProcessing/surfaces"
    ts = sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name))
    for tdir in reversed(ts):
        f = tdir / "yNormal.vtp"
        if f.exists():
            break
    else:
        return None, "no yNormal.vtp"
    m = pv.read(f).triangulate()
    pts = m.points
    tri = mtri.Triangulation(pts[:, 0] * 1e3, pts[:, 2] * 1e3, m.faces.reshape(-1, 4)[:, 1:])
    U = m.point_data["U.water"]
    a = np.clip(m.point_data["alpha.air"], 1e-8, 1)
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.6))
    for ax, val, lab, rng, cmap in [
        (axs[0], np.linalg.norm(U, axis=1), "|U.water| (m/s)", (0, 0.45), "viridis"),
        (axs[1], U[:, 2], "U_z,water (m/s)", (-0.2, 0.2), "RdBu_r"),
        (axs[2], np.log10(a), "log10 alpha.air", (-6, -1), "magma")]:
        c = ax.tripcolor(tri, val, shading="gouraud", vmin=rng[0], vmax=rng[1], cmap=cmap)
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm)")
        ax.set_title(lab, fontsize=10)
        fig.colorbar(c, ax=ax, shrink=0.8)
    axs[0].set_ylabel("z (mm)")
    fig.suptitle(f"{case.name}, y = 0 plane, t = {tdir.name} s (PROVISIONAL)", fontsize=10)
    fig.tight_layout()
    out = figdir / "slice_y0.png"
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out, tdir.name


def probes_ring_uz(case, t_end, win):
    """Mean U_z per ring (z, r) over the window from the probes file (48 probes, 8 per ring)."""
    base = case / "postProcessing" / "belowImpellerProbes"
    if not base.exists():
        return None
    rows = {}
    for d in sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name)):
        f = d / "U.water"
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            v = line.replace("(", " ").replace(")", " ").split()
            rows[float(v[0])] = np.array(v[1:], float).reshape(-1, 3)
    if not rows:
        return None
    t = np.array(sorted(rows))
    U = np.array([rows[k] for k in t])           # (nt, 48, 3)
    m = t >= t_end - win
    if m.sum() < 3:
        m = t >= t[len(t) // 2]
    uz = U[m, :, 2].mean(0).reshape(2, 3, 8).mean(2)   # (z, r)
    return {(z, r): uz[i, j] for i, z in enumerate((12, 42)) for j, r in enumerate((4, 8, 12))}


def kla_estimate(case, tdir):
    """Volume-averaged kL a from the cell fields of time folder tdir (Higbie, Kolmogorov renewal)."""
    a_f, e_f = tdir / "alpha.air", tdir / "epsilon.water"
    v_f = case / "0" / "V"
    if not (a_f.exists() and e_f.exists() and v_f.exists()):
        return None
    alpha = np.atleast_1d(read_internal(a_f))
    eps = np.clip(np.atleast_1d(read_internal(e_f)), 0, None)
    V = read_internal(v_f)
    if alpha.size == 1:
        alpha = np.full_like(V, alpha.item())
    if eps.size == 1:
        eps = np.full_like(V, eps.item())
    kL = 2 / math.sqrt(math.pi) * math.sqrt(D_O2) * (eps / NU_W) ** 0.25     # m/s
    a = 6 * alpha / D_B                                                      # 1/m
    local = (kL * a * V).sum() / V.sum() * 3600
    eps_m, alpha_m = (eps * V).sum() / V.sum(), (alpha * V).sum() / V.sum()
    meanfield = 2 / math.sqrt(math.pi) * math.sqrt(D_O2) * (eps_m / NU_W) ** 0.25 * 6 * alpha_m / D_B * 3600
    return dict(local=local, meanfield=meanfield, eps=eps_m, alpha=alpha_m, time=tdir.name)


def latest_fields_dir(case):
    """Newest time folder holding alpha.air: reconstructed root first, else processor0 is not usable."""
    for p in reversed(time_dirs(case)):
        if (p / "alpha.air").exists() and float(p.name) > 0:
            return p
    return None


def gates(case, t_end, N):
    """Phase C gate table (RUNG4_TWOWAY.md). Returns markdown lines."""
    out = ["## Gates (RUNG4_TWOWAY.md Phase C)\n",
           "| gate | criterion | value | pass | source |", "|---|---|---|---|---|"]
    row = lambda g, c, v, ok, s: out.append(f"| {g} | {c} | {v} | {ok} | {s} |")
    yes = lambda b: "**yes**" if b else "**NO**"
    n_sp, sp = dat(case, "spargerGas", "surfaceFieldValue.dat")
    n_t, tg = dat(case, "topGas", "surfaceFieldValue.dat")
    n_m, tm = dat(case, "topGasMag", "surfaceFieldValue.dat")
    qin = -sp[:, column(n_sp, "sum(alphaPhi.air)")].mean() if sp is not None else Q_SET
    # G-top
    if tg is not None and tm is not None:
        k = min(len(tg), len(tm))
        st_t = start_times(case, "topGas")
        keep = keep_mask(tg[:k, 0], st_t)
        infl = ((tm[:k, column(n_m, "sumMag(alphaPhi.air)")] - tg[:k, column(n_t, "sum(alphaPhi.air)")]) / 2)[keep]
        water = np.abs(tg[keep_mask(tg[:, 0], st_t), column(n_t, "sum(alphaPhi.water)")])
        row("G-top", f"air influx at top < {G_TOP_FRAC:.0%} of sparge rate; water flux ~ 0 (whole run after the first 2 ms)",
            f"max air influx {infl.max():.2e} m^3/s ({infl.max() / Q_SET * 100:.3f} %); "
            f"max water flux {water.max():.2e} m^3/s ({water.max() / Q_SET * 100:.3f} %)",
            yes(infl.max() < G_TOP_FRAC * Q_SET and water.max() < G_TOP_FRAC * Q_SET), "topGas, topGasMag")
    else:
        row("G-top", "air influx < 1 % of sparge rate", "no topGas/topGasMag data", "NOT EVALUABLE", "")
    # G-pump (revised 2026-11-20): blades-only F_z (pure-water reference, impeller*Split) > 0 and disc U_z < 0.
    # Hub forces are logged, not gated: gas pockets under the hubs change them without any change in pumping.
    msgs, hubs, ok, have = [], [], True, False
    for imp in ("Lower", "Upper"):
        ns, s = dat(case, f"impeller{imp}Split", "split.dat")
        if s is not None:
            have = True
            k = keep_mask(s[:, 0], start_times(case, f"impeller{imp}Split"))
            bmin = s[k, column(ns, "blades_Fz")].min()
            hz = s[k, column(ns, "hub_Fz")]
            msgs.append(f"min blades F_z {imp.lower()} {bmin:+.2e} N (from t = {s[0, 0]:.3f} s)")
            hubs.append(f"hub F_z {imp.lower()} {hz.min():+.2e} to {hz.max():+.2e} N")
            ok &= bmin > 0
    for d in ("belowLowerDisc", "belowUpperDisc"):
        nd, a = dat(case, d, "surfaceFieldValue.dat")
        if a is not None:
            umax = a[keep_mask(a[:, 0], start_times(case, d)), 3].max()
            msgs.append(f"max disc U_z {d[5:10].lower()} {umax:+.4f} m/s")
            ok &= umax < 0
    if not have:
        msgs.append("no blades-only record yet (impeller*Split starts at the 0.327 s restart; "
                    "before it see results/rung4_fz_split.md)")
    row("G-pump", "blades-only F_z > 0 (pure-water ref.) and disc U_z < 0, both impellers (whole run, "
        "first 2 ms after each start skipped)", "; ".join(msgs), yes(ok and have), "impeller*Split, below*Disc")
    if hubs:
        row("hub forces (logged, not a gate)", "-", "; ".join(hubs), "-", "impeller*Split")
    tr = torque_ratios(case, t_end, 0.5, N)
    if tr:
        warn = [imp for imp, (_, r) in tr.items() if abs(r - 1) > TORQUE_WARN]
        row("torque check (warning only)", "per-impeller N_p within +-25 % of ungassed rung 3 L1, last 0.5 s",
            "; ".join(f"{imp.lower()} N_p {v[0]:.4f} = {v[1]:.3f} x ungassed" for imp, v in tr.items()),
            ("**WARNING**: " + ", ".join(warn)) if warn else "ok", "impeller*Forces (pure-water ref.)")
    ng, hg = dat(case, "hubGas", "hubGas.dat")
    if hg is not None:
        row("gas pockets under hubs (logged)", "-",
            f"latest t = {hg[-1, 0]:.3f} s: lower alpha_max {hg[-1, 1]:.3f}, V_gas {hg[-1, 2]:.2e} m^3; "
            f"upper alpha_max {hg[-1, 3]:.3f}, V_gas {hg[-1, 4]:.2e} m^3", "-", "hubGas")
    # G-arrive and G-balance
    t_arr = None
    if tg is not None:
        qo = tg[:, column(n_t, "sum(alphaPhi.air)")]
        hit = np.nonzero(qo > G_ARRIVE * qin)[0]
        t_arr = tg[hit[0], 0] if len(hit) else None
        row("G-arrive", "top outflow > 50 % of inflow", f"t = {t_arr:.3f} s" if t_arr is not None
            else f"not yet (top outflow now {qo[-1] / qin * 100:.1f} % of inflow)",
            "reached" if t_arr is not None else "not yet", "topGas, spargerGas")
        if t_arr is not None and t_end - 0.5 >= t_arr:
            m = tg[:, 0] >= t_end - 0.5
            r = qo[m].mean() / qin
            row("G-balance", "out/in within 8 %, last 0.5 s", f"out/in = {r:.3f}", yes(abs(r - 1) < G_BAL),
                "topGas, spargerGas")
        else:
            row("G-balance", "out/in within 8 %, last 0.5 s", "needs 0.5 s after G-arrive", "NOT EVALUABLE", "")
    # G-drift
    n_a, ta = dat(case, "tankAverage", "volFieldValue.dat")
    qty = {}
    if ta is not None:
        qty["holdup"] = (ta[:, 0], ta[:, column(n_a, "volAverage(alpha.air)")])
        qty["mean eps"] = (ta[:, 0], ta[:, column(n_a, "volAverage(epsilon.water)")])
    for imp in ("Lower", "Upper"):
        nm, m = dat(case, f"impeller{imp}Forces", "moment.dat")
        if m is not None:
            qty[f"M_z {imp.lower()}"] = (m[:, 0], m[:, column(nm, "total_z")])
    for w in (0.5, 2.0):
        vals, ok, ev = [], True, True
        for k, (t, y) in qty.items():
            s = window_stats(t, y, t_end, w)
            if s is None:
                ev = False
                break
            vals.append(f"{k} {s['drift']:+.2f} %")
            ok &= abs(s["drift"]) < G_DRIFT
        row(f"G-drift ({w:g} s)", f"holdup, mean eps, M_z per impeller change < 5 % over the last {w:g} s "
            "(second half vs first half)", "; ".join(vals) if ev else f"run shorter than {w:g} s",
            yes(ok) if ev else "NOT EVALUABLE", "tankAverage, impeller*Forces")
    # G-gassed
    vals = []
    for w in (2.0, 0.5):
        nps = {}
        for imp in ("Lower", "Upper"):
            if f"M_z {imp.lower()}" in qty:
                s = window_stats(*qty[f"M_z {imp.lower()}"], t_end, w)
                if s:
                    nps[imp] = 2 * math.pi * N * abs(s["mean"]) / (RHO_W * N**3 * D_IMP**5)
        if len(nps) == 2:
            tot = sum(nps.values())
            vals = [f"lower {nps['Lower'] / RUNG3['Np_impellerLower']:.3f}",
                    f"upper {nps['Upper'] / RUNG3['Np_impellerUpper']:.3f}",
                    f"total {tot / RUNG3['Np_total']:.3f} (last {w:g} s)"]
            break
    row("G-gassed", f"gassed / ungassed N_p, same mesh ({RUNG3_MESH}); expect ~1",
        "; ".join(vals) if vals else "run shorter than 0.5 s", "reported" if vals else "NOT EVALUABLE",
        "impeller*Forces vs rung 3 L1 ladder rows")
    out.append("")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case", nargs="?", default=str(REPO / "cases" / "rung4_ambrBlades2p"))
    ap.add_argument("--window", type=float, default=0.5, help="averaging window, s of simulated time")
    ap.add_argument("--out", default=str(REPO / "results" / "rung4_report.md"))
    ap.add_argument("--csv", nargs="?", const=str(REPO / "results" / "ladder.csv"))
    ap.add_argument("--figdir", help="figure folder (default results/figures/<case name>)")
    a = ap.parse_args()
    case = Path(a.case).resolve()
    figdir = Path(a.figdir) if a.figdir else REPO / "results" / "figures" / case.name
    figdir.mkdir(parents=True, exist_ok=True)
    win = a.window
    rpm = mrf_rpm(case)
    N = rpm / 60
    md, rows = [], []
    md.append(f"# Rung 4 report: {case.name} (two-phase, meshed PBTs)\n")
    md.append("> [!warning] PROVISIONAL\n> Every number below is provisional until the MRF boundary artifact is "
              "fixed (rung 2: the bladeless MRF zones dissipate 9.6 mW with no blades; rung 2b, omega = 0: zero). "
              "epsilon, and so kLa, is directly affected. Nothing here is validated.\n")

    # ---------- run status ----------
    st = run_status(case)
    wt = wall_time_info(case, LOG)
    t_end = st["t"]
    revs = t_end * N
    md.append("## Run status\n")
    state = ("running" if st["alive"] else ("finished (End)" if st["ended"] and t_end >= st["end_time"] - 2 * (st["dt_last"] or 0) - 1e-9
                                            else "STOPPED before endTime"))
    md.append(f"| item | value | source |\n|---|---|---|\n"
              f"| state | {state} | run.pid / `End` in log |\n"
              f"| simulated time | {t_end:.4g} s of endTime {st['end_time']:g} s | {LOG} |\n"
              f"| revolutions | {revs:.1f} (at {rpm:.0f} rpm) | t x N |\n"
              f"| time steps | {st['steps']} (last deltaT {fnum(st['dt_last'], '.3g')} s) | {LOG} |\n"
              f"| wall time | {wt['note']} | {', '.join(st['logs'])} |\n"
              f"| max Courant (last 200 steps) | flow {fnum(st['co_max'], '.3f')}, Ur {fnum(st['ur_max'], '.3f')} "
              f"(limit maxCo 0.5) | {LOG} |\n"
              f"| errors | {'FATAL: ' + st['fatal'][0].strip()[:300] if st['fatal'] else ('floating point exception' if st['fpe'] else 'none found')} | {LOG} |\n")
    if wt["seconds"] and t_end > 0:
        md.append(f"Cost: {wt['seconds'] / t_end:,.0f} s wall per simulated second "
                  f"({wt['seconds'] / t_end / 3600:.1f} h/s).\n")

    # ---------- gates ----------
    md += gates(case, t_end, N)

    # ---------- convergence ----------
    md.append("## Convergence\n")
    convdir = figdir / "convergence"
    if (case / LOG).exists():
        r = subprocess.run([sys.executable, str(REPO / "scripts/post/plot_convergence.py"), LOG, "--out",
                            str(convdir)], cwd=case, capture_output=True, text=True)
        md.append(f"Figures: `{rel(convdir)}/` (plot_convergence.py; its own '% change' lines use the last 20 % "
                  f"of the record and are not the gate below).\n")
    md.append(f"**Statistical check** (gate: |drift| < 5 % between the two halves of the last {win:g} s):\n")
    md.append("| quantity | mean over window | drift | pass | source |\n|---|---|---|---|---|")
    checks = {}
    n_tank, d_tank = dat(case, "tankAverage", "volFieldValue.dat")
    series = {}
    if d_tank is not None:
        series["holdup"] = (d_tank[:, 0], d_tank[:, column(n_tank, "volAverage(alpha.air)")])
        series["mean eps.water"] = (d_tank[:, 0], d_tank[:, column(n_tank, "volAverage(epsilon.water)")])
    mz, fz = {}, {}
    for imp in ("Lower", "Upper"):
        nm, m = dat(case, f"impeller{imp}Forces", "moment.dat")
        nf, f = dat(case, f"impeller{imp}Forces", "force.dat")
        if m is not None:
            mz[imp] = (m[:, 0], m[:, column(nm, "total_z")])
            fz[imp] = (f[:, 0], f[:, column(nf, "total_z")])
            series[f"M_z {imp.lower()}"] = mz[imp]
    for k, (t, y) in series.items():
        s = window_stats(t, y, t_end, win)
        checks[k] = s
        if s is None:
            md.append(f"| {k} | n/a | n/a | NOT EVALUABLE (run shorter than {win:g} s) | postProcessing |")
        else:
            md.append(f"| {k} | {s['mean']:.4g} | {s['drift']:+.2f} % | {'yes' if abs(s['drift']) < 5 else 'NO'} "
                      f"| postProcessing ({s['n']} samples) |")
    md.append("")
    # gas balance
    n_sp, d_sp = dat(case, "spargerGas", "surfaceFieldValue.dat")
    n_top, d_top = dat(case, "topGas", "surfaceFieldValue.dat")
    gas = {}
    if d_sp is not None and d_top is not None:
        tin, qin = d_sp[:, 0], -d_sp[:, column(n_sp, "sum(alphaPhi.air)")]
        tout, qout = d_top[:, 0], d_top[:, column(n_top, "sum(alphaPhi.air)")]
        sin = window_stats(tin, qin, t_end, win) or dict(mean=qin[len(qin) // 2:].mean(), drift=float("nan"), n=0)
        sout = window_stats(tout, qout, t_end, win)
        gas = dict(qin=sin["mean"], qout=sout["mean"] if sout else None)
        md.append("**Gas balance** (gate: top outflow within 8 % of sparger inflow, Xing et al. 2024; and "
                  "sparger inflow within 2 % of 10 mL/min, reference gate G2):\n")
        md.append(f"- sparger inflow: {sin['mean']:.4e} m^3/s = {sin['mean'] * 6e7:.3f} mL/min "
                  f"({(sin['mean'] / Q_SET - 1) * 100:+.2f} % vs 10 mL/min) [spargerGas]")
        if sout:
            ratio = sout["mean"] / sin["mean"] if abs(sin["mean"]) > 1e-12 else float("nan")
            md.append(f"- top net outflow: {sout['mean']:.4e} m^3/s = {sout['mean'] * 6e7:.3f} mL/min; out/in = "
                      f"{ratio:.3f} -> {'PASS' if abs(ratio - 1) < 0.08 else 'FAIL'} [topGas]")
            if sout["mean"] < 0:
                md.append("- **net gas INFLOW through the top patch**: the open top is drawing air in "
                          "(see the top-BC note in the README).")
        else:
            md.append(f"- top outflow: NOT EVALUABLE (run shorter than {win:g} s)")
        md.append("")
        fig_series(figdir / "gas_balance.png", {"sparger in (-sum alphaPhi.air)": (tin, qin * 6e7),
                                                 "top out (sum alphaPhi.air)": (tout, qout * 6e7)},
                   "gas flow (mL/min)", "gas balance (PROVISIONAL)")
        md.append(f"![gas balance]({rel(figdir / 'gas_balance.png').replace('results/', '')})\n")

    # ---------- down-pumping ----------
    md.append("## Down-pumping\n")
    if fz:
        fig_series(figdir / "Fz.png", {f"{k.lower()} impeller": v for k, v in fz.items()}, "F_z (N)",
                   "axial force of the fluid on each impeller (> 0 = pumps down)")
        md.append(f"![F_z]({rel(figdir / 'Fz.png').replace('results/', '')})\n")
        md.append("Blades-only F_z (`impeller*Split`, pure-water reference) is the pumping check. Total F_z includes "
                  "the hub, which gas pockets under the hub can push negative without any change in pumping "
                  "(results/rung4_fz_split.md), so it is reported but not judged.\n")
        md.append("| impeller | F_z total incl. hub, mean (window) | blades-only F_z, mean (window) | "
                  "min blades-only F_z after first 10 % | M_z mean | sign as rung 3 (M_z < 0) |"
                  "\n|---|---|---|---|---|---|")
        for imp in fz:
            t, y = fz[imp]
            s = window_stats(t, y, t_end, win)
            sm = window_stats(*mz[imp], t_end, win)
            mmean = sm["mean"] if sm else mz[imp][1][len(t) // 2:].mean()
            ns, sp = dat(case, f"impeller{imp}Split", "split.dat")
            if sp is not None:
                tb, yb = sp[:, 0], sp[:, column(ns, "blades_Fz")]
                keep = keep_mask(tb, start_times(case, f"impeller{imp}Split"))
                tb, yb = tb[keep], yb[keep]
                sb = window_stats(tb, yb, t_end, win)
                i0 = int(0.1 * len(tb))
                bmin = yb[i0:].min()
                bcol = (f"{fnum(sb['mean'] if sb else None, '+.3e')} N | {bmin:+.3e} N "
                        f"({'> 0 OK' if bmin > 0 else 'REVERSED'})")
            else:
                bcol = "n/a | n/a (no impeller*Split record)"
            md.append(f"| {imp.lower()} | {fnum(s['mean'] if s else None, '+.3e')} N | {bcol} | {mmean:+.3e} N m | "
                      f"{'yes' if mmean < 0 else 'NO'} |")
        md.append("")
    disc = {}
    for d, lab in (("belowLowerDisc", "z = 12 mm (below lower)"), ("belowUpperDisc", "z = 42 mm (below upper)")):
        n_d, a_d = dat(case, d, "surfaceFieldValue.dat")
        if a_d is not None:
            disc[lab] = (a_d[:, 0], a_d[:, 3])   # areaAverage(U.water) z component
    if disc:
        fig_series(figdir / "Uz_below.png", disc, "area-mean U_z (m/s)",
                   "mean U_z,water over the MRF-zone disc (r < 16 mm) below each impeller (< 0 = down)")
        md.append(f"![U_z below]({rel(figdir / 'Uz_below.png').replace('results/', '')})\n")
        for lab, (t, y) in disc.items():
            s = window_stats(t, y, t_end, win)
            v = s["mean"] if s else y[len(y) // 2:].mean()
            md.append(f"- disc {lab}: mean U_z = {v:+.4f} m/s "
                      f"({'window mean' if s else 'second half of record'}; max over record {y.max():+.4f}) "
                      f"-> {'down OK' if y.max() < 0 else 'NOT always < 0'} [{'belowLowerDisc' if '12' in lab else 'belowUpperDisc'}]")
    rings = probes_ring_uz(case, t_end, win)
    if rings:
        md.append("\nProbe rings (mean U_z over 8 angles, m/s) [belowImpellerProbes]:\n")
        md.append("| z | r = 4 mm | r = 8 mm | r = 12 mm |\n|---|---|---|---|")
        for z in (12, 42):
            md.append(f"| {z} mm | " + " | ".join(f"{rings[(z, r)]:+.4f}" for r in (4, 8, 12)) + " |")
        md.append("")
    sl, sl_t = slice_figs(case, figdir)
    if sl:
        md.append(f"![slice]({rel(sl).replace('results/', '')})\n\ny = 0 plane at t = {sl_t} s "
                  f"(postProcessing/surfaces/{sl_t}/yNormal.vtp).\n")
    else:
        md.append(f"Slice: not drawn ({sl_t}).\n")

    # ---------- power ----------
    md.append("## Power (gassed)\n")
    nps = {}
    for imp, (t, y) in mz.items():
        s = window_stats(t, y, t_end, win)
        if s:
            nps[imp] = 2 * math.pi * N * abs(s["mean"]) / (RHO_W * N**3 * D_IMP**5)
    if len(nps) == 2:
        tot = sum(nps.values())
        md.append("| | gassed N_p (CFD, rung 4) | ungassed N_p (rung 3, L1, same mesh) | gassed/ungassed | vs 1.34 (total) |\n"
                  "|---|---|---|---|---|")
        for imp in ("Lower", "Upper"):
            r3 = RUNG3[f"Np_impeller{imp}"]
            md.append(f"| {imp.lower()} | {nps[imp]:.4f} | {r3:.4f} | {nps[imp] / r3:.3f} | - |")
        md.append(f"| **total** | **{tot:.4f}** | {RUNG3['Np_total']:.4f} | {tot / RUNG3['Np_total']:.3f} "
                  f"| {(tot / NP_REF_TOTAL - 1) * 100:+.1f} % |\n")
        md.append(f"N_p = 2 pi N |M_z| / (rho N^3 D^5), rho = {RHO_W:g} kg/m^3 (water), D = {D_IMP} m, "
                  f"M_z averaged over the last {win:g} s.\n")
    else:
        md.append(f"NOT EVALUABLE: the run is shorter than the {win:g} s averaging window.\n")

    # ---------- gas ----------
    md.append("## Gas holdup\n")
    hs = checks.get("holdup")
    if hs:
        md.append(f"- volume-averaged holdup: {hs['mean']:.3e} (reference case, bladeless, t = 8 s: "
                  f"{HOLDUP_REF:.3e}; cases/reference/.../postProcessing/monitor) [tankAverage]\n")
    elif d_tank is not None:
        md.append(f"- holdup at the last sample: {series['holdup'][1][-1]:.3e} (window not covered) [tankAverage]\n")
    fdir = latest_fields_dir(case)
    kla = kla_estimate(case, fdir) if fdir else None

    # ---------- kLa ----------
    md.append("## kLa (post-hoc, PROVISIONAL, not a result)\n")
    md.append("> [!caution]\n> epsilon is inflated by the MRF artifact, so this kLa is not a result. It only "
              "shows the order of magnitude the workflow would give.\n")
    if kla:
        md.append(f"Higbie penetration with Kolmogorov renewal (Xing Eq. 5 form): k_L = (2/sqrt(pi)) sqrt(D_O2) "
                  f"(eps/nu)^(1/4), a = 6 alpha / d_b; D_O2 = {D_O2:g} m^2/s, d_b = {D_B * 1e3:g} mm, "
                  f"nu = {NU_W:.3g} m^2/s. Fields at t = {kla['time']} s.\n")
        md.append(f"| estimate | kLa (1/h) | vs Xu 2.0 1/h |\n|---|---|---|\n"
                  f"| cell-local k_L a, volume-averaged | {kla['local']:.3g} | {(kla['local'] / KLA_XU - 1) * 100:+.0f} % |\n"
                  f"| from tank means (eps {kla['eps']:.3g} m^2/s^3, holdup {kla['alpha']:.3g}) | "
                  f"{kla['meanfield']:.3g} | {(kla['meanfield'] / KLA_XU - 1) * 100:+.0f} % |\n")
    else:
        md.append("NOT EVALUABLE: no reconstructed time folder with alpha.air and epsilon.water.\n")

    # ---------- ladder ----------
    common = dict(mesh=RUNG3_MESH, n_cells=n_cells(case), iterations=st["steps"],
                  avg_window=f"{max(t_end - win, 0):.3g}-{t_end:.3g} s", rpm=f"{rpm:.0f}")
    prov = "PROVISIONAL (MRF energy artifact)"
    if len(nps) == 2:
        for imp in ("Lower", "Upper"):
            rows.append(ladder_row(case.name, case, f"Np_gassed_impeller{imp}", nps[imp], "-", None,
                                   note=f"{prov}; ungassed rung 3 {RUNG3['Np_impeller' + imp]:.4f}", **common))
        rows.append(ladder_row(case.name, case, "Np_gassed_total", sum(nps.values()), "-", NP_REF_TOTAL,
                               note=f"{prov}; target = total of both impellers (Xu Table 1); {wt['note']}",
                               **common))
    if hs:
        rows.append(ladder_row(case.name, case, "holdup", hs["mean"], "-", None,
                               note=f"{prov}; drift {hs['drift']:+.2f} %; reference case 1.64e-4", **common))
    if checks.get("mean eps.water"):
        e = checks["mean eps.water"]
        rows.append(ladder_row(case.name, case, "mean_epsilon_water", e["mean"], "m^2/s^3", None,
                               note=f"{prov}; drift {e['drift']:+.2f} %", **common))
    if gas.get("qout") is not None and abs(gas.get("qin") or 0) > 1e-12:
        rows.append(ladder_row(case.name, case, "gas_out_over_in", gas["qout"] / gas["qin"], "-", 1.0,
                               note=f"{prov}; gate |error| < 8 % (Xing 2024)", **common))
    if abs(gas.get("qin") or 0) > 1e-12:
        rows.append(ladder_row(case.name, case, "gas_in_mL_min", gas["qin"] * 6e7, "mL/min", 10.0,
                               note="gate G2: within 2 %", **common))
    if kla:
        rows.append(ladder_row(case.name, case, "kLa_posthoc_higbie", kla["local"], "1/h", KLA_XU,
                               note=f"{prov}; NOT a result: eps affected by MRF artifact; Xu kLa model 300 rpm "
                                    f"0.04 vvm; d_b 3 mm, D_O2 3.05e-9", **common))
    md.append("## Ladder rows\n")
    md.append("| quantity | value | reference | error % |\n|---|---|---|---|")
    for r in rows:
        md.append(f"| {r['quantity']} | {r['value']} {r['unit']} | {r['reference']} | {r['error_pct']} |")
    md.append(f"\n{'Written to ' + rel(Path(a.csv)) if a.csv else 'Not written to the ladder (run with --csv).'}\n")
    if a.csv and rows:
        append_ladder(rows, a.csv)

    notes = REPO / "results" / "rung4_setup_notes.md"     # trial-1 summary and phase 1-3 checks (by hand)
    if notes.exists():
        md.append("---\n\n# Appendix: setup and pre-launch checks\n")
        md.append(notes.read_text())
    Path(a.out).write_text("\n".join(md) + "\n")
    print(f"wrote {rel(Path(a.out))} and figures in {rel(figdir)}/")


if __name__ == "__main__":
    main()
