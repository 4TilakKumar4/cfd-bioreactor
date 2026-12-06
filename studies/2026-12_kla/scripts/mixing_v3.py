#!/usr/bin/env python3
"""Mixing time from a passive tracer on the frozen steady flow, v3 (studies/2026-12_kla, user 2026-12-04: like the paper).
v3 changes to studies/2026-11_geometry_sweep/scripts/mixing_v2.py:
  * slug (C = 1, 4 mm sphere) centred 3 mm below the free surface at r = 0.41 T = 25.0 mm (paper, T = 61 mm), azimuth 315 deg
    (config injection; between two baffles, opposite the pH probe);
  * the paper's criterion: t_m = the time after which >= 95 % of the liquid volume stays within +-5 % of the final
    concentration. Per tracer an indicator field ind = 1 where |C / <C>_V - 1| <= 0.05 (<C>_V = the current volume mean,
    conserved = the final value) is volume-averaged every 10 steps (fraction of the volume mixed);
  * a vertical plane through the axis at azimuth 135/315 deg (holds the pH probe and the feed point) sampled every 25 steps
    (0.05 s): local theta95 map = the last time each cell on the plane is outside +-5 % (analyse writes the map, PNG);
  * the v2 probes (floor DO spot, between the impellers, surface by the wall) and the whole-volume CoV are kept.
Original description (v2):
Mixing time from a passive tracer on the frozen steady flow (GEOMETRY_SWEEP.md 3.4).

setup CASE  -> CASE_tracer/: the case's mesh (copied), U, nut and phi of its final iteration (frozen). The tracer is
               convected by the solver's own flux phi: with MRF it is the flux RELATIVE to the rotating frame inside
               the rotor zones and absolute outside (the frozen-rotor treatment, the same flux the MRF solver convects
               with); it is divergence-free and zero through every wall. (A flux built from the absolute U was tried
               first and blew up: the blade-surface velocity omega x r has a component normal to the blades, so it
               passes tracer through the walls.) scalarTransportFoam runs only as a time loop (its own T has DT 0 and is zero);
               the tracers are two scalarTransport function objects, C07 and C09, with D = nu/Sc + nut/Sc_t:
               Sc = 700 (small-molecule tracer in water: D_mol = nu/700 = 1.0e-9 m^2/s, assumed), Sc_t = 0.7 and 0.9.
               Initial slug: C = 1 in a sphere of radius 4 mm centred on the axis 3 mm below the free surface (cells in
               the shaft are not in the mesh). Implicit Euler, dt 2 ms (checked against 1 ms on B2: whole-volume CoV identical to 4 digits, probes within 0.6 %), to --tend s (default 15 s; target 4.4 s).
run CASE    -> openfoam ./Allrun in CASE_tracer
analyse CASE -> theta95 for each tracer at the probes and from the whole-volume coefficient of variation; JSON + md
Probes (all 'assumed' positions): floor DO spot (r 20 mm, z 1.5 mm, azimuth 135 deg, opposite the tube), between the
impellers (r 8 mm, z 39 mm, azimuth 0), near the surface by the wall (r = R(H) - 3 mm, z = H - 3 mm, azimuth 225 deg).
theta95 at a probe = the last time |C / C_inf - 1| > 0.05 (C_inf = the final volume mean, which is conserved);
whole volume: the last time CoV = sqrt(<C^2> - <C>^2) / <C> > 0.05. Times are from the injection (t = 0).
Usage: python3 mixing_v3.py setup|run|analyse CASE [--tend 15]
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402
from build_case_v3 import hdr  # noqa: E402

SC, SCT = 700.0, (0.7, 0.9)
PROBES = {"floor_DO": (0.020, 135, 0.0015), "between_impellers": (0.008, 0, 0.039), "surface_wall": (None, 225, None)}


def latest(case):
    ts = [p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and p.name != "0"]
    return max(ts, key=lambda p: float(p.name))


def probe_points(H):
    R = G.v("vessel.R0") + G.v("vessel.slope") * (H - 0.003)
    pts = {}
    for k, (r, az, z) in PROBES.items():
        if k == "surface_wall":
            r, z = R - 0.003, H - 0.003
        a = math.radians(az)
        pts[k] = (r * math.cos(a), r * math.sin(a), z)
    return pts


def setup(case, tend):
    info = json.loads((case / "case.json").read_text())
    H, nu = info["derived"]["H"], info["nu"]
    tr = case.parent / (case.name + "_tracer")
    if tr.exists():
        shutil.rmtree(tr)
    (tr / "system").mkdir(parents=True)
    (tr / "constant").mkdir()
    shutil.copytree(case / "constant" / "polyMesh", tr / "constant" / "polyMesh")
    (tr / "constant" / "transportProperties").write_text(hdr("transportProperties", loc="constant") + "\nDT DT [0 2 -1 0 0 0 0] 0;   // scalarTransportFoam's own T is unused (zero)\n")
    td = latest(case)
    z0 = tr / "0"
    z0.mkdir()
    for f in ("U", "nut", "phi"):
        t = (td / f).read_text()
        # boundary values: keep the converged ones (MRF wall velocities); the field is frozen
        t = t.replace('location    "%s";' % td.name, 'location    "0";')
        if f == "nut":      # frozen: wall functions would need a turbulence model; keep their converged values
            t = re.sub(r"type\s+nutkWallFunction;", "type            calculated;", t)
        (z0 / f).write_text(t)
    bc = '    ".*" { type zeroGradient; }\n    freeSurface { type symmetryPlane; }'
    for f in ("T", "C07", "C09"):
        (z0 / f).write_text(hdr(f, "volScalarField", "0") + f"\ndimensions [0 0 0 0 0 0 0];\ninternalField uniform 0;\nboundaryField\n{{\n{bc}\n}}\n")
    pts = probe_points(H)
    plist = " ".join(f"({x:.6g} {y:.6g} {z:.6g})" for x, y, z in pts.values())
    fos = ""
    for sct, name in zip(SCT, ("C07", "C09")):
        fos += f"""
    ind{name} {{ type exprField; libs (fieldFunctionObjects); field ind{name}; useNamePrefix false; executeControl timeStep;
        writeControl none; expression "(mag({name} / max(weightAverage({name}), 1e-30) - 1) <= 0.05) ? 1 : 0"; dimensions [0 0 0 0 0 0 0]; }}"""
        fos += f"""
    D{name} {{ type exprField; libs (fieldFunctionObjects); field D{name}; useNamePrefix false; executeControl timeStep;
        writeControl none; expression "{nu / SC:.6g} + nut / {sct:g}"; dimensions [0 2 -1 0 0 0 0]; }}
    {name} {{ type scalarTransport; libs (solverFunctionObjects); field {name}; phi phi; nut D{name}; bounded01 false;
        schemesField C; writeControl writeTime; }}
    {name}sq {{ type exprField; libs (fieldFunctionObjects); field {name}sq; useNamePrefix false; executeControl timeStep;
        writeControl none; expression "sqr({name})"; dimensions [0 0 0 0 0 0 0]; }}"""
    fos += f"""
    readNut {{ type readFields; libs (fieldFunctionObjects); fields (nut); }}
    tracerProbes {{ type probes; libs (sampling); executeControl timeStep; executeInterval 10; writeControl timeStep;
        writeInterval 10; fixedLocations true; fields (C07 C09); probeLocations ({plist}); }}
    tracerVolume {{ type volFieldValue; libs (fieldFunctionObjects); fields (C07 C09 C07sq C09sq indC07 indC09); operation volAverage;
        regionType all; writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10; log false; }}"""
    az = math.radians(G.v("injection.azimuth_deg"))
    nx, ny = math.cos(az + math.pi / 2), math.sin(az + math.pi / 2)        # plane through the axis containing the feed azimuth
    fos += f"""
    tracerPlane {{ type surfaces; libs (sampling); surfaceFormat raw; fields (C07 C09); interpolate false;
        executeControl timeStep; executeInterval 25; writeControl timeStep; writeInterval 25;
        surfaces {{ vplane {{ type cuttingPlane; point (0 0 0.03); normal ({nx:.6f} {ny:.6f} 0); interpolate false; }} }} }}"""
    # readNut must come first: put it at the top
    fos = "\n    readNut { type readFields; libs (fieldFunctionObjects); fields (nut); }" + fos.replace(
        "\n    readNut { type readFields; libs (fieldFunctionObjects); fields (nut); }", "")
    (tr / "system" / "controlDict").write_text(hdr("controlDict", loc="system") + f"""
// Passive tracer on the frozen flow of {case.name} (scripts/mixing_v3.py). scalarTransportFoam is only the time loop.
application     scalarTransportFoam;
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {tend:g};
deltaT          0.002;
writeControl    runTime;
writeInterval   5;
purgeWrite      1;                 // v3: the plane samples and monitors hold the history; keep only the latest fields
writeFormat     ascii;
writePrecision  6;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
functions
{{{fos}
}}
""")
    (tr / "system" / "fvSchemes").write_text(hdr("fvSchemes", loc="system") + """
ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,T) bounded Gauss limitedLinear 1; div(phi,C) bounded Gauss limitedLinear 1; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes   { default limited corrected 0.5; }
""")
    (tr / "system" / "fvSolution").write_text(hdr("fvSolution", loc="system") + """
solvers { "(T|C|C07|C09)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; } }
SIMPLE { nNonOrthogonalCorrectors 0; }
""")
    ri = G.v("injection.r_over_T") * G.v("injection.T_paper")
    sph = f"({ri * math.cos(az):.6g} {ri * math.sin(az):.6g} {H - G.v('injection.depth'):.6g})"
    (tr / "system" / "setFieldsDict").write_text(hdr("setFieldsDict", loc="system") + f"""
defaultFieldValues ( volScalarFieldValue C07 0 volScalarFieldValue C09 0 );
regions ( sphereToCell {{ origin {sph}; radius 0.004; fieldValues ( volScalarFieldValue C07 1 volScalarFieldValue C09 1 ); }} );
""")
    (tr / "Allrun").write_text("""#!/bin/sh
cd "${0%/*}" || exit 1
. "${WM_PROJECT_DIR:?}/bin/tools/RunFunctions"
rm -f log.setFields log.scalarTransportFoam
runApplication setFields
runApplication scalarTransportFoam
""")
    (tr / "Allrun").chmod(0o755)
    (tr / "tracer.json").write_text(json.dumps(dict(source=str(case), source_time=td.name, H=H, nu=nu, Sc=SC, Sct=SCT, slug_origin=sph,
                                                    plane_normal=[nx, ny, 0],
                                                    probes={k: list(v) for k, v in pts.items()}, tend=tend), indent=1))
    print(f"tracer case {tr} (frozen flow of iteration {td.name}, H {H*1e3:.2f} mm)")
    return tr


def _read_dat(path):
    rows = []
    for l in Path(path).read_text().splitlines():
        if l.startswith("#") or not l.strip():
            continue
        rows.append([float(x) for x in l.replace("(", " ").replace(")", " ").split()])
    return np.array(rows)


def theta95(t, y, yinf, tol=0.05):
    out = np.where(np.abs(y / yinf - 1) > tol)[0]
    if not len(out):
        return float(t[0])
    if out[-1] == len(t) - 1:
        return float("nan")                      # not mixed by the end of the run
    return float(t[out[-1] + 1])


def analyse(case):
    tr = case.parent / (case.name + "_tracer")
    pp = tr / "postProcessing"
    vf = sorted(pp.glob("tracerVolume/*/volFieldValue.dat"))[-1]
    V = _read_dat(vf)
    hdrv = [l for l in vf.read_text().splitlines() if l.startswith("# Time")][0].split("\t")
    col = {h.strip("# ").strip(): i for i, h in enumerate(hdrv)}
    t = V[:, 0]
    res = {}
    js0 = json.loads((tr / "tracer.json").read_text())
    js0["N"] = abs(json.loads((case / "case.json").read_text())["rpm"]) / 60
    for name in ("C07", "C09"):
        m, m2 = V[:, col[f"volAverage({name})"]], V[:, col[f"volAverage({name}sq)"]]
        cinf = m[-1]
        cov = np.sqrt(np.maximum(m2 - m**2, 0)) / np.maximum(m, 1e-30)
        bad = np.where(cov > 0.05)[0]
        th_vol = float("nan") if (len(bad) and bad[-1] == len(t) - 1) else float(t[bad[-1] + 1] if len(bad) else t[0])
        pr = _read_dat(sorted(pp.glob(f"tracerProbes/*/{name}"))[-1])
        tp = pr[:, 0]
        r = {"C_inf": float(cinf), "mass_drift_pct": float((m[-1] / m[1] - 1) * 100), "theta95_volume_CoV": th_vol}
        fr = V[:, col[f"volAverage(ind{name})"]]
        bad = np.where(fr < 0.95)[0]
        r["t_m_paper"] = float("nan") if (len(bad) and bad[-1] == len(t) - 1) else float(t[bad[-1] + 1] if len(bad) else t[0])
        r["frac_mixed_end"] = float(fr[-1])
        r["t_end"] = float(t[-1])
        N = js0["N"]
        r["N_t_m_paper"] = r["t_m_paper"] * N
        r["N_theta95_volume_CoV"] = th_vol * N
        for j, k in enumerate(PROBES):
            r[f"theta95_{k}"] = theta95(tp, pr[:, 1 + j], cinf)
        res[name] = r
    js = json.loads((tr / "tracer.json").read_text())
    js["results"] = res
    js["N"] = js0["N"]
    try:
        js["plane"] = plane_map(case, tr, res)
    except Exception as e:  # noqa: BLE001
        js["plane"] = f"failed: {e}"
    (tr / "tracer.json").write_text(json.dumps(js, indent=1))
    print(json.dumps(res, indent=1))
    return res


def plane_map(case, tr, res):
    """Local theta95 on the vertical plane (cell centres): last time |C/C_inf - 1| > 0.05; NaN = not mixed by the end."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    js = json.loads((tr / "tracer.json").read_text())
    nx, ny, _ = js["plane_normal"]
    ex, ey = -ny, nx                                    # in-plane horizontal unit vector (towards the feed side for +s)
    dirs = sorted((p for p in (tr / "postProcessing" / "tracerPlane").iterdir() if p.is_dir()), key=lambda p: float(p.name))
    out = {}
    for name in ("C07", "C09"):
        ts, cs, xyz = [], [], None
        for d in dirs:
            f = d / f"{name}_vplane.raw"
            if not f.exists():
                continue
            a = np.loadtxt(f, comments="#")
            if xyz is None:
                xyz = a[:, :3]
            ts.append(float(d.name))
            cs.append(a[:, 3])
        t = np.array(ts)
        C = np.array(cs)                               # (nt, npts)
        cinf = res[name]["C_inf"]
        outb = np.abs(C / cinf - 1) > 0.05
        last = np.where(outb.any(axis=0), t[outb.shape[0] - 1 - np.argmax(outb[::-1], axis=0)], t[0])
        never = outb[-1]
        th = np.where(never, np.nan, last + (t[1] - t[0]))
        s = xyz[:, 0] * ex + xyz[:, 1] * ey
        z = xyz[:, 2]
        np.savez_compressed(tr / f"plane_theta95_{name}.npz", s=s, z=z, theta95=th, t=t)
        N = js.get("N", 7.35)
        fig, ax = plt.subplots(figsize=(5.2, 7))
        sc = ax.scatter(s * 1e3, z * 1e3, c=th * N, s=2.5, cmap="viridis_r", vmin=0, vmax=np.nanpercentile(th * N, 99) if np.isfinite(th).any() else 1)
        if np.isnan(th).any():
            ax.scatter(s[np.isnan(th)] * 1e3, z[np.isnan(th)] * 1e3, c="red", s=2.5, label="not mixed by the end")
            ax.legend(fontsize=7, loc="lower left")
        plt.colorbar(sc, ax=ax, label="local N·θ₉₅ (revolutions)")
        ax.set(aspect="equal", xlabel="horizontal position in the plane (mm); + = feed side (315°), − = pH-probe side (135°)",
               ylabel="z (mm)", title=f"{case.name}\n{name} (Sc_t {0.7 if name == 'C07' else 0.9}): local θ₉₅ on the vertical plane 135/315°")
        ax.xaxis.label.set_size(7)
        fig.tight_layout()
        fig.savefig(tr / f"plane_theta95_{name}.png", dpi=120)
        plt.close(fig)
        zz = z * 1e3
        H = js["H"] * 1e3
        out[name] = dict(n_points=int(len(z)), not_mixed_frac=float(np.mean(np.isnan(th))),
                         theta95_median_upper_third=float(np.nanmedian(th[zz > 2 * H / 3])),
                         theta95_median_lower_third=float(np.nanmedian(th[zz < H / 3])),
                         theta95_p95=float(np.nanpercentile(th, 95)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("action", choices=["setup", "run", "analyse"])
    ap.add_argument("case")
    ap.add_argument("--tend", type=float, default=15.0)
    a = ap.parse_args()
    case = Path(a.case).resolve()
    if a.action == "setup":
        setup(case, a.tend)
    elif a.action == "run":
        sys.exit(subprocess.run(["openfoam", "./Allrun"], cwd=case.parent / (case.name + "_tracer")).returncode)
    else:
        analyse(case)


if __name__ == "__main__":
    main()
