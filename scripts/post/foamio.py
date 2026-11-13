"""Shared helpers for scripts/post: read OpenFOAM ASCII fields and postProcessing .dat files, find case
parameters, and append rows to results/ladder.csv.

Not a script; imported by np_from_torque.py, energy_balance.py, flow_stats.py, slices.py.
"""
import csv
import datetime as dt
import math
import re
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
LADDER = REPO / "results" / "ladder.csv"

# Long format: one row per (case, quantity). `reference` is the value compared against (tip speed, a
# literature N_p, ...) and error_pct = (value - reference) / reference * 100 when a reference is given.
LADDER_COLUMNS = ["date", "rung", "case", "quantity", "value", "unit", "reference", "error_pct",
                  "mesh", "n_cells", "iterations", "avg_window", "rpm", "note"]


# case files

def time_dirs(case):
    """Numeric time directories of a case, sorted."""
    out = []
    for p in Path(case).iterdir():
        try:
            out.append((float(p.name), p))
        except ValueError:
            pass
    return [p for _, p in sorted(out)]


def latest_time(case):
    return time_dirs(case)[-1]


def read_internal(path):
    """internalField of an ASCII volScalarField -> float (uniform) or np.ndarray (nonuniform)."""
    txt = Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n?\s*(\d+)\s*\(", txt)
    if m is None:
        return float(re.search(r"internalField\s+uniform\s+([-\deE.+]+)", txt).group(1))
    n = int(m.group(1))
    start = m.end()
    return np.array(txt[start:start + txt[start:].index(")")].split(), float)[:n]


def read_dat(case, fo_name, fname):
    """Rows of postProcessing/<fo_name>/<t>/<fname> over ALL start-time folders, sorted by time; when a
    time appears twice (restart or -postProcess), the later folder wins. Vector '(x y z)' columns are
    flattened."""
    base = Path(case) / "postProcessing" / fo_name
    rows = {}
    for d in sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name)):
        f = d / fname
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            vals = line.replace("(", " ").replace(")", " ").split()
            rows[float(vals[0])] = [float(v) for v in vals]
    return np.array([rows[k] for k in sorted(rows)])


def mrf_rpm(case):
    """Rotation speed from the first `omega` in constant/MRFProperties (rad/s -> rpm)."""
    txt = (Path(case) / "constant" / "MRFProperties").read_text()
    omega = float(re.search(r"^\s*omega\s+([-\deE.+]+);", txt, re.M).group(1))
    return abs(omega) * 60 / (2 * math.pi)


def n_cells(case):
    log = Path(case) / "log.checkMesh"
    m = re.search(r"^\s*cells:\s+(\d+)", log.read_text(), re.M) if log.exists() else None
    return int(m.group(1)) if m else ""


def wall_time(case, log="log.simpleFoam"):
    """Last ClockTime in the solver log (s)."""
    p = Path(case) / log
    m = re.findall(r"ClockTime = ([\d.]+) s", p.read_text()) if p.exists() else []
    return float(m[-1]) if m else None


def rel(case):
    """Case path relative to the repo (for the ladder)."""
    try:
        return str(Path(case).resolve().relative_to(REPO))
    except ValueError:
        return str(case)


# lladder

def ladder_row(rung, case, quantity, value, unit="", reference=None, **kw):
    err = "" if reference in (None, "", 0) else f"{(value - reference) / reference * 100:.2f}"
    row = {"date": dt.date.today().isoformat(), "rung": rung, "case": rel(case), "quantity": quantity,
           "value": f"{value:.6g}", "unit": unit, "reference": "" if reference is None else f"{reference:.6g}",
           "error_pct": err}
    row.update({k: kw.get(k, "") for k in ("mesh", "n_cells", "iterations", "avg_window", "rpm", "note")})
    return row


def append_ladder(rows, path=LADDER):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists() or path.stat().st_size == 0
    if not new:
        with path.open() as f:
            header = next(csv.reader(f))
        if header != LADDER_COLUMNS:
            raise SystemExit(f"{path} has a different header; not appending.\n  found:    {header}\n"
                             f"  expected: {LADDER_COLUMNS}")
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LADDER_COLUMNS)
        if new:
            w.writeheader()
        w.writerows(rows)
    print(f"appended {len(rows)} rows to {rel(path)}")
