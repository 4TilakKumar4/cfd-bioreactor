#!/usr/bin/env python3
"""Copy the internalField of each field from SRC (a time folder) into the field files of DST (a 0/ folder that
already has the right boundaryField), keeping DST's boundary conditions (boundary `$internalField` values become
uniform zero placeholders). For cases on the SAME cells (rung 3e ->
rung 3f: createBaffles turns internal faces into AMI patches but keeps every cell and its order), so no
interpolation is needed. Checks the cell count of each copied list against DST's mesh (owner/neighbour).

Usage:  python3 scripts/copy_internal_fields.py SRC_TIME_DIR DST_CASE [--fields U p k epsilon nut] [--time 0]
"""
import argparse
import re
from pathlib import Path

import numpy as np


def n_cells(case):
    def labels(f):
        t = re.sub(r"/\*.*?\*/", "", (case / "constant" / "polyMesh" / f).read_text(), flags=re.S)
        t = t[t.index("}", t.index("FoamFile")) + 1:]
        return np.array(t[t.index("(") + 1:t.rindex(")")].split(), int)
    return int(max(labels("owner").max(), labels("neighbour").max())) + 1


def internal_block(txt):
    """(start, end) of 'internalField ...;' including a nonuniform list."""
    m = re.search(r"^internalField\s+", txt, re.M)
    s = m.start()
    if re.match(r"internalField\s+uniform", txt[s:]):
        return s, txt.index(";", s) + 1
    i = txt.index("(", s)
    depth, j = 0, i
    while True:
        c = txt[j]
        depth += (c == "(") - (c == ")")
        if depth == 0:
            break
        j += 1
    return s, txt.index(";", j) + 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--fields", nargs="+", default=["U", "p", "k", "epsilon", "nut"])
    ap.add_argument("--time", default="0")
    a = ap.parse_args()
    src, dst = Path(a.src), Path(a.dst)
    nc = n_cells(dst)
    for f in a.fields:
        st = (src / f).read_text()
        s0, s1 = internal_block(st)
        blk = st[s0:s1]
        m = re.search(r"nonuniform\s+List<\w+>\s*(\d+)", blk)
        if not m or int(m.group(1)) != nc:
            raise SystemExit(f"{f}: source has {m.group(1) if m else 'uniform'} values, target mesh {nc} cells")
        tf = dst / a.time / f
        tt = tf.read_text()
        d0, d1 = internal_block(tt)
        rest = tt[d1:]
        # `value $internalField;` in boundaryField would now paste the whole cell list into every patch: replace it
        # by a uniform zero. These patch values are only initial placeholders that each BC recomputes (wall
        # functions, kqR = zero gradient, movingWallVelocity, cyclicAMI, symmetryPlane).
        zero = "uniform (0 0 0)" if "volVectorField" in tt[:d0] else "uniform 0"
        n_rep = rest.count("$internalField")
        rest = rest.replace("$internalField", zero)
        tf.write_text(tt[:d0] + blk + rest)
        print(f"{f}: {nc} cell values copied from {src / f}; {n_rep} boundary '$internalField' -> {zero}")


if __name__ == "__main__":
    main()
