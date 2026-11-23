#!/usr/bin/env python3
"""Build the two isolation tests for the rung 4 torque / nu_t rise (user request 2026-11-22).

Both start from the rung 3 L1 steady solution (cases/rung3_ambrBlades1p/meshStudy/L1, iteration 3000) on the gas-off
control's mesh (cases/rung4c_gasOff/constant/polyMesh: rung 3 L1 cells, staircase MRF zones, sparger patch).

A  cases/rung4iA_singlePhaseGasOffNumerics: rung 3t staircase (pimpleFoam, single phase, standard k-epsilon) with
   exactly three changes taken from the gas-off control:
     velocity scheme  div(phi,U) Gauss limitedLinearV 1        (3t: Gauss linearUpwind grad(U))
     top BC           freeSurface: U slip, p fixed 0 (the single-phase form of the control's slip + prghPressure),
                      k/epsilon inletOutlet, nut calculated    (3t: symmetryPlane)
     maxCo            0.5                                      (3t: 1)
   The sparger patch (16 faces, closed in the control) is a no-slip wall-like patch, as in the control.
   endTime 2.8 s.
B  cases/rung4iB_gasOffKEpsilon: an exact copy of cases/rung4c_gasOff's set-up (no gas) with one change: standard
   kEpsilon for the water phase and laminar air, instead of mixtureKEpsilon for both (the pairing of the v2606
   tutorial multiphase/reactingTwoPhaseEulerFoam/RAS/wallBoiling1D: liquid RAS kEpsilon, gas laminar).
   endTime 1.0 s (continue to 2.8 s only on the user's word).
Refuses to overwrite an existing case folder.
"""
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
C = REPO / "cases"
GAS, R3T = C / "rung4c_gasOff", C / "rung3t_staircase"
SRC = C / "rung3_ambrBlades1p" / "meshStudy" / "L1" / "3000"
A, B = C / "rung4iA_singlePhaseGasOffNumerics", C / "rung4iB_gasOffKEpsilon"

sys.path.insert(0, str(REPO / "scripts"))
from map_rung3_fields import labels, n_internal  # noqa: E402

HDR = """FoamFile
{{
    version     2.0;
    format      ascii;
    class       {cls};
    location    "0";
    object      {obj};
}}
"""


def sub(path, old, new, count=1):
    t = path.read_text()
    if old not in t:
        raise SystemExit(f"{path}: pattern not found: {old!r}")
    path.write_text(t.replace(old, new, count))


def check_cells():
    pg, ps = GAS / "constant" / "polyMesh", SRC.parents[1] / "constant" / "polyMesh"
    if not ps.exists():
        ps = SRC.parent / "constant" / "polyMesh"
    ni = n_internal(pg)
    if ni != n_internal(ps):
        raise SystemExit("internal face count differs from the rung 3 L1 mesh")
    for f in ("owner", "neighbour"):
        if (labels(pg / f)[:ni] != labels(ps / f)[:ni]).any():
            raise SystemExit(f"internal {f} differs from the rung 3 L1 mesh")
    return ni


def internal_block(fn):
    t = fn.read_text()
    i = t.index("internalField")
    j = t.index("boundaryField", i)
    return t[i:j].rstrip() + "\n"


def build_A():
    if A.exists():
        raise SystemExit(f"{A} exists; not overwriting")
    (A / "constant").mkdir(parents=True)
    shutil.copytree(GAS / "constant" / "polyMesh", A / "constant" / "polyMesh")
    for f in ("MRFProperties", "transportProperties", "turbulenceProperties"):
        shutil.copy(R3T / "constant" / f, A / "constant" / f)
    shutil.copytree(R3T / "system", A / "system")
    sub(A / "system" / "fvSchemes", "div(phi,U)      Gauss linearUpwind grad(U);",
        "div(phi,U)      Gauss limitedLinearV 1;   // RUNG 4iA: the gas-off control's velocity scheme (3t: linearUpwind grad(U))")
    cd = A / "system" / "controlDict"
    t = cd.read_text()
    t = re.sub(r"^endTime\s+.*$", "endTime         2.8;            // RUNG 4iA: the gas-off control's span", t, flags=re.M)
    t = re.sub(r"^maxCo\s+.*$", "maxCo           0.5;            // RUNG 4iA: the gas-off control's maxCo (3t: 1)", t, flags=re.M)
    t = re.sub(r"^(stopAt\s+endTime;).*$", r"\1", t, flags=re.M)
    cd.write_text(t)
    sub(A / "system" / "fvSolution", "pRefCell                    0;      // closed tank, as rung 3",
        "pRefCell                    0;      // RUNG 4iA: unused (p is fixed on the top), kept from 3t")

    walls_imp = {
        "U": ("walls { type noSlip; }", '"impeller.*" { type fixedValue; value uniform (0 0 0); }   // MRF sets omega x r'),
        "p": ("walls { type zeroGradient; }", '"impeller.*" { type zeroGradient; }'),
        "k": ("walls { type kqRWallFunction; value uniform 3.75e-5; }", '"impeller.*" { type kqRWallFunction; value uniform 3.75e-5; }'),
        "epsilon": ("walls { type epsilonWallFunction; blending stepwise; value uniform 1.5e-4; }",
                    '"impeller.*" { type epsilonWallFunction; blending stepwise; value uniform 1.5e-4; }'),
        "nut": ("walls { type nutkWallFunction; blending stepwise; value uniform 0; }",
                '"impeller.*" { type nutkWallFunction; blending stepwise; value uniform 0; }'),
    }
    top = {
        "U": "freeSurface { type slip; }   // RUNG 4iA: the control's degassing top (slip); 3t: symmetryPlane",
        "p": "freeSurface { type fixedValue; value uniform 0; }   // RUNG 4iA: single-phase form of the control's prghPressure",
        "k": "freeSurface { type inletOutlet; inletValue uniform 3.75e-5; value uniform 3.75e-5; }   // as the control",
        "epsilon": "freeSurface { type inletOutlet; inletValue uniform 1.5e-4; value uniform 1.5e-4; }   // as the control",
        "nut": "freeSurface { type calculated; value uniform 0; }",
    }
    spg = {
        "U": "sparger { type fixedValue; value uniform (0 0 0); }   // closed sparger, as the control",
        "p": "sparger { type zeroGradient; }",
        "k": "sparger { type fixedValue; value uniform 3.75e-5; }",
        "epsilon": "sparger { type fixedValue; value uniform 1.5e-4; }",
        "nut": "sparger { type calculated; value uniform 0; }",
    }
    dims = {"U": "[0 1 -1 0 0 0 0]", "p": "[0 2 -2 0 0 0 0]", "k": "[0 2 -2 0 0 0 0]", "epsilon": "[0 2 -3 0 0 0 0]",
            "nut": "[0 2 -1 0 0 0 0]"}
    (A / "0.orig").mkdir()
    for f in ("U", "p", "k", "epsilon", "nut"):
        cls = "volVectorField" if f == "U" else "volScalarField"
        unif = "uniform (0 0 0)" if f == "U" else "uniform 0"
        body = (HDR.format(cls=cls, obj=f) + f"\ndimensions      {dims[f]};\n\ninternalField   {unif};   "
                "// replaced by the rung 3 L1 solution in Allrun (scripts/build_twophase_isolation.py --map)\n\n"
                "boundaryField\n{\n    " + "\n    ".join([walls_imp[f][0], walls_imp[f][1], top[f], spg[f]]) + "\n}\n")
        (A / "0.orig" / f).write_text(body)

    (A / "Allrun").write_text("""#!/bin/sh
# RUNG 4iA isolation test: pimpleFoam single phase, standard k-epsilon, with the gas-off control's velocity scheme, top BC
# and maxCo, on the gas-off control's mesh, from the rung 3 L1 steady solution. 4 ranks. Run with:  openfoam ./Allrun
cd "${0%/*}" || exit 1
. "${WM_PROJECT_DIR:?OpenFOAM not sourced - run via the 'openfoam' launcher}/bin/tools/RunFunctions"
if [ ! -d processor0 ]; then
    rm -rf 0 && cp -r 0.orig 0
    python3 ../../scripts/build_twophase_isolation.py --map . > log.mapRung3 2>&1 || { cat log.mapRung3; exit 1; }
    runApplication decomposePar -force
fi
if [ -f log.pimpleFoam ]; then n=1; while [ -f log.pimpleFoam.$n ]; do n=$((n+1)); done; mv log.pimpleFoam log.pimpleFoam.$n; fi
runParallel $(getApplication)
runApplication -o reconstructPar -newTimes
""")
    (A / "Allclean").write_text("""#!/bin/sh
# Remove run output (keeps the mesh, copied from ../rung4c_gasOff).
cd "${0%/*}" || exit 1
rm -rf 0 [1-9]* 0.[0-9]* processor* postProcessing log.pimpleFoam* log.decomposePar log.reconstructPar log.mapRung3 run.out run.pid
""")
    for f in ("Allrun", "Allclean"):
        (A / f).chmod(0o755)
    (A / "case.foam").write_text("")
    (A / "README.md").write_text("""# Rung 4iA: single-phase solver with the gas-off control's numerics (isolation test, PROVISIONAL)

**Purpose.** The gas-off control (`../rung4c_gasOff`, reactingTwoPhaseEulerFoam, no gas) shows the rung 4 torque rise and
nu_t growth; rung 3t staircase (`../rung3t_staircase`, pimpleFoam) does not. This test keeps the single-phase solver and
standard k-epsilon of rung 3t and takes three settings from the gas-off control: if it shows the rise, the cause is among
these three; if not, they are ruled out. Report: `results/twophase_isolation.md`.

**Geometry.** Ambr 250 target vessel, two 4-blade PBTs, rung 3 L1 cells (169,576), staircase MRF zones (300 rpm).
`constant/polyMesh` copied from `../rung4c_gasOff` (rung 3t's mesh with the sparger patch: 16 wall faces become a closed
`sparger` patch, one hub face differs, ~2,400 snapped points near the blades differ by <= 0.13 mm).

**Models.** pimpleFoam, incompressible, nu 1e-6, standard kEpsilon, MRF; PIMPLE 2 outer / 1 pressure / 1 non-orth corrector
(as rung 3t). Start: the rung 3 L1 steady solution (iteration 3000) for U, k, epsilon, nut, cell by cell; p starts at 0
(the control's p_rgh is not mapped either). Monitors: rung 3t's (forces, tankAverage nut/k/epsilon, discs, flowPattern).

**What changed from rung 3t staircase** (each taken from the gas-off control):
1. velocity scheme: div(phi,U) Gauss limitedLinearV 1 (was linearUpwind grad(U));
2. top boundary: freeSurface U slip, p fixed 0, k/epsilon inletOutlet (was symmetryPlane);
3. maxCo 0.5 (was 1).
Also endTime 2.8 s and the mesh file as above. Built by `scripts/build_twophase_isolation.py`.

Run: `openfoam ./Allrun` (from zsh). Stop: `bash scripts/stop_rung4.sh cases/rung4iA_singlePhaseGasOffNumerics` (repo root).
""")


def build_B():
    if B.exists():
        raise SystemExit(f"{B} exists; not overwriting")
    B.mkdir()
    for f in ("0.orig", "constant", "system"):
        shutil.copytree(GAS / f, B / f)
    for f in ("Allrun", "Allclean", "Allmesh", "case.foam"):
        shutil.copy2(GAS / f, B / f)
    sub(B / "constant" / "turbulenceProperties.water", "RASModel        mixtureKEpsilon; //LaheyKEpsilon;",
        "RASModel        kEpsilon;   // RUNG 4iB: standard k-epsilon for the water phase (control: mixtureKEpsilon); "
        "as tutorials/multiphase/reactingTwoPhaseEulerFoam/RAS/wallBoiling1D (liquid)")
    sub(B / "constant" / "turbulenceProperties.air", "simulationType      RAS;",
        "simulationType      laminar;   // RUNG 4iB: laminar air (no gas present), as wallBoiling1D (gas); control: RAS mixtureKEpsilon")
    t = (B / "constant" / "turbulenceProperties.air").read_text()
    if "laminar\n{" not in t and not re.search(r"^laminar\s*\{", t, re.M):
        (B / "constant" / "turbulenceProperties.air").write_text(t.rstrip() + "\n\nlaminar\n{\n    model           Stokes;\n}\n")
    cd = B / "system" / "controlDict"
    t = cd.read_text()
    t2 = re.sub(r"^endTime\s+.*$", "endTime         1.0;            // RUNG 4iB: to 1.0 s, then report (to 2.8 s only on the user's word)",
                t, flags=re.M)
    if t2 == t:
        raise SystemExit("endTime not found in B controlDict")
    cd.write_text(t2)
    (B / "README.md").write_text("""# Rung 4iB: gas-off control with standard k-epsilon for water (isolation test, PROVISIONAL)

**Purpose.** Tests whether mixtureKEpsilon causes the torque rise and nu_t growth of the gas-off control (`../rung4c_gasOff`)
and of rung 4. If this run tracks rung 3t staircase, mixtureKEpsilon is the cause; if it still rises, the cause is in
the two-phase solver's treatment of the liquid (or settings shared with the control). Report: `results/twophase_isolation.md`.

**Geometry.** As the gas-off control (rung 3 L1 cells, 169,576; staircase MRF zones, 300 rpm; `constant/polyMesh` copied).

**Models.** As the gas-off control (reactingTwoPhaseEulerFoam, basicTwoPhaseSystem, sparger closed, no gas, degassing top,
same schemes, solution settings, maxCo 0.5, monitors and start: rung 3 L1 mapped by `scripts/map_rung3_fields.py`), except
the turbulence model.

**What changed from the gas-off control (`rung4c_gasOff`).**
- `constant/turbulenceProperties.water`: RAS kEpsilon (was mixtureKEpsilon).
- `constant/turbulenceProperties.air`: laminar, Stokes (was RAS mixtureKEpsilon). The pairing (liquid kEpsilon, gas laminar)
  is the one in the v2606 tutorial `multiphase/reactingTwoPhaseEulerFoam/RAS/wallBoiling1D`; v2606's phase-compressible
  models are kEpsilon, kOmegaSST, LaheyKEpsilon, continuousGasKEpsilon, mixtureKEpsilon, phasePressure.
- endTime 1.0 s (was 2.8 s). Continue to 2.8 s only on the user's word.
Built by `scripts/build_twophase_isolation.py`.

Run: `openfoam ./Allrun` (from zsh). Stop: `bash scripts/stop_rung4.sh cases/rung4iB_gasOffKEpsilon` (repo root).
""")


def map_A(case):
    case = Path(case).resolve()
    ni = check_cells()
    print(f"cell numbering identical to rung 3 L1 ({ni} internal faces): copying internalField of U, k, epsilon, nut")
    for f in ("U", "k", "epsilon", "nut"):
        dst = case / "0" / f
        t = dst.read_text()
        i = t.index("internalField")
        j = t.index("\n", i)
        dst.write_text(t[:i] + internal_block(SRC / f) + t[j + 1:])
        print(f"  {SRC.relative_to(REPO)}/{f} -> 0/{f}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--map":
        map_A(sys.argv[2])
    elif len(sys.argv) == 1:
        build_A()
        build_B()
        print("built", A.name, B.name)
    else:
        raise SystemExit(__doc__)
