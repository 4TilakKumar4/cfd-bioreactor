#!/usr/bin/env python3
"""v3 copy (studies/2026-12_kla, night queue item D) of studies/2026-11_geometry_sweep/scripts/build_ami_v2.py. Changes:
geometry_v3 / build_case_v3; the pH probe patch (stationary, noSlip / wall functions); cases go to cases/ami/<src>_AMI;
a cellZone 'surfaceLayer' (the cells owning the freeSurface faces, topoSet) monitored by volFieldValue (volume-mean epsilon
and k every 10 steps) for the AMI-to-steady ratio of near-surface epsilon; writeInterval 2 s with purgeWrite 2 (disk).
Original description (v2):
Time-dependent (AMI) version of a steady study case (user 2026-11-21: th30_t1.5_w0.40 at 250 mL / 441 rpm).

Builds CASE_AMI next to the steady case SRC (SRC is not modified):
  mesh     SRC's final mesh (constant/polyMesh, same cells); the conforming cylindrical rotor faceZones rotorLower /
           rotorUpper (r = 16 mm, the snapped interfaces of the study) -> cyclicAMI pairs with createBaffles, then
           mergeOrSplitBaffles -split (as rung 3f / tutorials mixerVesselAMI, v2606)
  motion   constant/dynamicMeshDict: solidBody rotatingMotion of both rotor cellZones, omega of SRC (+z, pumping down)
  fields   0/: SRC's converged steady fields (latest iteration) copied cell by cell (scripts/copy_internal_fields.py, the
           project's shared tool, used by path); BCs: blades and hubs movingWallVelocity (they move with the mesh), shaft
           rotatingWallVelocity (crosses moving and fixed regions), tank walls / boss / sparge tube noSlip,
           AMI patches cyclicAMI (as rung 3f)
  solver   pimpleFoam, Euler, the steady case's schemes without the steady-state 'bounded' correction; PIMPLE as rung 3f
           (2 outer, 1 pressure corrector, 1 non-orthogonal, correctPhi); fixed dt = 1 degree of rotation per step
  monitors cases/common/functions (forces every step, tank averages, y+, slices) + config/flowPattern_v2 + shaftForces,
           and system/tracerFunctions (#includeIfPresent; written by scripts/ami_v2.py inject)
  output   writeInterval 1 s, purgeWrite 0 (user), 4 ranks (hierarchical 1 1 4, as rung 3f on this Mac)
Usage: python3 build_ami_v2.py SRC [--end 0.1]
"""
import argparse
import json
import math
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402
from build_case_v3 import hdr  # noqa: E402

REPO = G.STUDY.parents[1]


def latest(case):
    ts = [p for p in case.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name) and p.name != "0"]
    return max(ts, key=lambda p: float(p.name))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src")
    ap.add_argument("--end", type=float, default=0.1, help="endTime, s (cost test 0.1 s; the full run is set later)")
    ap.add_argument("--write-interval", type=float, default=2.0, help="writeInterval, s (17/47 mm test: 0.5 for M snapshots)")
    a = ap.parse_args()
    src = Path(a.src).resolve()
    info = json.loads((src / "case.json").read_text())
    om = info["omega"]
    dt = math.radians(1.0) / om
    case = G.STUDY / "cases" / "ami" / (src.name + "_AMI")
    if case.exists():
        shutil.rmtree(case)
    for d in ("0.orig", "constant", "system"):
        (case / d).mkdir(parents=True)
    for f in ("transportProperties", "turbulenceProperties"):
        shutil.copy(src / "constant" / f, case / "constant" / f)
    rel = lambda p: "../" * (len(case.relative_to(REPO).parts) + 1) + p  # includes are relative to system/  # noqa: E731
    (case / "constant" / "dynamicMeshDict").write_text(hdr("dynamicMeshDict", loc="constant") + f"""
// Both rotor cellZones turn as solid bodies about +z (pumping down), omega of {src.name} ({info['rpm']:g} rpm).
// Keywords as tutorials/multiphase/interFoam/RAS/mixerVesselAMI (v2606) and rung 3f; cellZone is a regular expression.
dynamicFvMesh           dynamicMotionSolverFvMesh;
motionSolverLibs        (fvMotionSolvers);
motionSolver            solidBody;
cellZone                "rotor(Lower|Upper)";
solidBodyMotionFunction rotatingMotion;
origin                  (0 0 0);
axis                    (0 0 1);
omega                   {om:.6g};
""")
    amip = ""
    for zn, n1, n2 in (("rotorLower", "AMILower1", "AMILower2"), ("rotorUpper", "AMIUpper1", "AMIUpper2")):
        amip += f"""
    {zn}
    {{
        type        faceZone;
        zoneName    {zn};
        patches
        {{
            master {{ name {n1}; type cyclicAMI; matchTolerance 0.0001; neighbourPatch {n2}; transform noOrdering; }}
            slave  {{ name {n2}; type cyclicAMI; matchTolerance 0.0001; neighbourPatch {n1}; transform noOrdering; }}
        }}
    }}"""
    (case / "system" / "createBafflesDict.AMI").write_text(hdr("createBafflesDict", loc="system") +
        "// rotor faceZones -> cyclicAMI pairs (as rung 3f, tutorials mixerVesselAMI v2606)\ninternalFacesOnly true;\nbaffles\n{" + amip + "\n}\n")
    (case / "system" / "topoSetDict.surface").write_text(hdr("topoSetDict", loc="system") + """
// cellZone surfaceLayer = the cells owning the freeSurface faces (near-surface epsilon and k monitor)
actions
(
    { name surfF; type faceSet; action new; source patchToFace; patch freeSurface; }
    { name surfaceLayer; type cellSet; action new; source faceToCell; set surfF; option owner; }
    { name surfaceLayer; type cellZoneSet; action new; source setToCellZone; set surfaceLayer; }
);
""")
    (case / "system" / "decomposeParDict").write_text(hdr("decomposeParDict", loc="system") +
        "numberOfSubdomains 4;\nmethod hierarchical;\ncoeffs { n (1 1 4); }\n")
    (case / "system" / "fvSchemes").write_text(hdr("fvSchemes", loc="system") + """
// The steady case's schemes made transient (as rung 3f): ddt Euler; 'bounded Gauss' -> 'Gauss'.
ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      Gauss linearUpwind grad(U);
    turbulence      Gauss limitedLinear 1;
    div(phi,k)      $turbulence;
    div(phi,epsilon) $turbulence;
    div(phi,C)      Gauss limitedLinear 1;       // tracers (system/tracerFunctions, schemesField C)
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes   { default limited corrected 0.5; }
wallDist        { method meshWave; }
""")
    (case / "system" / "fvSolution").write_text(hdr("fvSolution", loc="system") + """
// PIMPLE as rung 3f (v2606 AMI mixer tutorials): 2 outer correctors, 1 pressure corrector, correctPhi
solvers
{
    p        { solver GAMG; smoother GaussSeidel; tolerance 1e-06; relTol 0.01; }
    pFinal   { $p; relTol 0; }
    "pcorr.*" { solver GAMG; smoother GaussSeidel; tolerance 0.02; relTol 0; }
    "(U|k|epsilon)"      { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-06; relTol 0.1; }
    "(U|k|epsilon)Final" { $U; relTol 0; }
    "(C|C07|C09)"        { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; }
}
PIMPLE
{
    correctPhi                  yes;
    nOuterCorrectors            2;
    nCorrectors                 1;
    nNonOrthogonalCorrectors    1;
    pRefCell                    0;
    pRefValue                   0;
}
relaxationFactors { equations { ".*" 1; } }
""")
    (case / "system" / "controlDict").write_text(hdr("controlDict", loc="system") + f"""
// AMI (rotating mesh) version of {src.name}: scripts/build_ami_v2.py. Driven by scripts/ami_v2.py.
application     pimpleFoam;
startFrom       latestTime;
startTime       0;
stopAt          endTime;        // ami_v2.py sets writeNow when the torque has settled
endTime         {a.end:g};
deltaT          {dt:.6g};       // fixed: 1 degree of rotation per step at {info['rpm']:g} rpm (one revolution = 360 steps)
writeControl    adjustableRunTime;
writeInterval   {a.write_interval:g};
purgeWrite      2;              // v3: keep the last 2 writes (disk); monitors hold the history
writeFormat     binary;         // binary to save disk (27 GB free at set-up)
writePrecision  8;
writeCompression off;
timeFormat      general;
timePrecision   8;
runTimeModifiable true;
adjustTimeStep  no;
impellerLowerPatches ("impellerLower.*");
impellerUpperPatches ("impellerUpper.*");
impellerLowerZ       {info['zimp'][0]};
impellerUpperZ       {info['zimp'][1]};
rhoInf               {info['rho']};
functions
{{
    #include "{rel('cases/common/functions')}"
    #include "{rel(str(G.flow_pattern_file(info['zimp']).relative_to(REPO)))}"
    shaftForces
    {{
        type forces; libs (forces); patches (shaft); rho rhoInf; rhoInf $rhoInf; CofR (0 0 0);
        writeControl timeStep; writeInterval 10; log false;
    }}
    surfaceLayer
    {{
        type volFieldValue; libs (fieldFunctionObjects); fields (epsilon k); operation volAverage; regionType cellZone;
        name surfaceLayer; writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep;
        writeInterval 10; log false;
    }}
    #includeIfPresent "tracerFunctions"
}}
""")
    bc = {
        "U": ('[0 1 -1 0 0 0 0]', "uniform (0 0 0)",
              '    "(walls|boss|spargeTube|sparger|phProbe)" { type noSlip; }\n'
              '    "impeller.*" { type movingWallVelocity; value uniform (0 0 0); }   // move with the rotating mesh\n'
              f'    shaft {{ type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega {om:.6g}; }}\n'),
        "p": ('[0 2 -2 0 0 0 0]', "uniform 0", '    "(walls|boss|spargeTube|sparger|phProbe|shaft|impeller.*)" { type zeroGradient; }\n'),
        "k": ('[0 2 -2 0 0 0 0]', "uniform 6e-4",
              '    "(walls|boss|spargeTube|sparger|phProbe|shaft|impeller.*)" { type kqRWallFunction; value uniform 6e-4; }\n'),
        "epsilon": ('[0 2 -3 0 0 0 0]', "uniform 1.3e-3",
                    '    "(walls|boss|spargeTube|sparger|phProbe|shaft|impeller.*)" { type epsilonWallFunction; value uniform 1.3e-3; }\n'),
        "nut": ('[0 2 -1 0 0 0 0]', "uniform 0",
                '    "(walls|boss|spargeTube|sparger|phProbe|shaft|impeller.*)" { type nutkWallFunction; value uniform 0; }\n'),
    }
    for f, (dim, val, b) in bc.items():
        cls = "volVectorField" if f == "U" else "volScalarField"
        (case / "0.orig" / f).write_text(hdr(f, cls, "0") + f"\ndimensions {dim};\ninternalField {val};\nboundaryField\n{{\n"
                                         f"{b}    freeSurface {{ type symmetryPlane; }}\n"
                                         f"    \"AMI.*\" {{ type cyclicAMI; value $internalField; }}   // rotor-stator interfaces (as rung 3f)\n}}\n")
    td = latest(src)
    (case / "Allrun.pre").write_text(f"""#!/bin/sh
# AMI case preparation (scripts/build_ami_v2.py). Run:  openfoam ./Allrun.pre
cd "${{0%/*}}" || exit 1
. "${{WM_PROJECT_DIR:?}}/bin/tools/RunFunctions"
rm -rf constant/polyMesh 0 processor* log.createBaffles log.mergeOrSplitBaffles log.checkMesh log.decomposePar log.copyFields
mkdir -p constant && cp -r "{src}/constant/polyMesh" constant/ && rm -rf constant/polyMesh/sets
foamDictionary -entry writeFormat -set ascii system/controlDict > /dev/null   # mesh and 0/ in ascii for copy_internal_fields.py
runApplication createBaffles -dict system/createBafflesDict.AMI -overwrite || exit 1
runApplication mergeOrSplitBaffles -split -overwrite || exit 1
runApplication checkMesh || exit 1
runApplication topoSet -dict system/topoSetDict.surface || exit 1     # cellZone surfaceLayer (cells under the free surface)
cp -r 0.orig 0
python3 "{REPO / 'scripts' / 'copy_internal_fields.py'}" "{td}" . > log.copyFields 2>&1 || {{ cat log.copyFields; exit 1; }}
echo "initial fields from {td}" >> log.copyFields
foamDictionary -entry writeFormat -set binary system/controlDict > /dev/null  # run output in binary (disk)
runApplication decomposePar -force || exit 1
""")
    (case / "Allrun.pre").chmod(0o755)
    (case / "Allclean").write_text('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0 processor* postProcessing log.* [1-9]* 0.[0-9]* constant/polyMesh\n')
    (case / "Allclean").chmod(0o755)
    js = dict(info, label=f"AMI (rotating mesh) version of {src.name}", source=str(src), source_time=td.name, deltaT=dt,
              rev_period=2 * math.pi / om, ranks=4)
    (case / "case.json").write_text(json.dumps(js, indent=1))
    (case / "README.md").write_text(f"""# {case.name}

- **Purpose:** time-dependent test of the steady result for the best candidate (user 2026-11-21): time-accurate N_p, and
  the mixing time from a tracer injected into the settled transient flow. Compared with the steady (MRF) N_p, the
  frozen-flow θ₉₅, 1.34 and 4.4 s.
- **Geometry:** identical to `{src.name}` (same mesh and cells): elephant-ear blades θ {info['theta']}°, t {info['t']*1e3:g} mm,
  w/D {info['w']}; corrected hardware (shaft, hubs, boss, sparge tube); free surface H {info['derived']['H']*1e3:.3f} mm for {info['fill_mL']:g} mL.
- **Models:** pimpleFoam with a rotating mesh (AMI on the snapped cylindrical rotor interfaces, r 16 mm, as rung 3f); standard
  k–ε, wall functions; 37 °C water; {info['rpm']:g} rpm; fixed dt {dt:.4g} s (1° per step).
- **Changed from the steady case:** MRF → rotating mesh (cyclicAMI); simpleFoam → pimpleFoam; blades and hubs
  movingWallVelocity; initial flow = the steady case's iteration {td.name}.
- **Run:** `openfoam ./Allrun.pre`, then `python3 scripts/ami_v2.py` phases (test / settle / inject / analyse).
""")
    print(f"AMI case {case} (dt {dt:.6g} s, rev {2*math.pi/om:.5f} s, initial fields {td})")


if __name__ == "__main__":
    main()
