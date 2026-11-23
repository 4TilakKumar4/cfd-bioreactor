#!/usr/bin/env python3
"""twophase_isolation.py: the two isolation tests for the rung 4 torque / nu_t rise (user request 2026-11-22), each
against rung 3t staircase and the gas-off control, per revolution (0.2 s at 300 rpm):
  torque    total and per-impeller N_p (pressure + viscous), impeller*Forces moment.dat
            single phase (3t, A): stock forces, rhoInf 1000; two phase (control, B): rung4_torque_turb.moment_series, rho 1027.11
  nu_t, k   tankAverage volume means relative to the shared rung 3 L1 start (single phase: nut, k; two phase: nut.water, k.water)
  merging   stream-function M and disc index M_disc from scripts/post/flowmon.py on the 0.1 s saved fields
            (results/figures/flowmon/<case>.csv; run flowmon first)
Writes results/twophase_isolation.md. Cases that have not run yet are reported as pending.

Attribution: for each test X and quantity q (total N_p, nu_t / start, M), the share of the control's excess over rung 3t
that X reproduces at the same revolution, f = (q_X - q_3t) / (q_control - q_3t), at X's last revolution (A 2.6-2.8 s,
B 0.8-1.0 s). Reading (thresholds set for this report): f >= 0.75 reproduces, f <= 0.25 does not, in between partly.
"""
import csv
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rung4_torque_turb as r4  # noqa: E402
from foamio import column, read_dat_named  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
CASES = REPO / "cases"
FM = REPO / "results" / "figures" / "flowmon"
OUT = REPO / "results" / "twophase_isolation.md"
N, D = 5.0, 0.026
NUT0, K0 = 3.9103e-05, 2.9519e-03            # rung 3 L1 iteration 3000 volume means (rung3t_report.md)
W = 0.2
EDGES = np.round(np.arange(0, 2.8 + 1e-9, W), 6)
BINS = list(zip(EDGES[:-1], EDGES[1:]))

RUNS = {
    "3t": dict(case="rung3t_staircase", phase=1, label="rung 3t staircase"),
    "A": dict(case="rung4iA_singlePhaseGasOffNumerics", phase=1, label="test A", end=2.8),
    "B": dict(case="rung4iB_gasOffKEpsilon", phase=2, label="test B", end=2.8),   # 0-1.0 s, extended to 2.8 s (user 2026-11-22 evening)
    "GO": dict(case="rung4c_gasOff", phase=2, label="gas-off control"),
}


def binmean(t, y, a, b):
    s = (t >= a) & (t < b)
    return float(y[s].mean()) if s.sum() >= 3 and t[s].max() - t[s].min() > 0.5 * (b - a) else None



def tank_series_2p(case):
    """tankAverage for the two-phase cases. The header lists every requested field, but a field that does not
    exist (epsilonm under standard k-epsilon, test B) has no value in the rows; drop such header names so the
    columns line up again."""
    out = {}
    for d in sorted((Path(case) / "postProcessing" / "tankAverage").glob("*/volFieldValue*.dat"),
                    key=lambda q: float(q.parent.name)):
        hdr, rows = None, []
        for line in open(d):
            if line.startswith("# Time"):
                hdr = line[1:].split()
            elif not line.startswith("#") and line.strip():
                rows.append([float(x) for x in line.split()])
        if hdr is None or not rows:
            continue
        w = len(rows[0])
        if len(hdr) == w + 1 and "volAverage(epsilonm)" in hdr:
            hdr.remove("volAverage(epsilonm)")
        if len(hdr) != w:
            continue
        a = np.array([r for r in rows if len(r) == w])
        for f in ("nut.water", "k.water"):
            col = f"volAverage({f})"
            if col in hdr:
                t0, y0 = out.get(f, (np.empty(0), np.empty(0)))
                out[f] = (np.concatenate([t0, a[:, 0]]), np.concatenate([y0, a[:, hdr.index(col)]]))
    return out


def load(key):
    r = RUNS[key]
    c = CASES / r["case"]
    out = dict(np={}, nut=[None] * len(BINS), k=[None] * len(BINS), M=[None] * len(BINS), Md=[None] * len(BINS), tmax=0.0)
    if not (c / "postProcessing" / "impellerLowerForces").exists():
        return None
    for imp in r4.IMPS:
        if r["phase"] == 2:
            ms = r4.moment_series(c, imp)
            if ms is None:
                return None
            t, p, v, _ = ms
            y = r4.np_of(p + v, r4.RHO_W, N)
        else:
            nm, d = read_dat_named(c, f"impeller{imp}Forces", "moment.dat")
            t = d[:, 0]
            y = 2 * math.pi * N * np.abs(d[:, column(nm, "total_z")]) / (1000.0 * N**3 * D**5)
        out["np"][imp] = [binmean(t, y, a, b) for a, b in BINS]
        out["tmax"] = max(out["tmax"], float(t.max()))
    if r["phase"] == 2:
        ts = tank_series_2p(c)
        for f in ("nut", "k"):
            if f + ".water" in ts:
                out[f] = [binmean(*ts[f + ".water"], a, b) for a, b in BINS]
    else:
        nm, d = read_dat_named(c, "tankAverage", "volFieldValue.dat")
        for f in ("nut", "k"):
            col = f"volAverage({f})"
            if col in nm:
                out[f] = [binmean(d[:, 0], d[:, column(nm, col)], a, b) for a, b in BINS]
    fm = FM / f"{r['case']}.csv"
    if fm.exists():
        rows = [x for x in csv.DictReader(open(fm)) if x["src"] == "fields"]
        tt = np.array([float(x["t"]) for x in rows])
        for k, col in (("M", "M"), ("Md", "M_disc")):
            y = np.array([float(x[col]) for x in rows])
            out[k] = [float(y[(tt >= a - 1e-6) & (tt < b - 1e-6)].mean()) if ((tt >= a - 1e-6) & (tt < b - 1e-6)).any()
                      else None for a, b in BINS]
    tot = []
    for i in range(len(BINS)):
        lo, up = out["np"]["Lower"][i], out["np"]["Upper"][i]
        tot.append(lo + up if lo is not None and up is not None else None)
    out["np"]["Total"] = tot
    return out


def f4(x, fmt="{:.4f}"):
    return fmt.format(x) if x is not None else "–"


def rel(x, x0):
    return x / x0 if x is not None else None


def share(x, s, g):
    if None in (x, s, g) or abs(g - s) < 1e-12:
        return None
    return (x - s) / (g - s)


def reading(f):
    if f is None:
        return "n/a"
    return "reproduces" if f >= 0.75 else ("does not" if f <= 0.25 else "partly")


def section(key, data):
    S, X, G = data["3t"], data[key], data["GO"]
    r = RUNS[key]
    L = []
    if X is None:
        return [f"## {r['label']}: pending (not run yet)", ""], None
    last = max(i for i in range(len(BINS)) if X["np"]["Total"][i] is not None)
    rows = range(last + 1)
    L += [f"## {r['label']} (`cases/{r['case']}`), 0-{EDGES[last + 1]:.1f} s", "",
          f"Simulated to t = {X['tmax']:.3f} s (planned {r['end']} s).", "",
          "### Torque per impeller and total (N_p, pressure + viscous)", "",
          "| t (s) | lower: 3t | lower: " + key + " | lower: control | upper: 3t | upper: " + key + " | upper: control | "
          "total: 3t | total: " + key + " | total: control |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i in rows:
        a, b = BINS[i]
        L.append(f"| {a:.1f}-{b:.1f} | " + " | ".join(f4(D_["np"][imp][i]) for imp in ("Lower", "Upper", "Total")
                                                       for D_ in (S, X, G)) + " |")
    L += ["", "### Turbulence relative to the shared rung 3 L1 start (nu_t 3.9103e-05 m^2/s, k 2.9519e-03 m^2/s^2)", "",
          f"| t (s) | nu_t/start: 3t | nu_t/start: {key} | nu_t/start: control | k/start: 3t | k/start: {key} | k/start: control |",
          "|---|---|---|---|---|---|---|"]
    for i in rows:
        a, b = BINS[i]
        L.append(f"| {a:.1f}-{b:.1f} | " + " | ".join(f4(rel(D_["nut"][i], NUT0), "{:.3f}") for D_ in (S, X, G)) + " | "
                 + " | ".join(f4(rel(D_["k"][i], K0), "{:.3f}") for D_ in (S, X, G)) + " |")
    L += ["", "### Merging index (stream-function M: >= 0.8 merged, <= 0.3 separate; disc index M_disc reads 0.03-0.14 lower)", "",
          f"| t (s) | M: 3t | M: {key} | M: control | M_disc: 3t | M_disc: {key} | M_disc: control |", "|---|---|---|---|---|---|---|"]
    for i in rows:
        a, b = BINS[i]
        L.append(f"| {a:.1f}-{b:.1f} | " + " | ".join(f4(D_["M"][i], "{:.3f}") for D_ in (S, X, G)) + " | "
                 + " | ".join(f4(D_["Md"][i], "{:.3f}") for D_ in (S, X, G)) + " |")
    i = last
    q = {"total N_p": (X["np"]["Total"][i], S["np"]["Total"][i], G["np"]["Total"][i]),
         "nu_t / start": (rel(X["nut"][i], NUT0), rel(S["nut"][i], NUT0), rel(G["nut"][i], NUT0)),
         "stream-function M": (X["M"][i], S["M"][i], G["M"][i])}
    fs = {k: share(*v) for k, v in q.items()}
    L += ["", f"### Share of the control's excess over rung 3t reproduced by {key}, at {BINS[i][0]:.1f}-{BINS[i][1]:.1f} s", "",
          f"| quantity | 3t | {key} | control | share f | reading |", "|---|---|---|---|---|---|"]
    for k, (x, s, g) in q.items():
        L.append(f"| {k} | {f4(s)} | {f4(x)} | {f4(g)} | {f4(fs[k], '{:.2f}')} | {reading(fs[k])} |")
    L.append("")
    return L, fs


def verdict(fa, fb):
    def cls(fs):
        if fs is None:
            return None
        v = [x for k, x in fs.items() if k != "stream-function M" and x is not None]
        if not v:
            return None
        return "yes" if min(v) >= 0.75 else ("no" if max(v) <= 0.25 else "partly")
    a, b = cls(fa), cls(fb)
    head = (f"Test A (single phase with the control's velocity scheme, top BC and maxCo) reproduces the rise: **{a or 'pending'}**. "
            f"Test B (the control with standard k-epsilon for water) reproduces the rise: **{b or 'pending'}** "
            "(judged on total N_p and nu_t; M is reported alongside).")
    if a is None or b is None:
        return head + " The attribution waits for both tests."
    if a == "no" and b == "no":
        return head + (" **Evidence points to mixtureKEpsilon** (difference 4): the three numerical settings do not produce "
                       "the rise in the single-phase solver, and replacing mixtureKEpsilon by standard k-epsilon removes it from "
                       "the two-phase solver.")
    if a == "no" and b == "yes":
        return head + (" **Evidence points to none of the four differences:** neither the three numerical settings nor "
                       "mixtureKEpsilon cause it, so it lies in the two-phase solver's treatment of the liquid or in a setting "
                       "the control shares with test B and not with rung 3t (e.g. gravity / p_rgh formulation, the "
                       "phase-compressible equations, PIMPLE settings, k/epsilon schemes).")
    if a == "yes" and b == "yes":
        return head + (" **Evidence points to the numerical settings** (velocity scheme, top BC, maxCo: differences 1-3), not "
                       "mixtureKEpsilon; test A does not separate the three from each other.")
    if a == "yes" and b == "no":
        return head + (" **Mixed:** the three settings reproduce it in the single-phase solver, but removing mixtureKEpsilon "
                       "also removes it in the two-phase solver; the two act together. Not attributable to one difference.")
    return head + " **Partial result on at least one test:** more than one difference contributes; see the share tables."



STAB_PCT = 2.0      # stable: total N_p, nu_t and k each change < 2 % between 1.8-2.0 s and 2.6-2.8 s (set for this report)
OFF_KEEP, OFF_GONE = -5.0, 2.0   # offset persists if still <= -5 % at 2.6-2.8 s; gone if within +-2 % (set for this report)


def b_extension(data):
    B, S = data["B"], data["3t"]
    L = ["## Test B continued to 2.8 s: is standard k-epsilon stable, and does the offset persist?", ""]
    if B is None or B["tmax"] < 2.79:
        t = B["tmax"] if B else 0.0
        return L + [f"Pending: B is being continued from 1.0 s to 2.8 s (overnight 2026-11-22/23; at t = {t:.2f} s when this "
                    "file was generated). This section is filled in when it finishes.", ""]
    i1, i2 = BINS.index((1.8, 2.0)), len(BINS) - 1
    ch = lambda q: (q[i2] / q[i1] - 1) * 100 if q[i1] and q[i2] else None
    cN, cV, cK = ch(B["np"]["Total"]), ch(B["nut"]), ch(B["k"])
    Ms = [m for m in B["M"][BINS.index((1.0, 1.2)):] if m is not None]
    stable = all(c is not None and abs(c) < STAB_PCT for c in (cN, cV, cK)) and Ms and min(Ms) >= 0.8
    L += [f"**Stability** (rule set for this report: total N_p, nu_t and k each change by less than {STAB_PCT:.0f} % between "
          "1.8-2.0 s and 2.6-2.8 s, and the stream-function M stays merged, >= 0.8, after 1.0 s):", "",
          "| quantity | 0.8-1.0 s | 1.8-2.0 s | 2.6-2.8 s | change 1.8-2.0 -> 2.6-2.8 s |", "|---|---|---|---|---|"]
    j0 = BINS.index((0.8, 1.0))
    for lab, q, sc in (("total N_p", B["np"]["Total"], 1), ("nu_t / start", B["nut"], 1 / NUT0), ("k / start", B["k"], 1 / K0)):
        L.append(f"| {lab} | {f4(q[j0] * sc if q[j0] else None, '{:.3f}')} | {f4(q[i1] * sc if q[i1] else None, '{:.3f}')} | "
                 f"{f4(q[i2] * sc if q[i2] else None, '{:.3f}')} | {f4(ch(q), '{:+.1f} %')} |")
    L.append(f"| stream-function M | {f4(B['M'][j0], '{:.3f}')} | {f4(B['M'][i1], '{:.3f}')} | {f4(B['M'][i2], '{:.3f}')} | "
             f"range after 1.0 s {min(Ms):.3f}-{max(Ms):.3f} |" if Ms else "| stream-function M | – | – | – | – |")
    L += ["", f"Standard k-epsilon in the two-phase solver **{'stays stable' if stable else 'does NOT meet the stability rule'}** to 2.8 s.", ""]
    L += ["**Offset against rung 3t** (B / 3t − 1, per revolution):", "",
          "| t (s) | lower | upper | total |", "|---|---|---|---|"]
    offs = {}
    for i in (0, j0, i1, i2):
        o = [((B["np"][m][i] / S["np"][m][i] - 1) * 100) if B["np"][m][i] and S["np"][m][i] else None for m in ("Lower", "Upper", "Total")]
        offs[i] = o
        L.append(f"| {BINS[i][0]:.1f}-{BINS[i][1]:.1f} | " + " | ".join(f4(x, "{:+.1f} %") for x in o) + " |")
    oe = offs[i2][2]
    word = ("persists" if oe <= OFF_KEEP else "is gone" if abs(oe) <= OFF_GONE else "partly persists" if oe < 0
            else "has reversed (B now above 3t)") if oe is not None else "n/a"
    L += ["", f"The offset **{word}**: {offs[0][2]:+.1f} % in the first revolution, {oe:+.1f} % at 2.6-2.8 s (rule set for this "
          f"report: persists if still <= {OFF_KEEP:.0f} %, gone if within ±{OFF_GONE:.0f} %). nu_t / start at 2.6-2.8 s: B "
          f"{f4(B['nut'][i2] / NUT0 if B['nut'][i2] else None, '{:.3f}')}, 3t {f4(S['nut'][i2] / NUT0 if S['nut'][i2] else None, '{:.3f}')}; "
          f"k / start: B {f4(B['k'][i2] / K0 if B['k'][i2] else None, '{:.3f}')}, 3t {f4(S['k'][i2] / K0 if S['k'][i2] else None, '{:.3f}')}.", ""]
    return L


def recommendation(data):
    B = data["B"]
    done = B is not None and B["tmax"] >= 2.79
    return ["## Recommendation", "",
            "**Proposed default for future two-phase runs: standard `kEpsilon` for the water phase with laminar air "
            "(`simulationType laminar; laminar { model Stokes; }`), instead of `mixtureKEpsilon`** — "
            + ("conditional on the 2.8 s result above." if done else "**pending the 2.8 s result of test B** (running overnight)."),
            "",
            "- Why: with mixtureKEpsilon the gas-off control's torque rises +28.5 % and nu_t grows 3.3× over 2.8 s with no gas "
            "at all; the single-phase solver with the same numerics (test A) and the two-phase solver with standard k-epsilon "
            "(test B) do not. A turbulence model that drifts this way without gas cannot be trusted to give the gas's effect.",
            "- Open point: B sits about 8 % below rung 3t in torque from the first revolution. Until that offset is explained, "
            "absolute N_p from the two-phase solver should be quoted against its own gas-off run (same solver, same model), "
            "not against the single-phase rungs.",
            "- With gas, standard k-epsilon for water has no bubble-induced turbulence. v2606 offers `LaheyKEpsilon` "
            "(standard k-epsilon for the liquid plus a bubble-induced source) for that; it reduces to standard k-epsilon "
            "when there is no gas, so it fits the same gas-off check. Choosing between the two is a model decision for you.",
            "- **The professor's reference case (`cases/reference/stirredTank_aeration_Ambr250_target`) uses "
            "`mixtureKEpsilon` for both phases** (constant/turbulenceProperties.water and .air), with `LaheyKEpsilon` (water) "
            "and `continuousGasKEpsilon` (air) left commented out as alternatives. Changing the model departs from the "
            "reference set-up, so it should be agreed with the professor; this is not changed in any case without your word.",
            ""]


def main():
    data = {k: load(k) for k in RUNS}
    if data["3t"] is None or data["GO"] is None:
        raise SystemExit("reference runs missing")
    L = ["# Two-phase isolation tests for the rung 4 torque / nu_t rise (PROVISIONAL)", "",
         f"Generated {time.strftime('%Y-%m-%d %H:%M')} by `scripts/post/twophase_isolation.py` (user request 2026-11-22). "
         "No measured data involved.", "",
         "**Question.** The gas-off control (reactingTwoPhaseEulerFoam, no gas) shows the rung 4 torque rise and nu_t growth; "
         "rung 3t staircase (pimpleFoam, single phase) does not (`results/rung4c_control.md`). Both use the same staircase "
         "MRF zones, rung 3 L1 cells, 300 rpm and rung 3 L1 start. Four set-up differences are tested:", "",
         "| # | difference | rung 3t staircase | test A | test B | gas-off control |", "|---|---|---|---|---|---|",
         "| 1 | velocity scheme | linearUpwind grad(U) | limitedLinearV 1 | limitedLinearV 1 | limitedLinearV 1 |",
         "| 2 | top boundary | symmetryPlane | slip, p fixed | slip, p_rgh prghPressure | slip, p_rgh prghPressure |",
         "| 3 | maxCo | 1 | 0.5 | 0.5 | 0.5 |",
         "| 4 | turbulence model | standard k-epsilon | standard k-epsilon | standard k-epsilon (water), laminar air | mixtureKEpsilon |",
         "| – | solver | pimpleFoam | pimpleFoam | reactingTwoPhaseEulerFoam | reactingTwoPhaseEulerFoam |", "",
         "Test A also uses the control's mesh file (rung 3t's cells with the closed 16-face sparger patch). Sources: each case's "
         "`postProcessing/` (impeller*Forces, tankAverage) and `results/figures/flowmon/<case>.csv` (flowmon.py on the 0.1 s "
         "saved fields). Bins: one revolution (0.2 s).", ""]
    sa, fa = section("A", data)
    sb, fb = section("B", data)
    L += ["## Which difference the evidence points to", "", verdict(fa, fb), "",
          "Share f = (test - 3t) / (control - 3t) at the test's last revolution; f >= 0.75 reproduces, <= 0.25 does not "
          "(thresholds set for this report).", ""]
    B, S = data.get("B"), data.get("3t")
    if B and S and B["np"].get("Total") and S["np"].get("Total"):
        tb = lambda D_, i: D_["np"]["Total"][i]
        b0, s0 = tb(B, 0), tb(S, 0)
        b1, b4 = tb(B, 1), tb(B, 4)
        if None not in (b0, s0, b1, b4):
            L += [f"**Caveat on test B.** B does not just lack the rise: its total N_p is already {100 * (b0 / s0 - 1):+.1f} % "
                  f"against rung 3t in the first revolution ({b0:.4f} vs {s0:.4f}), and k drops below its start value, while "
                  f"its change from 0.2-0.4 s to 0.8-1.0 s is {100 * (b4 / b1 - 1):+.1f} % (control +9.8 %, 3t +0.1 %). So "
                  "standard k-epsilon in the two-phase solver removes the growth but does not reproduce the single-phase "
                  "level; the offset is not explained by these tests (candidates: wall-function / near-wall treatment of "
                  "the phase k-epsilon, or how the two-phase solver initialises k and epsilon from the mapped start). "
                  "B ran to 1.0 s only; the control's rise is clear by then (+9.8 %).", ""]
    L += sa + sb
    L += b_extension(data)
    L += recommendation(data)
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
