#!/usr/bin/env python3
"""lahey_check.py: gas-off check of LaheyKEpsilon (user 2026-12-03, plan item 5). Compares cases/rung4iL_gasOffLaheyKEpsilon
(test B with the water model LaheyKEpsilon, laminar air kept) with test B (cases/rung4iB_gasOffKEpsilon, kEpsilon) and rung 3t
staircase over 0-1.0 s, per 0.2 s bin: N_p per impeller and total, nu_t and k against the shared rung 3 L1 start, and the
stream-function M (results/figures/flowmon/<case>.csv, written by scripts/post/flowmon.py). Loading and binning are those of
scripts/post/twophase_isolation.py (imported, unchanged).
Rule set for this report: LaheyKEpsilon "behaves like test B" if in every bin total N_p, nu_t and k are within 1 % of test B
and M within 0.01 (without gas its bubble-induced source is exactly zero, so the two should agree to within the parallel
round-off); "nearly" if within 2 % / 0.02; otherwise "does not".
Writes results/twophase_lahey_check.md. Usage: python3 scripts/post/lahey_check.py
"""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twophase_isolation as T  # noqa: E402

T.RUNS["L"] = dict(case="rung4iL_gasOffLaheyKEpsilon", phase=2, label="LaheyKEpsilon gas-off check", end=1.0)
OUT = T.REPO / "results" / "twophase_lahey_check.md"
NB = 5                     # 0-1.0 s


def main():
    D = {k: T.load(k) for k in ("3t", "B", "L")}
    L_, B, S = D["L"], D["B"], D["3t"]
    L = ["# LaheyKEpsilon gas-off check (test case `cases/rung4iL_gasOffLaheyKEpsilon`, PROVISIONAL)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/post/lahey_check.py`. Model results only; nothing is compared "
         "with measured data.", "",
         "**Set-up.** Test B (`cases/rung4iB_gasOffKEpsilon`: reactingTwoPhaseEulerFoam, sparger closed, no gas, laminar Stokes air, "
         "water kEpsilon, rung 3 L1 start, staircase MRF zones, 300 rpm) with only the water model changed to LaheyKEpsilon (default "
         "coefficients), run 0–1.0 s. Floating-point trapping is off for this case: LaheyKEpsilon divides the gas phase's ε by its k "
         "(0/0 with laminar air) in a term that is multiplied by max(0.3 − α_water, 0) = 0 without gas (see the case README).", ""]
    if L_ is None:
        OUT.write_text("\n".join(L + ["**No results yet.**"]) + "\n")
        print(f"wrote {OUT} (no results)")
        return
    last = max(i for i in range(NB) if L_["np"]["Total"][i] is not None)
    L += [f"Simulated to t = {L_['tmax']:.3f} s (planned 1.0 s).", "",
          "| t (s) | N_p total: 3t | B | Lahey | Lahey/B − 1 | ν_t/start: 3t | B | Lahey | k/start: 3t | B | Lahey | M: 3t | B | Lahey |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    worst = dict(np=0.0, nut=0.0, k=0.0, M=0.0)
    for i in range(last + 1):
        a, b = T.BINS[i]
        g = lambda X, q, sc=1.0: (X[q][i] * sc) if X and X.get(q) and X[q][i] is not None else None   # noqa: E731
        npt = [X["np"]["Total"][i] if X else None for X in (S, B, L_)]
        nut = [g(X, "nut", 1 / T.NUT0) for X in (S, B, L_)]
        kk = [g(X, "k", 1 / T.K0) for X in (S, B, L_)]
        M = [g(X, "M") for X in (S, B, L_)]
        for key, v in (("np", npt), ("nut", nut), ("k", kk)):
            if v[1] and v[2]:
                worst[key] = max(worst[key], abs(v[2] / v[1] - 1) * 100)
        if M[1] is not None and M[2] is not None:
            worst["M"] = max(worst["M"], abs(M[2] - M[1]))
        f = lambda x, fm="{:.4f}": "–" if x is None else fm.format(x)   # noqa: E731
        L.append(f"| {a:.1f}-{b:.1f} | " + " | ".join(f(x) for x in npt) + f" | {T.rel(npt[2], npt[1]) if npt[1] and npt[2] else '–'} | "
                 + " | ".join(f(x, "{:.3f}") for x in nut) + " | " + " | ".join(f(x, "{:.3f}") for x in kk) + " | "
                 + " | ".join(f(x, "{:.3f}") for x in M) + " |")
    complete = L_["tmax"] >= 0.99
    if worst["np"] <= 1 and worst["nut"] <= 1 and worst["k"] <= 1 and worst["M"] <= 0.01:
        v = "**behaves like test B**"
    elif worst["np"] <= 2 and worst["nut"] <= 2 and worst["k"] <= 2 and worst["M"] <= 0.02:
        v = "**nearly behaves like test B** (within 2 % / 0.02, not within 1 % / 0.01)"
    else:
        v = "**does NOT behave like test B**"
    L += ["", f"Largest difference from test B over the bins: total N_p {worst['np']:.2f} %, ν_t {worst['nut']:.2f} %, "
          f"k {worst['k']:.2f} %, M {worst['M']:.3f}.", "",
          f"Verdict (rule: every bin within 1 % for N_p, ν_t, k and 0.01 for M): without gas, LaheyKEpsilon {v}"
          + ("" if complete else f" — **so far** (run reached {L_['tmax']:.2f} s of 1.0 s)") + ".", "",
          "Both runs sit below rung 3t in the same way if test B's offset (−7.7 % in the first revolution, "
          "`results/twophase_isolation.md`) carries over; the comparison that matters here is Lahey against B."]
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
