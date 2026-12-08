#!/usr/bin/env python3
"""bubble_oneway.py: one-way bubble model on a frozen single-phase flow (user 2026-12-05, item 6c; KLA_PLAN_V2.md: bubble
statistics from one-way-coupled runs on the single-phase flow, checked against one full two-phase run).

Model (gas does not act on the liquid):
  d(alpha)/dt + div(phi_g alpha) = div(D grad alpha),   phi_g = phi + u_slip (S_f . e_z)
  - phi: the steady case's own face flux (frozen; MRF-relative inside the rotor zones, as mixing_v3.py uses), zero on walls.
  - u_slip: terminal rise velocity of a bubble of diameter d_b (default 3 mm, the F / rung 4 value) with the Schiller-Naumann
    drag law (the drag model of F): C_D = 24/Re (1 + 0.15 Re^0.687) for Re < 1000, else 0.44.
  - slip flux (drift-flux form, hindered): u_slip S_f,z (1 - alpha_downstream) on internal faces, u_slip S_f,z on the free
    surface (gas leaves), zero on walls; updated every step from the previous alpha (coded function object updatePhiGas).
    Cells capped by a wall fill towards alpha = 1 and then stop taking gas from below. (Tried first: a constant slip on
    internal faces, which piled gas up without bound under walls, alpha ~1000 in 0.05 s; and a divergence-free projection
    of the slip, which removes the net rise in a vessel closed except at the top.)
  - D = nut / sigma, sigma = 0.7 (turbulent dispersion; Burns et al. form with the same turbulent Schmidt number F uses),
    written as a frozen field with D = 0 on every boundary (no diffusive gas flux through any patch).
  - sparger: the tube-outlet patch becomes an inlet of pure gas (alpha = 1) with flux Q = 10 mL/min spread by face area.
    The outlet cells can exceed alpha = 1 (inflow is forced; the analysis reports their share of the gas). freeSurface: outflow (alpha zero gradient).
  - Conservative form, Gauss upwind (no "bounded" correction: div(phi_g) != 0 is real, the slip flux). Upwind with implicit
    Euler keeps alpha >= 0 on this non-solenoidal flux; limitedLinear 1 diverged (alpha 4e15 by 0.3 s) and limitedLinear01
    clipped face values at 1, so the sparger cell could not export gas (alpha 17 at 0.3 s). Upwind adds numerical
    diffusion: a first-order result, to be compared with F.
  - a = 6 alpha / d_b (constant d_b; the isothermal size change over the 7 cm depth is < 1 %).
scalarTransportFoam is only the time loop (its own T is zero); alpha is a scalarTransport function object on phi_g
(readFields phiGas, written by this script from the mesh face areas). Implicit Euler, dt 0.5 ms, to --tend s (default 6 s).
Outputs: DEST/bubble.json (holdup = volume-mean alpha over the last 1 s, gas balance, a tank mean and in 2 mm bins),
results/bubble_oneway_test.md; 'compare CASE_2p' -> results/bubble_oneway_compare.md against F's twophase.json.

Usage: python3 bubble_oneway.py all SRC [--dest D] [--db 0.003] [--tend 6]      (setup, run, analyse, report)
       python3 bubble_oneway.py setup|run|analyse SRC_OR_DEST ... | compare CASE_2p
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ST.parents[1] / "scripts"))
sys.path.insert(0, str(ST.parents[1] / "scripts" / "post"))
from foamio import read_field_text, read_internal  # noqa: E402
from mesh_interface_check import face_geometry, read_faces, read_points  # noqa: E402

READY = True                  # smoke test passed 2026-12-05 (0.3 s: alpha >= 0, gas balance +1.7 %); the queue runs the 6 s test
Q_ML_MIN = 10.0
Q = Q_ML_MIN * 1e-6 / 60
G = 9.81
RHO_W, MU_W = 993.3, 0.691e-3       # config/geometry_v3.yaml (water 37 C)
RHO_A = 1.12                        # air at 37 C, 1 atm
SIGMA_T = 0.7
TAVG = 1.0                          # averaging window at the end (s)
HDR = ("/*--------------------------------*- C++ -*----------------------------------*\\\n"
       "  bubble_oneway.py (studies/2026-12_kla)\n\\*---------------------------------------------------------------------------*/\n")


def relp(p):
    p = Path(p).resolve()
    return str(p.relative_to(ST)) if p.is_relative_to(ST) else str(p)


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  bubble_oneway: {msg}"
    print(line, flush=True)
    with open(ST / "logs" / "run_log.md", "a") as f:
        f.write(line + "\n")


def foam(obj, cls="dictionary", loc="system"):
    return HDR + f'FoamFile {{ version 2.0; format ascii; class {cls}; location "{loc}"; object {obj}; }}\n'


def terminal_velocity(d):
    """Schiller-Naumann terminal velocity (m/s) of a bubble of diameter d in water at 37 C."""
    u = 0.2
    for _ in range(200):
        re_ = RHO_W * u * d / MU_W
        cd = 24 / re_ * (1 + 0.15 * re_ ** 0.687) if re_ < 1000 else 0.44
        un = math.sqrt(4 * G * d * (RHO_W - RHO_A) / (3 * RHO_W * cd))
        if abs(un - u) < 1e-10:
            break
        u = 0.5 * (u + un)
    return u, re_, cd


def boundary_patches(P):
    t = (P / "boundary").read_text()
    out = {}
    for m in re.finditer(r"\n\s*(\w+)\s*\{([^}]*)\}", t):
        n, s = re.search(r"nFaces\s+(\d+);", m.group(2)), re.search(r"startFace\s+(\d+);", m.group(2))
        if n and s:
            out[m.group(1)] = dict(start=int(s.group(1)), n=int(n.group(1)))
    return out


def retype_patch(P, name, new_type):
    f = P / "boundary"
    t = f.read_text()
    m = re.search(r"(\n\s*" + name + r"\s*\{)([^}]*)(\})", t)
    body = re.sub(r"\btype\s+\w+;", f"type            {new_type};", m.group(2))
    body = re.sub(r"\n\s*inGroups\s+[^;]*;", "", body)
    f.write_text(t[:m.start()] + m.group(1) + body + m.group(3) + t[m.end():])


def latest(case):
    ts = [p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and float(p.name) > 0]
    return max(ts, key=lambda p: float(p.name))


def internal_list(txt):
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*\n?\s*(\d+)\s*\(", txt)
    n = int(m.group(1))
    s = m.end()
    return np.array(txt[s:txt.index(")", s)].split(), float)[:n]


def set_block(txt, patch, body):
    """Replace the boundaryField entry of PATCH (a { } block without nested braces) by BODY."""
    m = re.search(r"\n(\s*)" + patch + r"\s*\{[^{}]*\}", txt)
    if not m:
        raise SystemExit(f"patch {patch} not found in field file")
    return txt[:m.start()] + f"\n{m.group(1)}{patch}\n{m.group(1)}{{\n{body}\n{m.group(1)}}}" + txt[m.end():]


def slist(a):
    return f"nonuniform List<scalar>\n{len(a)}\n(\n" + "\n".join(f"{x:.9g}" for x in a) + "\n)"


def setup(src, dest, db=3e-3, tend=6.0, dt=5e-4):
    src, dest = Path(src).resolve(), Path(dest).resolve()
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "system").mkdir(parents=True)
    (dest / "constant").mkdir()
    shutil.copytree(src / "constant" / "polyMesh", dest / "constant" / "polyMesh")
    P = dest / "constant" / "polyMesh"
    retype_patch(P, "freeSurface", "patch")
    retype_patch(P, "sparger", "patch")
    bd = boundary_patches(P)
    td = latest(src)
    z0 = dest / "0"
    z0.mkdir()
    # frozen U, nut, phi (as mixing_v3.py), adapted to the retyped patches
    for f in ("U", "nut", "phi"):
        t = read_field_text(td / f).replace(f'location    "{td.name}";', 'location    "0";')
        if f == "U":
            t = set_block(t, "freeSurface", "        type            slip;")
        elif f == "nut":
            t = re.sub(r"type\s+nutkWallFunction;", "type            calculated;", t)
            t = set_block(t, "freeSurface", "        type            calculated;\n        value           uniform 0;")
            t = set_block(t, "sparger", "        type            calculated;\n        value           uniform 0;   // no diffusive gas inflow")
        else:
            t = set_block(t, "freeSurface", "        type            calculated;\n        value           uniform 0;")
        (z0 / f).write_text(t)
    # gas flux: liquid phi + slip u_slip S_f,z, updated every step by the coded function object updatePhiGas with the
    # hindered (drift-flux) form u_slip S_f,z (1 - alpha_downstream); this file holds the alpha = 0 start values.
    us, re_, cd = terminal_velocity(db)
    pts, faces = read_points(P), read_faces(P)
    phi_int = internal_list(read_field_text(td / "phi"))
    nint = len(phi_int)
    _, S = face_geometry(pts, faces[:nint])
    phig_int = phi_int + us * S[:, 2]
    info = dict(src=str(src), src_time=td.name, d_b=db, u_slip=us, Re_b=re_, Cd=cd, sigma_t=SIGMA_T, Q_mL_min=Q_ML_MIN, tend=tend, dt=dt)
    bf = []
    for name, p in bd.items():
        if p["n"] == 0:
            bf.append(f"    {name} {{ type calculated; value uniform 0; }}")
            continue
        _, Sp = face_geometry(pts, faces[p["start"]:p["start"] + p["n"]])
        if name == "freeSurface":
            v = us * Sp[:, 2]
            info["freeSurface_area_m2"] = float(np.linalg.norm(Sp, axis=1).sum())
        elif name == "sparger":
            A = np.linalg.norm(Sp, axis=1)
            v = -Q * A / A.sum()
            info["sparger_area_m2"] = float(A.sum())
        else:
            bf.append(f"    {name} {{ type calculated; value uniform 0; }}")
            continue
        bf.append(f"    {name}\n    {{\n        type calculated;\n        value {slist(v)};\n    }}")
    (z0 / "phiGas").write_text(foam("phiGas", "surfaceScalarField", "0") + "dimensions      [0 3 -1 0 0 0 0];\noriented        oriented;\n"
                               f"internalField   {slist(phig_int)};\nboundaryField\n{{\n" + "\n".join(bf) + "\n}\n")
    # dispersion coefficient D = nut / sigma (frozen, like nut), zero on every boundary: no diffusive gas flux through any
    # patch (an exprField copied nut's sparger value and let gas diffuse back out of the inlet: -10 % in 0.02 s)
    nut_int = read_internal(z0 / "nut")
    (z0 / "Dalpha").write_text(foam("Dalpha", "volScalarField", "0") + "dimensions      [0 2 -1 0 0 0 0];\n"
                               f"internalField   {slist(np.asarray(nut_int) / SIGMA_T)};\n"
                               'boundaryField\n{\n    ".*" { type calculated; value uniform 0; }\n}\n')
    zg = '    ".*" { type zeroGradient; }\n    sparger { type fixedValue; value uniform 1; }'
    (z0 / "alpha").write_text(foam("alpha", "volScalarField", "0") + "dimensions      [0 0 0 0 0 0 0];\ninternalField   uniform 0;\n"
                              f"boundaryField\n{{\n{zg}\n}}\n")
    (z0 / "T").write_text(foam("T", "volScalarField", "0") + "dimensions      [0 0 0 0 0 0 0];\ninternalField   uniform 0;\n"
                          'boundaryField\n{\n    ".*" { type zeroGradient; }\n}\n')
    (dest / "constant" / "transportProperties").write_text(foam("transportProperties", loc="constant") +
                                                           "DT DT [0 2 -1 0 0 0 0] 0;   // scalarTransportFoam's own T is unused\n")
    fos = f"""
    readFlow {{ type readFields; libs (fieldFunctionObjects); fields (phiGas Dalpha); }}
    updatePhiGas
    {{
        type coded; libs (utilityFunctionObjects); name updatePhiGas;
        codeExecute
        #{{
            // drift-flux slip with hindrance: phiGas = phi + u_s S_z (1 - alpha_downstream), alpha of the previous step
            const scalar us = {us:.9g};
            const volScalarField& alpha = mesh().lookupObject<volScalarField>("alpha");
            const surfaceScalarField& phiL = mesh().lookupObject<surfaceScalarField>("phi");
            surfaceScalarField& phiG = const_cast<surfaceScalarField&>(mesh().lookupObject<surfaceScalarField>("phiGas"));
            const surfaceVectorField& Sf = mesh().Sf();
            const labelUList& own = mesh().owner();
            const labelUList& nei = mesh().neighbour();
            forAll(own, f)
            {{
                const scalar s = us*Sf[f].z();
                const label dn = (s > 0) ? nei[f] : own[f];
                phiG[f] = phiL[f] + s*(1.0 - min(max(alpha[dn], 0.0), 1.0));
            }}
        #}};
    }}
    alpha {{ type scalarTransport; libs (solverFunctionObjects); field alpha; phi phiGas; nut Dalpha; bounded01 false;
        schemesField alpha; writeControl writeTime; }}
    tank {{ type volFieldValue; libs (fieldFunctionObjects); fields (alpha); operation volAverage; regionType all;
        writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10; log false; }}
    gasVolume {{ type volFieldValue; libs (fieldFunctionObjects); fields (alpha); operation volIntegrate; regionType all;
        writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10; log false; }}
    tankMax {{ type volFieldValue; libs (fieldFunctionObjects); fields (alpha); operation max; regionType all;
        writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10; log false; }}
    topGas {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name freeSurface; operation weightedSum;
        weightField phiGas; fields (alpha); writeFields false; executeControl timeStep; executeInterval 1; writeControl timeStep;
        writeInterval 10; log false; }}
    spargerGas {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name sparger; operation weightedSum;
        weightField phiGas; fields (alpha); writeFields false; executeControl timeStep; executeInterval 1; writeControl timeStep;
        writeInterval 10; log false; }}"""
    (dest / "system" / "controlDict").write_text(foam("controlDict") + f"""
// One-way bubble model on the frozen flow of {src.name} (scripts/bubble_oneway.py). scalarTransportFoam is only the time loop.
application     scalarTransportFoam;
startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         {tend:g};
deltaT          {dt:g};
writeControl    runTime;
writeInterval   0.25;
purgeWrite      {int(round(TAVG / 0.25)) + 1};
writeFormat     ascii;
writePrecision  8;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
functions
{{{fos}
}}
""")
    (dest / "system" / "fvSchemes").write_text(foam("fvSchemes") + """
ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,T) bounded Gauss upwind; div(phiGas,alpha) Gauss upwind; div(phi,alpha) Gauss upwind; }   // scalarTransport looks up div(phi,<schemesField>) whatever its flux is called
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes   { default limited corrected 0.5; }
""")
    (dest / "system" / "fvSolution").write_text(foam("fvSolution") + """
solvers { "(T|alpha)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; } }
SIMPLE { nNonOrthogonalCorrectors 0; }
""")
    (dest / "Allrun").write_text("""#!/bin/sh
cd "${0%/*}" || exit 1
. "${WM_PROJECT_DIR:?}/bin/tools/RunFunctions"
if [ -f log.scalarTransportFoam ]; then n=1; while [ -f log.scalarTransportFoam.$n ]; do n=$((n+1)); done; mv log.scalarTransportFoam log.scalarTransportFoam.$n; fi
runApplication scalarTransportFoam
""")
    (dest / "Allrun").chmod(0o755)
    (dest / "Allclean").write_text('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf postProcessing log.* [1-9]* 0.[0-9]*\n')
    (dest / "Allclean").chmod(0o755)
    (dest / "case.foam").touch()
    (dest / "bubble_case.json").write_text(json.dumps(info, indent=1))
    (dest / "README.md").write_text(f"""# One-way bubble model on `{src.name}`

Purpose: gas holdup and interfacial area a = 6 alpha / d_b from the frozen single-phase flow (item 6c, user 2026-12-05), to
compare with the two-phase run F on the same mesh. Geometry and mesh: those of `{src}` (copied). Model: see
`scripts/bubble_oneway.py` docstring (alpha transported by phi + u_slip e_z, u_slip {us:.4f} m/s = Schiller-Naumann terminal
velocity of a {db * 1e3:.1f} mm bubble; D = nut / {SIGMA_T}; sparger {Q_ML_MIN:g} mL/min of gas; gas leaves at the free surface).
Changed from the single-phase case: freeSurface and sparger retyped to patch; flow frozen at iteration {td.name}.
""")
    say(f"set up {dest.name}: u_slip {us:.4f} m/s (Re {re_:.0f}, C_D {cd:.3f}), {nint} internal faces, sparger {info['sparger_area_m2'] * 1e6:.3f} mm2")
    return dest


def run(dest):
    dest = Path(dest)
    token = subprocess.Popen(["sleep", "172800"])
    (dest / ".driver.pid").write_text(str(token.pid))
    w = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(dest), "--driver-pid", str(dest / ".driver.pid"),
                          "--interval", "120"], stdout=open(dest / "watch.out", "a"), stderr=subprocess.STDOUT)
    t0 = time.time()
    try:
        rc = subprocess.run(["openfoam", "./Allrun"], cwd=dest, stdout=open(dest / "run.out", "a"), stderr=subprocess.STDOUT).returncode
    finally:
        token.kill()
    say(f"{dest.name}: run rc {rc} after {(time.time() - t0) / 60:.1f} min")
    try:
        w.wait(timeout=300)
    except subprocess.TimeoutExpired:
        pass
    return rc


def read_dat(dest, fo, fname):
    rows = {}
    for d in sorted((dest / "postProcessing" / fo).glob("*"), key=lambda p: float(p.name)):
        f = d / fname
        if f.exists():
            for line in f.read_text().splitlines():
                if line.strip() and not line.startswith("#"):
                    v = line.split()
                    rows[float(v[0])] = float(v[1])
    k = sorted(rows)
    return np.array(k), np.array([rows[x] for x in k])


def analyse(dest):
    dest = Path(dest)
    info = json.loads((dest / "bubble_case.json").read_text())
    src = Path(info["src"])
    out = dict(case=dest.name, src=info["src"], d_b=info["d_b"], u_slip=info["u_slip"], Q_mL_min=info.get("Q_mL_min", 10.0))
    th, hold = read_dat(dest, "tank", "volFieldValue.dat")
    tv, vg = read_dat(dest, "gasVolume", "volFieldValue.dat")
    to, qo = read_dat(dest, "topGas", "surfaceFieldValue.dat")
    ti, qi = read_dat(dest, "spargerGas", "surfaceFieldValue.dat")
    tm, amax = read_dat(dest, "tankMax", "volFieldValue.dat")
    t_end = float(th[-1])
    m = th > t_end - TAVG
    out.update(t_end=t_end, holdup=float(hold[m].mean()), holdup_end=float(hold[-1]), alpha_max=float(amax.max()),
               alpha_min_note="upwind + implicit Euler: alpha >= 0 by construction")
    m1, m2 = (th > t_end - 2 * TAVG / 2) & (th <= t_end - TAVG / 2), th > t_end - TAVG / 2
    out["holdup_change_last_two_halves_pct"] = (float(100 * (hold[m2].mean() / hold[m1].mean() - 1))
                                                 if m1.any() and m2.any() and hold[m1].mean() else None)
    q_in = -np.trapezoid(qi, ti) if len(ti) > 1 else 0.0
    q_out = np.trapezoid(qo, to) if len(to) > 1 else 0.0
    out.update(gas_in_m3=float(q_in), gas_out_m3=float(q_out), gas_tank_m3=float(vg[-1]),
               q_in_mL_min=float(-qi[-1] * 6e7), q_out_end_mL_min=float(qo[-1] * 6e7),
               balance_err_pct=float(100 * (vg[-1] - (q_in - q_out)) / q_in) if q_in else None)
    # fields: mean over the written times in the last TAVG
    tds = [p for p in dest.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and float(p.name) > 0
           and float(p.name) >= t_end - TAVG - 1e-9 and (p / "alpha").exists()]
    td_src = latest(src)
    from twophase_v3 import read_cc_z  # noqa: E402
    z = read_cc_z(td_src / "C") if (td_src / "C").exists() else None
    Vc = read_internal(td_src / "V")
    if z is not None and tds:
        al = np.mean([read_internal(p / "alpha") for p in tds], axis=0)
        H = float(z.max()) + 1e-3
        edges = np.arange(0.0, H + 2e-3, 2e-3)
        idx = np.clip(np.digitize(z, edges) - 1, 0, len(edges) - 2)
        Vb = np.bincount(idx, weights=Vc, minlength=len(edges) - 1)
        ab = np.bincount(idx, weights=al * Vc, minlength=len(edges) - 1) / np.maximum(Vb, 1e-30)
        out["a_profile"] = [dict(z_lo_mm=float(edges[i] * 1e3), z_hi_mm=float(edges[i + 1] * 1e3), alpha=float(ab[i]),
                                 a_m2_m3=float(6 * ab[i] / info["d_b"])) for i in range(len(edges) - 1) if Vb[i] > 0]
        out["a_tank_m2_m3"] = float(6 * np.sum(al * Vc) / Vc.sum() / info["d_b"])
        out["alpha_negative_cells"] = int((al < -1e-8).sum())
        out["alpha_gt1_cells"] = int((al > 1).sum())
        out["gas_share_in_alpha_gt1_cells_pct"] = float(100 * np.sum((al * Vc)[al > 1]) / max(np.sum(al * Vc), 1e-30))
        ok = al <= 1
        out["holdup_excl_gt1"] = float(np.sum((al * Vc)[ok]) / Vc.sum())
        out["a_tank_excl_gt1_m2_m3"] = float(6 * out["holdup_excl_gt1"] / info["d_b"])
        out["fields_used"] = sorted(p.name for p in tds)
    txt = "".join(p.read_text(errors="replace") for p in dest.glob("log.scalarTransportFoam*"))
    out["fatal_or_nan"] = bool(re.search(r"FOAM FATAL|\bnan\b", txt, re.I))
    ex = re.findall(r"ExecutionTime = ([\d.eE+-]+) s", txt)
    out["wall_s"] = float(ex[-1]) if ex else None
    (dest / "bubble.json").write_text(json.dumps(out, indent=1))
    return out


def report(dest, path=None):
    dest = Path(dest)
    o = json.loads((dest / "bubble.json").read_text())
    path = path or ST / "results" / "bubble_oneway_test.md"
    f = lambda x, s="{:.3g}": "-" if x is None else s.format(x)  # noqa: E731
    L = ["# One-way bubble model: test on the mesh-0.71 single-phase case (item 6c)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/bubble_oneway.py` from `{relp(dest)}/bubble.json`. "
         f"Frozen flow of `{Path(o['src']).name}`; d_b {o['d_b'] * 1e3:.1f} mm, u_slip {o['u_slip']:.4f} m/s (Schiller-Naumann terminal "
         f"velocity), D = nut/{SIGMA_T}, {o.get('Q_mL_min', 10.0):g} mL/min. Model output only; to be compared with the two-phase run F "
         "(`bubble_oneway.py compare`).", "",
         "| quantity | value | note |", "|---|---|---|",
         f"| simulated time | {o['t_end']:.2f} s | averages over the last {TAVG:g} s |",
         f"| holdup (volume-mean alpha) | {f(o['holdup'])} | change between the two halves of the window "
         f"{f(o.get('holdup_change_last_two_halves_pct'), '{:+.2f}')} % |",
         f"| gas in tank | {o['gas_tank_m3'] * 1e6:.4f} mL | in {o['gas_in_m3'] * 1e6:.4f} mL, out {o['gas_out_m3'] * 1e6:.4f} mL |",
         f"| gas balance error | {f(o.get('balance_err_pct'), '{:+.2f}')} % of the gas in | (V_tank - (in - out)) / in |",
         f"| inflow / outflow at the end | {o['q_in_mL_min']:.2f} / {o['q_out_end_mL_min']:.2f} mL/min | |",
         f"| tank-mean a = 6 alpha / d_b | {f(o.get('a_tank_m2_m3'))} m²/m³ | all cells |",
         f"| holdup / a without the alpha > 1 cells | {f(o.get('holdup_excl_gt1'))} / {f(o.get('a_tank_excl_gt1_m2_m3'))} m²/m³ | "
         "the bubbly region only (last written field) |",
         f"| alpha max / cells with alpha < 0 | {f(o.get('alpha_max'))} / {o.get('alpha_negative_cells')} | |",
         f"| cells with alpha > 1 / their share of the gas | {o.get('alpha_gt1_cells')} / {f(o.get('gas_share_in_alpha_gt1_cells_pct'), '{:.1f} %')} | "
         "gas stored at the sparger outlet (inflow forced, outflow limited by the hindered slip); a linear-transport artefact |",
         f"| FOAM FATAL or NaN | {o['fatal_or_nan']} | wall {f((o.get('wall_s') or 0) / 60, '{:.1f}')} min |", ""]
    if o.get("a_profile"):
        L += ["## a by height (2 mm bins)", "", "| z (mm) | alpha | a (m²/m³) |", "|---|---|---|"]
        L += [f"| {r['z_lo_mm']:.0f}-{r['z_hi_mm']:.0f} | {r['alpha']:.2e} | {r['a_m2_m3']:.3g} |" for r in o["a_profile"]]
    path.write_text("\n".join(L) + "\n")
    return path


def compare(case2p):
    case2p = Path(case2p).resolve()
    F = json.loads((case2p / "twophase.json").read_text())
    ci = json.loads((case2p / "case.json").read_text())
    bdir = ST / "cases" / "bubble_oneway" / f"{ci['src_case']}_1way"
    B = json.loads((bdir / "bubble.json").read_text())
    f = lambda x, s="{:.3g}": "-" if x is None else s.format(x)  # noqa: E731
    r = lambda a, b: f"{a / b:.2f}" if a and b else "-"  # noqa: E731
    L = ["# One-way bubble model vs the two-phase run F (item 6c)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/bubble_oneway.py compare`. Two-phase: `{relp(case2p)}/twophase.json`; "
         f"one-way: `{relp(bdir)}/bubble.json`. Same mesh and source flow (`{ci['src_case']}`), same d_b, 10 mL/min. Both are model "
         "results; F is the reference for the one-way model, not measured data.", "",
         "| quantity | two-phase F | one-way | one-way / F |", "|---|---|---|---|",
         f"| holdup | {f(F.get('holdup_mean_window'))} | {f(B.get('holdup'))} | {r(B.get('holdup'), F.get('holdup_mean_window'))} |",
         f"| tank-mean a (m²/m³) | {f(F.get('a_tank_m2_m3'))} | {f(B.get('a_tank_m2_m3'))} | {r(B.get('a_tank_m2_m3'), F.get('a_tank_m2_m3'))} |",
         f"| gas balance error | {f(F.get('balance', {}).get('err_pct'), '{:+.1f} %')} | {f(B.get('balance_err_pct'), '{:+.1f} %')} | |", "",
         "## a by height (2 mm bins)", "", "| z (mm) | a F (m²/m³) | a one-way (m²/m³) | ratio |", "|---|---|---|---|"]
    bp = {round(x["z_lo_mm"]): x for x in B.get("a_profile", [])}
    for x in F.get("a_profile", []):
        y = bp.get(round(x["z_lo_mm"]))
        L.append(f"| {x['z_lo_mm']:.0f}-{x['z_hi_mm']:.0f} | {x['a_m2_m3']:.3g} | {f(y['a_m2_m3'] if y else None)} | "
                 f"{r(y['a_m2_m3'] if y else None, x['a_m2_m3'])} |")
    out = ST / "results" / "bubble_oneway_compare.md"
    out.write_text("\n".join(L) + "\n")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["all", "setup", "run", "analyse", "report", "compare"])
    ap.add_argument("path")
    ap.add_argument("--dest")
    ap.add_argument("--db", type=float, default=3e-3)
    ap.add_argument("--tend", type=float, default=6.0)
    ap.add_argument("--dt", type=float, default=5e-4)
    ap.add_argument("--q", type=float, default=10.0, help="sparge gas rate, mL/min (S3, user 2026-12-08); default 10")
    ap.add_argument("--report", help="report path (default results/bubble_oneway_test.md)")
    a = ap.parse_args()
    global Q_ML_MIN, Q
    Q_ML_MIN, Q = a.q, a.q * 1e-6 / 60
    p = Path(a.path).resolve()
    dest = Path(a.dest).resolve() if a.dest else ST / "cases" / "bubble_oneway" / f"{p.name}_1way"
    if a.cmd in ("all", "setup"):
        setup(p, dest, a.db, a.tend, a.dt)
    if a.cmd in ("all", "run"):
        rc = run(dest if a.cmd == "all" else p)
        if rc:
            sys.exit(rc)
    if a.cmd in ("all", "analyse"):
        o = analyse(dest if a.cmd == "all" else p)
        print(json.dumps({k: v for k, v in o.items() if k != "a_profile"}, indent=1))
    if a.cmd in ("all", "report"):
        print(report(dest if a.cmd == "all" else p, Path(a.report) if a.report else None))
    if a.cmd == "compare":
        print(compare(p))


if __name__ == "__main__":
    main()
