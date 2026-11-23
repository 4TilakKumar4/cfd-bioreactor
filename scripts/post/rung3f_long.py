#!/usr/bin/env python3
"""Rung 3f (AMI) long record: torque per revolution over the whole record, and whether it settles, oscillates or
keeps rising; if it oscillates, the period and N_p averaged over whole oscillation periods.

Source:  cases/rung3f_ambrBladesAMI/postProcessing/impeller{Lower,Upper}Forces/*/moment.dat (M_z = total_z, blades
         + hub, rhoInf 1000; every time step; restarts are joined by time) and tankAverage volAverage(epsilon).
Per revolution (T = 60/rpm): mean M_z of each impeller and of the sum, N_p, and mean epsilon.

Classification over the assessment window = the last --assess s (default 8 s = 40 revolutions) of the per-revolution
TOTAL torque S_k:
  trend     least-squares line through S_k; its change across the window, in % of the window mean;
  residual  S_k minus the line; its standard deviation (% of mean) and the dominant period from the autocorrelation
            (first maximum after the first zero crossing, parabolic refinement; needs >= 2 periods in the window),
            cross-checked by the mean spacing of mean crossings;
  SETTLES     if |trend| <= 1 % and residual std <= 0.5 % and the two halves of the last 2 s differ by <= 0.5 %;
  OSCILLATES  if a period is found, residual peak-to-peak > 2 %, and |trend| <= half the peak-to-peak;
  KEEPS RISING (or FALLING) if the trend exceeds both 1 % and half the residual peak-to-peak;
  otherwise   UNCLEAR (irregular), reported with the numbers.
N_p: settled -> mean of the last 2 s; oscillating -> raw M_z averaged over the largest whole number of periods that
     ends at the end of the record and lies in the assessment window (sensitivity: one period fewer, and the window
     shifted back by half a period); otherwise the last-8 s mean, flagged as not converged.

Usage:   python3 scripts/post/rung3f_long.py [--case ...] [--md results/rung3f_long_report.md] [--assess 8] [--csv]
"""
import argparse
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from energy_split import RHO, rpm  # noqa: E402
from foamio import REPO, append_ladder, column, ladder_row, read_dat_named, read_internal  # noqa: E402

D, NP_REF = 0.026, 1.34
IMPS = ("impellerLowerForces", "impellerUpperForces")
NP_3E = 1.5609   # rung 3e steady (conforming MRF), the 3f start: results/rung3e_report.md


def np_of(mz, N):
    return 2 * math.pi * N * abs(mz) / (RHO * N**3 * D**5)


def period_acf(y, dt):
    """Dominant period of a detrended series from its autocorrelation; None if < 2 periods fit."""
    y = np.asarray(y) - np.mean(y)
    n = len(y)
    if n < 8 or np.allclose(y, 0):
        return None
    ac = np.correlate(y, y, "full")[n - 1:] / (np.arange(n, 0, -1))
    ac /= ac[0]
    neg = np.where(ac < 0)[0]
    if not len(neg):
        return None
    i0 = neg[0]
    lim = n // 2                               # >= 2 periods in the window
    if i0 + 2 >= lim:
        return None
    j = i0 + int(np.argmax(ac[i0:lim]))
    if ac[j] < 0.2 or j in (i0, lim - 1):
        return None
    if 0 < j < n - 1:
        a, b, c = ac[j - 1], ac[j], ac[j + 1]
        den = a - 2 * b + c
        j = j + (0.5 * (a - c) / den if den else 0.0)
    return j * dt


def crossing_period(y, dt):
    y = np.asarray(y) - np.mean(y)
    s = np.where(np.diff(np.sign(y)) != 0)[0]
    return 2 * np.mean(np.diff(s)) * dt if len(s) >= 3 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--case", default=str(REPO / "cases" / "rung3f_ambrBladesAMI"))
    ap.add_argument("--md", default=str(REPO / "results" / "rung3f_long_report.md"))
    ap.add_argument("--assess", type=float, default=8.0)
    ap.add_argument("--figdir", default=str(REPO / "results" / "figures" / "rung3f_ambrBladesAMI"))
    ap.add_argument("--csv", nargs="?", const=str(REPO / "results" / "ladder.csv"))
    a = ap.parse_args()
    case = Path(a.case)
    n_rpm = rpm(case)
    N, T = n_rpm / 60, 60 / n_rpm

    raw = {}
    for fo in IMPS:
        nm, d = read_dat_named(case, fo, "moment.dat")
        raw[fo] = (d[:, 0], d[:, column(nm, "total_z")])
    t = raw[IMPS[0]][0]
    if not np.array_equal(t, raw[IMPS[1]][0]):
        raise SystemExit("lower and upper moment.dat have different time stamps")
    mz_sum = raw[IMPS[0]][1] + raw[IMPS[1]][1]
    t_end = t.max()
    n_rev = int(np.floor(t_end / T + 1e-6))
    nt, dtank = read_dat_named(case, "tankAverage", "volFieldValue.dat")
    tt, eps = dtank[:, 0], dtank[:, column(nt, "volAverage(epsilon)")]

    rev = []
    for k in range(n_rev):
        s = (t > k * T) & (t <= (k + 1) * T)
        se = (tt > k * T) & (tt <= (k + 1) * T)
        rev.append(dict(k=k + 1, lo=raw[IMPS[0]][1][s].mean(), up=raw[IMPS[1]][1][s].mean(), tot=mz_sum[s].mean(),
                        eps=eps[se].mean() if se.any() else float("nan")))
    S = np.array([r["tot"] for r in rev])
    tc = (np.arange(n_rev) + 0.5) * T

    # ---- classification ----
    na = min(n_rev, int(round(a.assess / T)))
    Sa, ta = np.abs(S[-na:]), tc[-na:]
    mean_a = Sa.mean()
    p = np.polyfit(ta, Sa, 1)
    trend = p[0] * (ta[-1] - ta[0]) / mean_a * 100
    res = Sa - np.polyval(p, ta)
    res_std, res_pp = res.std() / mean_a * 100, (res.max() - res.min()) / mean_a * 100
    P_acf, P_cross = period_acf(res, T), crossing_period(res, T)
    n2 = int(round(2.0 / T))
    last2 = np.abs(S[-n2:])
    halves2 = (last2[n2 // 2:].mean() / last2[:n2 // 2].mean() - 1) * 100
    if abs(trend) <= 1 and res_std <= 0.5 and abs(halves2) <= 0.5:
        verdict = "SETTLES"
    elif P_acf and res_pp > 2 and abs(trend) <= res_pp / 2:
        verdict = "OSCILLATES"
    elif abs(trend) > 1 and abs(trend) > res_pp / 2:
        verdict = "KEEPS RISING" if trend > 0 else "KEEPS FALLING"
    else:
        verdict = "UNCLEAR (irregular)"

    def np_window(t0, t1):
        s = (t > t0) & (t <= t1)
        return {fo: np_of(raw[fo][1][s].mean(), N) for fo in IMPS}

    sens = []
    if verdict == "SETTLES":
        win = (t_end - 2.0, t_end)
        npw = np_window(*win)
        how = "mean of the last 2 s"
    elif verdict == "OSCILLATES":
        P = P_acf
        K = int(np.floor(a.assess / P))
        win = (t_end - K * P, t_end)
        npw = np_window(*win)
        how = f"raw M_z over {K} whole periods of {P:.2f} s"
        for lab, w in ((f"{K - 1} periods", (t_end - (K - 1) * P, t_end)),
                       (f"{K - 1} periods, shifted back by P/2", (t_end - (K - 0.5) * P, t_end - P / 2))):
            if K - 1 >= 1:
                v = np_window(*w)
                sens.append((lab, w, sum(v.values())))
    else:
        win = (t_end - a.assess, t_end)
        npw = np_window(*win)
        how = f"mean of the last {a.assess:g} s, NOT converged ({verdict.lower()})"
    np_tot = sum(npw.values())

    # ---- report ----
    o = ["# Rung 3f (AMI) long record, PROVISIONAL\n",
         f"Generated by `scripts/post/rung3f_long.py` from `{case.relative_to(REPO)}/postProcessing/impeller*Forces/*/"
         f"moment.dat` (M_z every step) and `tankAverage`. {n_rpm:.0f} rpm, one revolution T = {T:.3f} s. Record: "
         f"0-{t_end:.4f} s, {n_rev} whole revolutions{f' (0-6 s: first run; 6-{t_end:.1f} s: restart with the same settings)' if t_end > 6.1 else ''}. "
         "Nothing here is validated; 1.34 is a reference value, not measured data for this set-up.\n",
         f"## Verdict: **{verdict}**\n",
         f"Assessment window: last {na} revolutions ({ta[0] - T / 2:.1f}-{ta[-1] + T / 2:.1f} s), per-revolution total "
         "torque S_k (criteria in the script docstring).\n",
         f"- linear trend across the window: **{trend:+.2f} %** of the mean",
         f"- residual about the trend: std {res_std:.2f} %, peak-to-peak {res_pp:.2f} %",
         f"- period: autocorrelation {f'{P_acf:.2f} s ({P_acf / T:.1f} revolutions)' if P_acf else 'none found (< 2 periods or no clear peak)'}; "
         f"mean-crossing spacing {f'{P_cross:.2f} s' if P_cross else 'n/a'}",
         f"- last 2 s, second half vs first half: {halves2:+.2f} %\n",
         f"**N_p ({how}; t = {win[0]:.3f}-{win[1]:.3f} s):** lower {npw[IMPS[0]]:.4f}, upper {npw[IMPS[1]]:.4f}, "
         f"**total {np_tot:.4f}** ({(np_tot / NP_REF - 1) * 100:+.1f} % vs 1.34; {(np_tot / NP_3E - 1) * 100:+.1f} % vs "
         f"rung 3e steady {NP_3E}).\n"]
    if sens:
        o.append("Sensitivity of the period average: " + "; ".join(
            f"{lab} (t = {w[0]:.2f}-{w[1]:.2f} s): total {v:.4f}" for lab, w, v in sens) + ".\n")
    o.append("## Torque per revolution, whole record\n")
    o.append("| rev | t (s) | lower M_z (1e-5 N m) | upper M_z (1e-5 N m) | N_p total | / rung 3e | mean epsilon (m^2/s^3) |")
    o.append("|---|---|---|---|---|---|---|")
    for r in rev:
        nt_ = np_of(r["tot"], N)
        o.append(f"| {r['k']} | {(r['k'] - 1) * T:.1f}-{r['k'] * T:.1f} | {abs(r['lo']) * 1e5:.3f} | {abs(r['up']) * 1e5:.3f} | "
                 f"{nt_:.4f} | {nt_ / NP_3E:.3f} | {r['eps']:.3e} |")
    fig = Path(a.figdir)
    fig.mkdir(parents=True, exist_ok=True)
    f1, ax = plt.subplots(figsize=(9, 4))
    ax.plot(t, np_of(np.convolve(mz_sum, np.ones(41) / 41, mode="same"), N),
            color="0.8", lw=0.6, label="total N_p, 41-step running mean")
    ax.step(np.arange(n_rev + 1) * T, [np_of(S[0], N)] + [np_of(x, N) for x in S], where="pre", color="C0",
            label="total N_p, per revolution")
    ax.axhline(NP_3E, color="k", ls="--", lw=0.8, label="rung 3e steady (start)")
    ax.axhline(NP_REF, color="C3", ls=":", lw=0.8, label="reference 1.34")
    ax.axvspan(*win, color="C2", alpha=0.12, label="N_p averaging window")
    ax.set(xlabel="t (s)", ylabel="N_p (both impellers)", title=f"rung 3f AMI: {verdict.lower()}")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    f1.tight_layout()
    f1.savefig(fig / "torque_long.png", dpi=130)
    o.append("\n![torque](figures/rung3f_ambrBladesAMI/torque_long.png)\n")
    s = "\n".join(o) + "\n"
    print(s)
    Path(a.md).write_text(s)
    if a.csv:
        note = f"AMI, record 0-{t_end:.2f} s; {verdict}; N_p from {how}, t {win[0]:.2f}-{win[1]:.2f} s"
        lad = [ladder_row("rung3f_ambrBladesAMI", case, f"Np_{fo[:13]}_long", npw[fo], "-", note=note, rpm=n_rpm) for fo in IMPS]
        lad.append(ladder_row("rung3f_ambrBladesAMI", case, "Np_total_long", np_tot, "-", reference=NP_REF, note=note, rpm=n_rpm))
        append_ladder(lad, a.csv)


if __name__ == "__main__":
    main()
