#!/usr/bin/env python3
"""Plot OpenFOAM convergence: residuals from a solver log, plus any monitored
outputs found under postProcessing/ (forces, volFieldValue, surfaceFieldValue...).

Prints a convergence summary: % change of each monitored quantity over the last
fraction of iterations (default 20 %), which is the plan's iterative-convergence
criterion (< 0.5 %).

Usage (from a case folder):
    python3 scripts/post/plot_convergence.py                 # uses log.simpleFoam
    python3 scripts/post/plot_convergence.py log.simpleFoam --last 0.2 --out figures
"""
import argparse
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def parse_log(path):
    """Return iterations and a dict field -> first initial residual per iteration,
    plus the continuity error ('sum local')."""
    its, data, cur, it = [], {}, None, None
    time_re = re.compile(r"^Time = ([\deE.+-]+)")
    res_re = re.compile(r"Solving for (\S+), Initial residual = ([\deE.+-]+)")
    cont_re = re.compile(r"sum local = ([\deE.+-]+)")

    def flush():
        if it is None:
            return
        its.append(it)
        for k in set(data) | set(cur):
            data.setdefault(k, [np.nan] * (len(its) - 1)).append(cur.get(k, np.nan))

    for line in open(path, errors="replace"):
        m = time_re.match(line)
        if m:
            flush()
            it, cur = float(m.group(1)), {}
            continue
        if it is None:
            continue
        m = res_re.search(line)
        if m:
            cur.setdefault(m.group(1).rstrip(","), float(m.group(2)))  # first solve per iteration
            continue
        m = cont_re.search(line)
        if m:
            cur.setdefault("continuity", float(m.group(1)))
    flush()
    return np.array(its), {k: np.array(v) for k, v in data.items()}


def read_dat(path):
    """Read an OpenFOAM postProcessing .dat file -> (names, array). Handles
    vector columns written as '(x y z)'."""
    names, rows = None, []
    for line in open(path, errors="replace"):
        if line.startswith("#"):
            hdr = line.lstrip("#").split()
            if hdr and hdr[0].lower() == "time":
                names = hdr
            continue
        vals = line.replace("(", " ").replace(")", " ").split()
        if vals:
            try:
                rows.append([float(v) for v in vals])
            except ValueError:
                pass
    if not rows:
        return None, None
    width = min(len(r) for r in rows)
    arr = np.array([r[:width] for r in rows])
    if names is None or len(names) != width:
        names = ["Time"] + [f"col{i}" for i in range(1, width)]
    return names, arr


def pct_change_last(x, y, frac):
    """% change of y between the start and end of the last `frac` of the record."""
    n = len(y)
    if n < 10:
        return np.nan
    i0 = int(n * (1 - frac))
    a, b = y[i0], y[-1]
    return np.nan if a == 0 else 100 * (b - a) / abs(a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log", nargs="?", default="log.simpleFoam")
    ap.add_argument("--last", type=float, default=0.2, help="fraction of record for the convergence check")
    ap.add_argument("--out", default="figures")
    ap.add_argument("--tol", type=float, default=None, help="draw a residualControl line, e.g. 1e-5")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    case = Path.cwd().name

    # ---- residuals ----
    its, res = parse_log(args.log)
    fig, ax = plt.subplots(figsize=(9, 5))
    for k, v in sorted(res.items()):
        if k == "continuity":
            ax.semilogy(its, v, "k--", lw=0.8, label="continuity (sum local)")
        else:
            ax.semilogy(its, np.clip(v, 1e-12, None), lw=1, label=k)
    if args.tol:
        ax.axhline(args.tol, color="gray", ls=":", lw=1)
    ax.set_xlabel("iteration / time")
    ax.set_ylabel("initial residual")
    ax.set_title(f"{case}: residuals ({Path(args.log).name})")
    ax.grid(alpha=0.3, which="both")
    ax.legend(ncol=2, fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "residuals.png", dpi=130)
    plt.close(fig)

    print(f"{case}: {len(its)} iterations parsed from {args.log}")
    print("final residuals: " + ", ".join(f"{k}={v[-1]:.2e}" for k, v in sorted(res.items())))
    m = re.findall(r"ExecutionTime = ([\d.]+) s", open(args.log, errors="replace").read())
    if m and len(its):
        print(f"wall time {float(m[-1]):.0f} s  ({float(m[-1]) / len(its):.3f} s per iteration)")

    # ---- monitored outputs from postProcessing ----
    pp = Path("postProcessing")
    dats = sorted(pp.rglob("*.dat")) if pp.exists() else []
    if not dats:
        print("no postProcessing/*.dat found: add forces / volFieldValue function objects to monitor outputs")
        return

    print(f"\nmonitored outputs: % change over the last {args.last:.0%} (target |change| < 0.5 %)")
    for dat in dats:
        names, arr = read_dat(dat)
        if arr is None or arr.shape[1] < 2:
            continue
        t = arr[:, 0]
        cols = range(1, min(arr.shape[1], 7))  # keep plots readable
        fig, axes = plt.subplots(len(cols), 1, figsize=(9, 2.2 * len(cols)), sharex=True, squeeze=False)
        for ax, j in zip(axes[:, 0], cols):
            y = arr[:, j]
            ax.plot(t, y, lw=1)
            ax.set_ylabel(names[j] if j < len(names) else f"col{j}", fontsize=8)
            ax.grid(alpha=0.3)
            ax.axvspan(t[int(len(t) * (1 - args.last))], t[-1], color="C1", alpha=0.08)
            chg = pct_change_last(t, y, args.last)
            flag = "OK" if abs(chg) < 0.5 else "NOT converged"
            print(f"  {dat.relative_to(pp)} :: {names[j] if j < len(names) else j}: "
                  f"final {y[-1]:.4e}, change {chg:+.2f} %  [{flag}]")
        axes[-1, 0].set_xlabel("iteration / time")
        fig.suptitle(f"{case}: {dat.relative_to(pp)}", fontsize=10)
        fig.tight_layout()
        tag = "_".join(dat.relative_to(pp).with_suffix("").parts)
        fig.savefig(out / f"monitor_{tag}.png", dpi=120)
        plt.close(fig)
    print(f"\nfigures written to {out}/")


if __name__ == "__main__":
    main()
