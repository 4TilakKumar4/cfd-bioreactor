#!/usr/bin/env python3
"""sens_20261203.py: steady MRF sensitivity batch (user 2026-12-03, item 2) on candidate th30_t1.5_w0.40 at 250 mL / 441 rpm,
at impeller heights 24/54 mm and 17/47 mm (17/47 = sensitivity test of the heights, not a geometry estimate). Each change is
made from its baseline steady case (cases/candidates/th30_t1.5_w0.40_250mL_441rpm[_z17_47]) with everything else identical:

  zoneR19.5  rotor zones r 16 -> 19.5 mm (diameter 1.5 D). Axial extent kept (13.26 mm = 2.0 blade heights of this blade,
             6.5 mm tall; >= 1.5 asked). Clear of the baffles (inner edge r 25 mm: 5.5 mm) and of the tube (vertical run
             4.99 mm beside the zone; tube top 1.25 mm below the zone, the tube rule unchanged). Rebuilt + re-meshed.
  rot20      both impellers' blades turned +20 deg about +z (counter-clockwise seen from above) relative to the baffles and
             tube: frozen-rotor blade position. Rebuilt + re-meshed.
  rot40      the same, +40 deg (blades are 120 deg periodic).
  sst        k-omega SST in place of k-epsilon, on the baseline's own mesh (copied); omega start = eps/(0.09 k) of the
             baseline start (24.1 1/s), omegaWallFunction; epsilon = 0.09 k omega is computed every iteration (exprField) so the
             shared function objects, the convergence check and the energy balance (P_eps) work unchanged.

Cases: cases/sensitivity/<baseline>_<change>; 4 serial jobs side by side; a watcher with phone alerts on every case
(driver token per case, so the "finished" alert carries the checks). Results: results/sensitivities_20261203.json;
report: results/sensitivities_20261203.md (python3 sens_20261203.py --report).
Usage: python3 sens_20261203.py [--jobs 4] [--only NAME ...] [--prepare-only] [--report]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
SENS = ST / "cases" / "sensitivity"
CAND = ST / "cases" / "candidates"
RES = ST / "results" / "sensitivities_20261203.json"
MD = ST / "results" / "sensitivities_20261203.md"
RUN = ST / "logs" / "run_log.md"
LOCK = threading.Lock()
BASES = {"24/54 mm": ("th30_t1.5_w0.40_250mL_441rpm", []),
         "17/47 mm": ("th30_t1.5_w0.40_250mL_441rpm_z17_47", ["--zimp", "0.017", "0.047"])}
VARS = [("zoneR19.5", ["--zone-r", "0.0195"], "rotor zones r 19.5 mm (1.5 D)"),
        ("sst", None, "k-ω SST instead of k-ε"),
        ("rot20", ["--blade-phase", "20"], "rotor turned +20°"),
        ("rot40", ["--blade-phase", "40"], "rotor turned +40°")]
COMMON = ["--blades", "ear", "--theta", "30", "--t", "0.0015", "--w", "0.40", "--rpm", "441", "--r-out", "0.008",
          "--fill-mL", "250", "--keep-writes"]
EXPR = """    epsilonFromOmega                            // SST sensitivity: epsilon = beta* k omega (beta* = 0.09) for the shared monitors
    {
        type            exprField;
        libs            (fieldFunctionObjects);
        field           epsilon;
        expression      "0.09*k*omega";
        dimensions      [0 2 -3 0 0 0 0];
        action          new;
        autowrite       true;
        store           true;
        executeControl  timeStep;
        writeControl    writeTime;
    }
"""


def say(msg):
    with LOCK:
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  sensitivity 2026-12-03: {msg}"
        print(line, flush=True)
        with open(RUN, "a") as f:
            f.write(line + "\n")


def error(name, err, **kw):
    sys.path.insert(0, str(HERE))
    from errlog import add_error
    with LOCK:
        add_error(name, err, **kw)
    say(f"{name}: ERROR {err}")


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def record(name, d):
    with LOCK:
        R = json.loads(RES.read_text()) if RES.exists() else {}
        R[name] = d
        RES.write_text(json.dumps(R, indent=1, default=str))


def prepare_sst(base, case):
    def ign(d, names):
        keep = {"log.checkMesh"}
        return [n for n in names if (re.fullmatch(r"[0-9.e+-]+", n) or n.startswith(("processor", "postProcessing", "log.", "checks.",
                "mixing", "mesh_quality", "run.", ".watch")) or n.endswith(".out") or n in ("case.foam",)) and n not in keep]
    shutil.copytree(base, case, ignore=ign)
    tp = case / "constant" / "turbulenceProperties"
    s = tp.read_text()
    assert "RASModel        kEpsilon;" in s
    tp.write_text(s.replace("RASModel        kEpsilon;", "RASModel        kOmegaSST;      // sensitivity 2026-12-03 (was kEpsilon)"))
    e = (case / "0.orig" / "epsilon").read_text()
    k0 = float(re.search(r"internalField\s+uniform\s+(\S+);", (case / "0.orig" / "k").read_text()).group(1))
    e0 = float(re.search(r"internalField\s+uniform\s+(\S+);", e).group(1))
    om = (e.replace("object epsilon;", "object omega;").replace("[0 2 -3 0 0 0 0]", "[0 0 -1 0 0 0 0]")
          .replace("epsilonWallFunction", "omegaWallFunction")
          .replace(f"uniform {re.search(r'internalField\s+uniform\s+(\S+);', e).group(1)};", f"uniform {e0 / (0.09 * k0):.6g};   // = eps/(0.09 k) of the k-epsilon start"))
    (case / "0.orig" / "omega").write_text(om)
    (case / "0.orig" / "epsilon").unlink()                # epsilon comes from the exprField function object
    cd = case / "system" / "controlDict"
    s = cd.read_text()
    i = s.index("functions\n{\n") + len("functions\n{\n")
    cd.write_text(s[:i] + EXPR + s[i:])
    info = json.loads((case / "case.json").read_text())
    info.update(label=f"SENSITIVITY 2026-12-03: k-omega SST on the mesh of {base.name}", turbulence="kOmegaSST", sst_from=str(base))
    (case / "case.json").write_text(json.dumps(info, indent=1, default=str))


def prepare(height, var):
    bname, zarg = BASES[height]
    vname, vargs, vlab = next(v for v in VARS if v[0] == var)
    name = f"{bname}_{vname}"
    case = SENS / name
    if case.exists():
        raise SystemExit(f"{case} exists; not overwriting")
    SENS.mkdir(parents=True, exist_ok=True)
    if vargs is None:
        prepare_sst(CAND / bname, case)
        return name, case, False
    r = subprocess.run([sys.executable, str(HERE / "build_case_v2.py"), "--case", str(case), *COMMON, *zarg, *vargs,
                        "--label", f"SENSITIVITY 2026-12-03: {vlab}, from {bname}"], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("build failed: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    return name, case, True


def one(height, var, prepare_only=False):
    name = f"{BASES[height][0]}_{var}"
    t0 = time.time()
    try:
        name, case, remesh = prepare(height, var)
    except Exception as e:                                       # noqa: BLE001
        error(name, f"prepare failed: {e}")
        record(name, dict(height=height, var=var, status="FAILED", note=str(e)))
        return
    if prepare_only:
        return
    if remesh:
        say(f"{name}: mesh (4 volume passes)")
        if run([sys.executable, str(HERE / "mesh_v2.py"), str(case), "--passes", "4"], ST, case / "mesh_v2.out"):
            error(name, f"meshing / volume failed: {(case / 'mesh_v2.out').read_text().strip().splitlines()[-1:]}")
            record(name, dict(height=height, var=var, status="FAILED", note="meshing failed"))
            return
    run([sys.executable, str(HERE / "mesh_quality_v2.py"), str(case), "--id", name], ST, case / "mesh_quality.out")
    mq = (case / "mesh_quality.out").read_text(errors="replace")
    flag = (re.search(r"^flag\s+(\S+)", mq, re.M) or [None, "?"])[1]
    if flag == "FAIL":
        error(name, f"mesh FAIL: {(re.search(r'^flag_reasons\s+(.*)$', mq, re.M) or [None, ''])[1]}", result="not run")
        record(name, dict(height=height, var=var, status="FAILED", note="mesh FAIL"))
        return
    say(f"{name}: mesh {flag}; solving (simpleFoam, serial, 3000 iterations)")
    token = subprocess.Popen(["sleep", "86400"])
    (case / ".driver.pid").write_text(str(token.pid))
    watcher = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(case / ".driver.pid"),
                                "--interval", "60"], stdout=open(case / "watch.out", "w"), stderr=subprocess.STDOUT)
    rc = run(["openfoam", "./Allrun"], case, case / "run.out")
    if rc:
        error(name, "Allrun failed (see run.out, log.simpleFoam)")
        record(name, dict(height=height, var=var, status="FAILED", note="solver failed"))
    else:
        run([sys.executable, str(HERE / "mesh_quality_v2.py"), str(case), "--id", name, "--yplus"], ST, case / "mesh_quality.out")
        run([sys.executable, str(HERE / "check_case_v2.py"), str(case), "--id", name], ST, case / "checks.out")
        try:
            c = json.loads((case / "checks.json").read_text())
            c.update(height=height, var=var, mesh_flag=flag, wall_time_h=(time.time() - t0) / 3600)
            record(name, c)
            if c["fails"]:
                error(name, "checks failed: " + "; ".join(c["fails"]), result="kept, flagged")
            say(f"{name}: done, N_p {c['Np_total']:.4f} (lower {c['Np_lower']:.4f}, upper {c['Np_upper']:.4f}), "
                f"P_eps/P_shaft {c['P_ratio']:.3f}, M {c.get('M_streamfunction', float('nan')):.3f}, {c['status']}, {(time.time() - t0) / 3600:.2f} h")
        except Exception as e:                                   # noqa: BLE001
            error(name, f"checks failed to run: {e}")
            record(name, dict(height=height, var=var, status="FAILED", note=f"checks: {e}"))
    token.kill()
    try:
        watcher.wait(timeout=600)
    except subprocess.TimeoutExpired:
        watcher.kill()


# ------------------------------------------------------------------ report
Q = [("Np_lower", "N_p lower", "{:.4f}", "pct"), ("Np_upper", "N_p upper", "{:.4f}", "pct"), ("Np_total", "**N_p total**", "{:.4f}", "pct"),
     ("P_shaft_W", "P_shaft (mW)", "{:.3f}", "pct"), ("P_eps_W", "P_ε, tank-integrated dissipation (mW)", "{:.3f}", "pct"),
     ("P_ratio", "energy balance P_ε / P_shaft", "{:.3f}", "abs"), ("M_streamfunction", "stream-function M", "{:.3f}", "abs"),
     ("M_disc_v2", "disc index M_disc", "{:.3f}", "abs"),
     ("discharge_angle_lower_deg", "discharge angle lower (° from straight down)", "{:.1f}", "abs"),
     ("discharge_angle_upper_deg", "discharge angle upper (°)", "{:.1f}", "abs")]


def report():
    R = json.loads(RES.read_text()) if RES.exists() else {}
    L = ["# Steady MRF sensitivities: rotor-zone size, rotor position, turbulence model (2026-12-03)", "",
         "> Candidate th30_t1.5_w0.40 at 250 mL, 441 rpm, 37 °C water, steady MRF (simpleFoam, 3000 iterations). The 17/47 mm "
         "column pair is part of the **impeller-height sensitivity test**, not a geometry estimate; 24/54 mm results are "
         "conditional on those heights. Model results only; nothing is compared with measured data. PROVISIONAL.", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/sens_20261203.py --report`.", "",
         "**Changes** (each from its baseline, everything else identical):",
         "- **zones 1.5 D**: rotor-zone radius 16 → 19.5 mm. The axial extent is kept (13.26 mm, 2.0 blade heights of this 6.5 mm "
         "tall blade, ≥ 1.5 as asked); 5.5 mm clear of the baffles (inner edge r 25 mm), 5.0 mm beside the tube's vertical run, "
         "tube top 1.25 mm below the zone (tube rule unchanged). A taller zone (1.5 blade heights above and below the blades) is "
         "not possible: the tube would reach the floor and the boss would enter the lower zone.",
         "- **rotor +20° / +40°**: both impellers' blades turned about +z (counter-clockwise seen from above) relative to the "
         "baffles and the tube (frozen-rotor position; the blades repeat every 120°).",
         "- **k-ω SST**: on the baseline's own mesh; ω start = ε/(0.09 k) of the baseline start; ε for the energy balance = 0.09 k ω.", ""]
    for height, (bname, _) in BASES.items():
        b = json.loads((CAND / bname / "checks.json").read_text())
        cols = [(v, R.get(f"{bname}_{v}")) for v, _, _ in VARS]
        L += [f"## Impellers at {height}", "",
              "| quantity | baseline | " + " | ".join(lab for _, _, lab in VARS) + " |", "|---|---|" + "---|" * len(VARS)]
        for key, lab, f, kind in Q:
            cells = []
            for v, c in cols:
                if not c or c.get("status") == "FAILED" or key not in c:
                    cells.append("–" if not c else ("FAILED" if c.get("status") == "FAILED" else "n/a"))
                    continue
                x, x0 = c[key], b[key]
                dx = f"{(x / x0 - 1) * 100:+.1f} %" if kind == "pct" else (f"{x - x0:+.1f}°" if "angle" in key else f"{x - x0:+.3f}")
                cells.append(f"{f.format(x * (1e3 if key.endswith('_W') else 1))} ({dx})")
            L.append(f"| {lab} | {f.format(b[key] * (1e3 if key.endswith('_W') else 1))} | " + " | ".join(cells) + " |")
        st = lambda c: "–" if not c else (c.get("status", "?") + (f": {'; '.join(c.get('fails', []) + c.get('marks', []))}" if c.get("fails") or c.get("marks") else ""))  # noqa: E731
        L.append("| checks | " + st(b) + " | " + " | ".join(st(c) for _, c in cols) + " |")
        conv = lambda c: "–" if not c or "convergence_pct" not in c else ", ".join(f"{k} {v:.2f}" for k, v in c["convergence_pct"].items())  # noqa: E731
        L.append("| convergence: change over the last 20 % (%) | " + conv(b) + " | " + " | ".join(conv(c) for _, c in cols) + " |")
        L.append("| cells | " + str(b.get("cells", "")) + " | " + " | ".join(str(c.get("cells", "–")) if c else "–" for _, c in cols) + " |")
        L.append("")
    L += ["Changes in brackets: relative for N_p and powers, absolute for P_ε/P_shaft, M and the angles. Baseline values: the "
          "candidate steady runs' checks.json (24/54 mm: 2026-11-21; 17/47 mm: 2026-11-23). Per-case details: "
          "`cases/sensitivity/<case>/checks.json`, `results/sensitivities_20261203.json`."]
    MD.write_text("\n".join(L) + "\n")
    print(f"wrote {MD}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--prepare-only", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        return report()
    jobs = [(h, v) for v, _, _ in VARS for h in BASES]           # zones x2, sst x2, rot20 x2, rot40 x2 (longest first)
    if a.only:
        jobs = [(h, v) for h, v in jobs if f"{BASES[h][0]}_{v}" in a.only]
    say(f"start {len(jobs)} cases, {a.jobs} serial jobs side by side")
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        list(ex.map(lambda hv: one(*hv, prepare_only=a.prepare_only), jobs))
    say("batch finished")
    if not a.prepare_only:
        report()


if __name__ == "__main__":
    main()
