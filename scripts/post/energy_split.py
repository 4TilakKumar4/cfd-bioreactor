#!/usr/bin/env python3
"""Energy numbers for one single-phase case at one time: P_eps total and split by region, mean |U|, and (if the
case has forces objects) P_shaft from the impeller torque. Used for rungs 2, 2b, 3, 3e and 3f alike.

    P_eps   = rho * sum(epsilon_i V_i)                      (epsilon per unit mass; rho = 1000)
    regions: inside the rotor cellZones (all cellZones of constant/polyMesh/cellZones, or --zones),
             cells next to a wall patch (where the wall function sets epsilon), bulk (neither)
    P_shaft = 2 pi N * sum_impellers |M_z|,  M_z from postProcessing/<forces>/*/moment.dat averaged over the last
              --window fraction of the record (steady) or over [--t0, --t1] (transient)
N comes from constant/MRFProperties, or from constant/dynamicMeshDict (omega) for a rotating-mesh case.
Cell volumes: <time>/V, else 0/V, else --V (a V file of a case with the same cells).

Usage:  python3 scripts/post/energy_split.py CASE [--time latest] [--V FILE] [--window 0.2] [--t0 T --t1 T]
"""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foamio import column, field_exists, read_dat_named, read_field_text, read_internal, time_dirs  # noqa: E402

RHO = 1000.0


def _body(f):
    t = re.sub(r"/\*.*?\*/", "", Path(f).read_text(), flags=re.S)
    return t[t.index("}", t.index("FoamFile")) + 1:]


def rpm(case):
    case = Path(case)
    for f in ("constant/MRFProperties", "constant/dynamicMeshDict"):
        p = case / f
        if p.exists():
            m = re.search(r"^\s*omega\s+([-\deE.+]+);", p.read_text(), re.M)
            if m:
                return abs(float(m.group(1))) * 60 / (2 * math.pi)
    raise SystemExit(f"no omega in {case}/constant")


def cell_zones(case):
    t = _body(Path(case) / "constant" / "polyMesh" / "cellZones")
    out = {}
    for m in re.finditer(r"(\w+)\s*\{\s*type\s+cellZone;\s*cellLabels\s+List<label>\s*(\d+)\s*\(([^)]*)\)", t, re.S):
        out[m.group(1)] = np.array(m.group(3).split(), int)
    return out


def wall_cells(case):
    P = Path(case) / "constant" / "polyMesh"
    t = _body(P / "owner")
    own = np.array(t[t.index("(") + 1:t.rindex(")")].split(), int)
    b = _body(P / "boundary")
    cells = []
    for m in re.finditer(r"(\w+)\s*\{([^}]*)\}", b):
        if re.search(r"type\s+wall;", m.group(2)):
            nf = int(re.search(r"nFaces\s+(\d+)", m.group(2)).group(1))
            sf = int(re.search(r"startFace\s+(\d+)", m.group(2)).group(1))
            cells.append(own[sf:sf + nf])
    return np.unique(np.concatenate(cells)) if cells else np.array([], int)


def read_vectors(path):
    txt = read_field_text(path)
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", txt)
    if m is None:                                       # uniform (x y z)
        u = re.search(r"internalField\s+uniform\s+\(([^)]*)\)", txt).group(1).split()
        return np.array([u], float)
    n = int(m.group(1))
    arr = re.findall(r"\(([^()]*)\)", txt[m.end():m.end() + n * 80 + 1000])[:n]
    return np.array([s.split() for s in arr], float)


def moment_mean(case, fo, window=0.2, t0=None, t1=None):
    names, d = read_dat_named(case, fo, "moment.dat")
    t, mz = d[:, 0], d[:, column(names, "total_z")]
    if t0 is not None:
        s = (t >= t0) & (t <= (t1 if t1 is not None else t.max()))
    else:
        s = np.arange(len(t)) >= int((1 - window) * len(t))
    return mz[s].mean(), t[s].min(), t[s].max(), s.sum()


def energy(case, time=None, V=None, zones=None, window=0.2, t0=None, t1=None):
    case = Path(case)
    td = case / time if time else time_dirs(case)[-1]
    td = Path(td)
    Vf = next((p for p in (td / "V", case / "0" / "V", Path(V) if V else None) if p and field_exists(p)), None)
    if Vf is None:
        raise SystemExit(f"no cell volumes for {case} (write them: postProcess -latestTime -func writeCellVolumes)")
    Vol = read_internal(Vf)
    eps = read_internal(td / "epsilon")
    U = read_vectors(td / "U")
    cz = cell_zones(case)
    if zones:
        cz = {k: v for k, v in cz.items() if k in zones}
    inz = np.zeros(len(Vol), bool)
    for v in cz.values():
        inz[v] = True
    wc = np.zeros(len(Vol), bool)
    wc[wall_cells(case)] = True
    P = RHO * eps * Vol
    out = dict(case=str(case), time=td.name, V_mL=Vol.sum() * 1e6, cells=len(Vol),
               P_eps=P.sum(), mean_eps=np.sum(eps * Vol) / Vol.sum(),
               mean_magU=np.sum(np.linalg.norm(U, axis=1) * Vol) / Vol.sum(), max_magU=np.linalg.norm(U, axis=1).max(),
               zones=list(cz), share_V_zones=Vol[inz].sum() / Vol.sum(), share_P_zones=P[inz].sum() / P.sum(),
               share_V_wall=Vol[wc].sum() / Vol.sum(), share_P_wall=P[wc].sum() / P.sum(),
               share_V_bulk=Vol[~inz & ~wc].sum() / Vol.sum(), share_P_bulk=P[~inz & ~wc].sum() / P.sum(),
               P_zone={k: P[v].sum() for k, v in cz.items()}, rpm=rpm(case))
    N = out["rpm"] / 60
    Ms = {}
    for fo in ("impellerLowerForces", "impellerUpperForces"):
        if (case / "postProcessing" / fo).exists():
            Ms[fo] = moment_mean(case, fo, window, t0, t1)
    if Ms:
        out["M_z"] = {k: v[0] for k, v in Ms.items()}
        out["M_window"] = {k: (v[1], v[2], v[3]) for k, v in Ms.items()}
        out["P_shaft"] = 2 * math.pi * N * sum(abs(v[0]) for v in Ms.values())
        out["P_ratio"] = out["P_eps"] / out["P_shaft"]
        out["Np"] = {k: 2 * math.pi * N * abs(v[0]) / (RHO * N**3 * 0.026**5) for k, v in Ms.items()}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--time")
    ap.add_argument("--V")
    ap.add_argument("--zones", nargs="*")
    ap.add_argument("--window", type=float, default=0.2)
    ap.add_argument("--t0", type=float)
    ap.add_argument("--t1", type=float)
    a = ap.parse_args()
    e = energy(a.case, a.time, a.V, a.zones, a.window, a.t0, a.t1)
    for k, v in e.items():
        print(f"{k:14s} {v}")


if __name__ == "__main__":
    main()
