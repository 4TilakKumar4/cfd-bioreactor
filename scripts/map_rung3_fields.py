#!/usr/bin/env python3
"""Copy the converged rung 3 single-phase solution into a rung 4 two-phase 0/ directory, cell by cell.

The rung 4 mesh is the rung 3 L2 mesh (same snappyHexMesh/topoSet dicts; only the top and sparger patch
types differ), and the cell numbering is identical: same number of cells and identical owner/neighbour
lists for all internal faces. This script checks that and refuses otherwise. Then, in CASE/0/:

    rung 3 U       -> U.water and U.air (gas starts at the liquid velocity; drag sets the slip)
    rung 3 k       -> k.water, km
    rung 3 epsilon -> epsilon.water, epsilonm
    rung 3 nut     -> nut.water

Only internalField is replaced. Boundary entries that said `$internalField` are first fixed to the
original uniform value, so they keep their size. p, p_rgh, alpha and T are not touched (rung 3 has a
kinematic p without gravity).

Usage:  python3 scripts/map_rung3_fields.py CASE [--src cases/rung3_ambrBlades1p] [--time 3000]
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]

MAP = {"U": ["U.water", "U.air"], "k": ["k.water", "km"], "epsilon": ["epsilon.water", "epsilonm"],
       "nut": ["nut.water"]}


def labels(fn):
    t = Path(fn).read_text()
    i = t.index("(", t.index("}", t.index("FoamFile")))
    return np.array(t[i + 1:t.rindex(")")].split(), int)


def n_internal(poly):
    m = re.search(r"nInternalFaces:\s*(\d+)", (poly / "owner").read_text())
    return int(m.group(1))


def check_same_cells(src_poly, dst_poly):
    ni = n_internal(src_poly)
    if ni != n_internal(dst_poly):
        sys.exit("different number of internal faces: meshes differ, use mapFields instead")
    for f in ("owner", "neighbour"):
        a, b = labels(src_poly / f)[:ni], labels(dst_poly / f)[:ni]
        if not np.array_equal(a, b):
            sys.exit(f"internal {f} lists differ: cell numbering differs, use mapFields instead")
    return ni


def internal_block(txt):
    """(start, end, kind) of the internalField entry text, kind 'uniform' or 'nonuniform'."""
    m = re.search(r"^internalField\s+(uniform|nonuniform)\b", txt, re.M)
    if m.group(1) == "uniform":
        end = txt.index(";", m.start())
    else:
        # nonuniform List<...> N ( ... ) ;  -- the outer ')' is the first one followed only by ';'
        end = re.compile(r"\)\s*;").search(txt, txt.index("(", m.start())).end() - 1
    return m.start(), end, m.group(1)   # end = index of the ';'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--src", default=str(REPO / "cases" / "rung3_ambrBlades1p"))
    ap.add_argument("--time", default="3000")
    a = ap.parse_args()
    case, src = Path(a.case), Path(a.src)
    ni = check_same_cells(src / "constant" / "polyMesh", case / "constant" / "polyMesh")
    print(f"cell numbering identical ({ni} internal faces): copying cell values directly")
    for s, targets in MAP.items():
        stxt = (src / a.time / s).read_text()
        st, en, kind = internal_block(stxt)
        if kind != "nonuniform":
            sys.exit(f"{src / a.time / s}: expected a nonuniform internalField")
        new_internal = stxt[st:en]          # 'internalField nonuniform List<..> N (...)'
        for t in targets:
            f = case / "0" / t
            txt = f.read_text()
            dst, den, dkind = internal_block(txt)
            if dkind != "uniform":
                sys.exit(f"{f}: internalField already nonuniform (run on a fresh copy of 0.orig)")
            uni = re.match(r"internalField\s+(uniform\s+.*)", txt[dst:den]).group(1).strip()
            body = txt[:dst] + new_internal + txt[den:]
            body = body.replace("$internalField", uni)
            f.write_text(body)
            print(f"  {s:8s} -> 0/{t}  (boundary $internalField -> {uni})")


if __name__ == "__main__":
    main()
