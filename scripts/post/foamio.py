"""Shared helpers for scripts/post: read OpenFOAM ASCII fields and postProcessing .dat files, find case
parameters, and append rows to results/ladder.csv.

Not a script; imported by np_from_torque.py, energy_balance.py, flow_stats.py, slices.py.
"""
import csv
import datetime as dt
import gzip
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


def field_path(path):
    """The file that holds field PATH: PATH itself if it exists, else PATH.gz if that exists (gzip-compressed fields,
    as OpenFOAM reads them), else PATH (so a caller's 'missing file' error still names the plain path)."""
    p = Path(path)
    if p.exists():
        return p
    gz = p.with_name(p.name + ".gz")
    return gz if gz.exists() else p


def field_exists(path):
    """True if field PATH exists as plain text or as PATH.gz."""
    return field_path(path).exists()


def read_field_text(path, errors="strict"):
    """Text of field PATH, read from PATH.gz when only the compressed file exists, else from the plain file."""
    p = field_path(path)
    if p.suffix == ".gz" and not Path(path).exists():
        with gzip.open(p, "rt", errors=errors) as f:
            return f.read()
    return p.read_text(errors=errors)


def read_internal(path):
    """internalField of an ASCII volScalarField -> float (uniform) or np.ndarray (nonuniform). Reads PATH.gz if only
    the compressed file exists."""
    txt = read_field_text(path)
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
    return read_dat_named(case, fo_name, fname)[1]


def read_dat_named(case, fo_name, fname):
    """(column names, rows) for a postProcessing .dat file. Names come from the last '# Time ...' header
    line (e.g. forces: Time total_x total_y total_z pressure_x ... viscous_z) so callers can look columns
    up by name instead of hard-coded positions. Raises if folders disagree on the header."""
    base = Path(case) / "postProcessing" / fo_name
    rows, names = {}, None
    for d in sorted((p for p in base.iterdir() if p.is_dir()), key=lambda p: float(p.name)):
        f = d / fname
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            if line.startswith("#"):
                h = line[1:].split()
                if h and h[0] == "Time":
                    if names is not None and h != names:
                        raise ValueError(f"{f}: header {h} differs from earlier folders {names}")
                    names = h
                continue
            if not line.strip():
                continue
            vals = line.replace("(", " ").replace(")", " ").split()
            rows[float(vals[0])] = [float(v) for v in vals]
    arr = np.array([rows[k] for k in sorted(rows)])
    if names is None or len(names) != arr.shape[1]:
        raise ValueError(f"{base}/*/{fname}: header {names} does not match {arr.shape[1]} data columns")
    return names, arr


def column(names, name):
    """Index of a named .dat column, with a clear error if the function object wrote something else."""
    try:
        return names.index(name)
    except ValueError:
        raise SystemExit(f"column '{name}' not in .dat header {names}") from None


def mrf_rpm(case):
    """Rotation speed from the first `omega` in constant/MRFProperties (rad/s -> rpm)."""
    txt = (Path(case) / "constant" / "MRFProperties").read_text()
    omega = float(re.search(r"^\s*omega\s+([-\deE.+]+);", txt, re.M).group(1))
    return abs(omega) * 60 / (2 * math.pi)


def n_cells(case):
    log = Path(case) / "log.checkMesh"
    m = re.search(r"^\s*cells:\s+(\d+)", log.read_text(), re.M) if log.exists() else None
    return int(m.group(1)) if m else ""


def _num(txt, key):
    m = re.search(rf"^\s*{key}\s+([-\deE.+]+)\s*;", txt, re.M)
    return float(m.group(1)) if m else None


def wall_time_info(case, log="log.simpleFoam"):
    """Total solver wall time summed over all run segments, with a completeness check.

    ClockTime restarts at 0 in every run, so the last ClockTime of the log is only the LAST segment's time
    after a restart. Segments are (a) each 'Exec :' header block inside the log (runs appended with >>) and
    (b) numbered sibling logs <log>.1, <log>_2, <log>-3 ... (other suffixes, e.g. .timingTest, are not
    counted). The sum is reported as complete only if the segments cover the run from controlDict startTime
    to the latest time directory without gaps (one time step tolerance).

    Returns dict(seconds=float or None, total=float (sum of what was found), segments=int, note=str);
    seconds is None when the coverage is incomplete, and note says why.
    """
    case = Path(case)
    files = [p for p in case.glob(log + "*") if re.fullmatch(re.escape(log) + r"([._-]\d+)?", p.name)]
    segs = []
    for f in files:
        parts = re.split(r"^Exec\s+:", f.read_text(errors="replace"), flags=re.M)
        for part in (parts[1:] if len(parts) > 1 else parts):
            times = [float(x) for x in re.findall(r"^Time = ([-\deE.+]+)", part, re.M)]
            clock = re.findall(r"ClockTime = ([\d.]+) s", part)
            if times:
                step = times[1] - times[0] if len(times) > 1 else 0.0
                segs.append(dict(t0=times[0], t1=times[-1], step=step, clock=float(clock[-1]) if clock else 0.0))
    if not segs:
        return dict(seconds=None, total=0.0, segments=0, note=f"wall time unknown: no {log} with time steps")
    segs.sort(key=lambda g: g["t0"])
    total = sum(g["clock"] for g in segs)
    problems, overlap = [], False
    ctrl = (case / "system" / "controlDict")
    ctxt = ctrl.read_text() if ctrl.exists() else ""
    start, dt0 = _num(ctxt, "startTime"), _num(ctxt, "deltaT") or 0.0
    for g in segs:   # adaptive dt: the first step can be the controlDict deltaT, larger than later ones
        g["step"] = max(g["step"], dt0)
    first = segs[0]
    if start is not None and first["t0"] - start > 1.5 * max(first["step"], 1e-30):
        problems.append(f"earliest log segment starts at t = {first['t0']:g}, not at startTime {start:g}")
    for a, b in zip(segs, segs[1:]):
        tol = 1.5 * max(b["step"], a["step"], 1e-30)
        if b["t0"] > a["t1"] + tol:
            problems.append(f"gap between t = {a['t1']:g} and {b['t0']:g}")
        elif b["t0"] < a["t1"] - 0.5 * max(b["step"], 1e-30):
            overlap = True
    tdirs = time_dirs(case)
    last_seg = max(g["t1"] for g in segs)
    if tdirs and float(tdirs[-1].name) > last_seg + 1.5 * max(segs[-1]["step"], 1e-30):
        problems.append(f"latest time {tdirs[-1].name} is beyond the last logged step {last_seg:g}")
    n = len(segs)
    if problems:
        return dict(seconds=None, total=total, segments=n,
                    note=f"wall time incomplete ({'; '.join(problems)}); logged segments sum to {total/60:.1f} min")
    note = f"wall {total/60:.1f} min" + (f" (sum of {n} log segments)" if n > 1 else "")
    if overlap:
        note += ", includes repeated steps from overlapping restarts"
    return dict(seconds=total, total=total, segments=n, note=note)


def wall_time(case, log="log.simpleFoam"):
    """Solver wall time (s) summed over restart segments, or None if the logs do not cover the whole run
    (see wall_time_info for the reason)."""
    return wall_time_info(case, log)["seconds"]


def rel(case):
    """Case path relative to the repo (for the ladder)."""
    try:
        return str(Path(case).resolve().relative_to(REPO))
    except ValueError:
        return str(case)


# ladder

def ladder_row(rung, case, quantity, value, unit="", reference=None, **kw):
    err = "" if reference in (None, "", 0) else f"{(value - reference) / reference * 100:.2f}"
    row = {"date": dt.date.today().isoformat(), "rung": rung, "case": rel(case), "quantity": quantity,
           "value": f"{value:.6g}", "unit": unit, "reference": "" if reference is None else f"{reference:.6g}",
           "error_pct": err}
    row.update({k: kw.get(k, "") for k in ("mesh", "n_cells", "iterations", "avg_window", "rpm", "note")})
    return row


def append_ladder(rows, path=LADDER, replace=True):
    """Write rows to the ladder. With replace=True (default), a row whose (case, quantity) already exists
    overwrites that row in place, so re-running a script updates the ladder instead of duplicating it;
    other rows are untouched and new keys are appended at the end."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    old = []
    if path.exists() and path.stat().st_size > 0:
        with path.open(newline="") as f:
            r = csv.DictReader(f)
            if r.fieldnames != LADDER_COLUMNS:
                raise SystemExit(f"{path} has a different header; not writing.\n  found:    {r.fieldnames}\n"
                                 f"  expected: {LADDER_COLUMNS}")
            old = list(r)
    key = lambda row: (row["case"], row["quantity"])
    new = {key(row): row for row in rows}
    out, n_rep = [], 0
    for row in old:
        k = key(row)
        if replace and k in new:
            out.append(new.pop(k))
            n_rep += 1
        else:
            out.append(row)
    out += [row for row in rows if key(row) in new]
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LADDER_COLUMNS)
        w.writeheader()
        w.writerows(out)
    print(f"{rel(path)}: {n_rep} rows replaced, {len(rows) - n_rep} appended")
