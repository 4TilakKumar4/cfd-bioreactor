#!/usr/bin/env python3
"""run_uncertainty_v3.py: numerical-uncertainty set for the v3 baseline (user 2026-12-04 night queue, item E).

Baseline geometry (heights 23.8/53.8 mm, the outline chosen by the power gate, pH probe), 200 mL, 300 rpm, steady MRF:
  mesh_coarse   background mesh / 1.25 in every direction (V3_MESH_SCALE 0.8; snappy levels unchanged)
  mesh_medium   = the speed-sweep case cases/sweep200/<outline>_probe_z23.8_300rpm (standard mesh), or built here if the
                  speed sweep does not run (power gate stopped C)
  mesh_fine     background mesh x 1.25 (V3_MESH_SCALE 1.25)
  zones         rotor zones enlarged towards 1.5 D (19.65 mm) as far as the probe clearance rule allows: the pH probe's inner
                edge is at r = 19.5 mm, so with the 1 mm rule + 0.25 mm design margin (as the sparge tube) the radius is 18.25 mm
                (1.39 D); axial extent unchanged
  sst           k-omega SST on the medium mesh (copy of mesh_medium; omega start = eps/(0.09 k); epsilon = 0.09 k omega for the
                monitors, as the 2026-12-03 sensitivity)
Serial, one job at a time, nice 10 ("fifth core"), alongside the main 4-core step (A, C or D). Governor: every 30 min the E
solver is paused (SIGSTOP) for 5 min and the main jobs' iteration rate with and without E is compared (sum of new 'Time ='
lines per minute in the main logs; only when the same main logs are running in both windows); if E slows them by more than
15 % it stays paused for 60 min, then it is tested again. The watcher skips its stale-log alert while CASE/.paused exists.
Checks as everywhere (mesh, convergence with an automatic fix attempt 1 = restart to 6000 iterations, energy, F_z, logs).
GCI (Celik et al. 2008) and the apparent order for total N_p from the three meshes; results/uncertainty_v3.md + .json.
Usage: python3 run_uncertainty_v3.py --outline ellipse|segment [--own-medium]
"""
import argparse
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import notify as NT  # noqa: E402

RUN = ST / "logs" / "run_log.md"
UD = ST / "cases" / "uncertainty"
OUTJ = ST / "results" / "uncertainty_v3.json"
OUTM = ST / "results" / "uncertainty_v3.md"
GOV = ST / "logs" / "governor_E.log"
MAIN_DIRS = ("v3_checks", "sweep200", "ami")
ZONE_R = 0.01825
COMMON = ["--fill-mL", "200", "--rpm", "300", "--probe", "--zimp", "0.0238", "0.0538"]


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  E uncertainty: {msg}"
    print(line, flush=True)
    with open(RUN, "a") as f:
        f.write(line + "\n")


def gov(msg):
    with open(GOV, "a") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")


def notify(title, msg, prio="low", tags=""):
    try:
        NT.notify(f"E: {title}", msg, prio, tags)
    except Exception:  # noqa: BLE001
        pass


def record(name, d):
    R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
    R.setdefault(name, {}).update(d)
    OUTJ.write_text(json.dumps(R, indent=1, default=str))


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def main_logs():
    """{path: number of 'Time =' lines} of the main step's solver logs written in the last 3 min."""
    out = {}
    for d in MAIN_DIRS:
        for lg in (ST / "cases" / d).glob("*/log.*Foam"):
            if lg.name.endswith(("simpleFoam", "pimpleFoam", "scalarTransportFoam")) and time.time() - lg.stat().st_mtime < 180:
                with open(lg, "rb") as f:
                    out[str(lg)] = f.read().count(b"\nTime = ")
    return out


def rate(window_s):
    a = main_logs()
    time.sleep(window_s)
    b = main_logs()
    keys = set(a) & set(b)
    return (sum(b[k] - a[k] for k in keys) / window_s * 60, keys) if keys else (None, keys)


class Governed:
    """Run a command (own process group, nice 10) and pause it when it slows the main jobs by > 15 %."""

    def __init__(self, cmd, cwd, log, case):
        self.case = case
        self.p = subprocess.Popen(["nice", "-n", "10", *cmd], cwd=cwd, stdout=open(log, "w"), stderr=subprocess.STDOUT,
                                  start_new_session=True)
        self.paused_s = 0.0

    def _sig(self, s):
        try:
            os.killpg(self.p.pid, s)
        except ProcessLookupError:
            pass

    def pause(self):
        (self.case / ".paused").write_text(datetime.now().isoformat())
        self._sig(signal.SIGSTOP)

    def resume(self):
        self._sig(signal.SIGCONT)
        (self.case / ".paused").unlink(missing_ok=True)

    def sleep(self, s):
        t = time.time()
        while time.time() - t < s and self.p.poll() is None:
            time.sleep(10)

    def wait(self):
        self.sleep(15 * 60)                                  # let both settle in
        while self.p.poll() is None:
            r_on, k_on = rate(300)
            if self.p.poll() is not None:
                break
            self.pause()
            r_off, k_off = rate(300)
            if r_on is None or r_off is None or k_on != k_off or r_off <= 0:
                self.resume()
                gov(f"{self.case.name}: no comparable main jobs (on {len(k_on)}, off {len(k_off)} logs); E runs")
                self.sleep(25 * 60)
                continue
            slow = 1 - r_on / r_off
            gov(f"{self.case.name}: main rate with E {r_on:.1f}, without {r_off:.1f} 'Time' lines/min -> slowdown {slow * 100:+.1f} %")
            if slow > 0.15:
                gov(f"{self.case.name}: > 15 %: E stays paused for 60 min")
                say(f"{self.case.name}: paused for 60 min (slows the main jobs by {slow * 100:.0f} % > 15 %)")
                t = time.time()
                time.sleep(3600)
                self.paused_s += time.time() - t + 300
                self.resume()
            else:
                self.paused_s += 300
                self.resume()
                self.sleep(25 * 60)
        self.resume()
        return self.p.returncode


def with_watcher(case, fn):
    token = subprocess.Popen(["sleep", "172800"])
    (case / ".driver.pid").write_text(str(token.pid))
    w = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(case / ".driver.pid"),
                          "--interval", "60"], stdout=open(case / "watch.out", "a"), stderr=subprocess.STDOUT)
    try:
        return fn()
    finally:
        token.kill()
        threading.Thread(target=lambda: w.wait(timeout=900), daemon=True).start()


def checks(case, name):
    run([sys.executable, str(HERE / "mesh_quality_v3.py"), str(case), "--id", name, "--yplus"], ST, case / "mesh_quality.out")
    run([sys.executable, str(HERE / "check_case_v3.py"), str(case), "--id", name], ST, case / "checks.out")
    ck = json.loads((case / "checks.json").read_text())
    try:
        subprocess.run([sys.executable, str(HERE / "surface_turb.py"), str(case)], cwd=ST, capture_output=True, timeout=1800)
        ck["surface"] = json.loads((case / "surface_turb.json").read_text())
    except Exception as e:  # noqa: BLE001
        ck["surface"] = {"error": repr(e)}
    return ck


def solve(case, name, cmd):
    t0 = time.time()
    g = [None]

    def go():
        g[0] = Governed(cmd, case, case / "run.out", case)
        return g[0].wait()
    rc = with_watcher(case, go)
    return rc, (time.time() - t0) / 3600, g[0].paused_s / 3600 if g[0] else 0.0


def prepare_sst(base, case):
    def ign(d, names):
        return [n for n in names if (re.fullmatch(r"[0-9.e+-]+", n) or n.startswith(("processor", "postProcessing", "log.", "checks.",
                "mixing", "mesh_quality", "run", ".watch", ".driver", "surface_turb")) or n.endswith(".out") or n == "case.foam")
                and n != "log.checkMesh"]
    shutil.copytree(base, case, ignore=ign)
    tp = case / "constant" / "turbulenceProperties"
    s = tp.read_text()
    assert "RASModel        kEpsilon;" in s, "turbulenceProperties: kEpsilon line not found"
    tp.write_text(s.replace("RASModel        kEpsilon;", "RASModel        kOmegaSST;      // uncertainty set E 2026-12-04 (was kEpsilon)"))
    e = (case / "0.orig" / "epsilon").read_text()
    k0 = float(re.search(r"internalField\s+uniform\s+(\S+);", (case / "0.orig" / "k").read_text()).group(1))
    e0s = re.search(r"internalField\s+uniform\s+(\S+);", e).group(1)
    om = (e.replace("object epsilon;", "object omega;").replace("[0 2 -3 0 0 0 0]", "[0 0 -1 0 0 0 0]")
          .replace("epsilonWallFunction", "omegaWallFunction")
          .replace(f"uniform {e0s};", f"uniform {float(e0s) / (0.09 * k0):.6g};   // = eps/(0.09 k) of the k-epsilon start"))
    (case / "0.orig" / "omega").write_text(om)
    (case / "0.orig" / "epsilon").unlink()
    cd = case / "system" / "controlDict"
    s = cd.read_text()
    i = s.index("functions\n{\n") + len("functions\n{\n")
    expr = """    epsilonFromOmega        // SST: epsilon = 0.09 k omega for the shared monitors and the energy balance
    {
        type exprField; libs (fieldFunctionObjects); field epsilon; expression "0.09*k*omega"; dimensions [0 2 -3 0 0 0 0];
        action new; autowrite true; store true; executeControl timeStep; writeControl writeTime;
    }
"""
    cd.write_text(s[:i] + expr + s[i:])
    fs = case / "system" / "fvSchemes"
    t = fs.read_text()
    if "div(phi,omega)" not in t:
        t = t.replace("div(phi,epsilon)", "div(phi,omega) $turbulence;\n    div(phi,epsilon)", 1) if "$turbulence" in t else t
        fs.write_text(t)
    info = json.loads((case / "case.json").read_text())
    info.update(label=f"E: k-omega SST on the mesh of {base.name}", turbulence="kOmegaSST", sst_from=str(base))
    (case / "case.json").write_text(json.dumps(info, indent=1, default=str))


def job(name, outline, extra=None, sst_base=None, wait_for=None, label=None):
    case = UD / name
    if (case / "checks.json").exists():
        say(f"{name}: done before, skipped")
        return json.loads((case / "checks.json").read_text())
    if shutil.disk_usage(str(ST)).free / 1e9 < 12:
        add_error(f"E_{name}", "not started: free disk < 12 GB", cause="disk", result="skipped")
        notify(f"{name} not started", "free disk < 12 GB", "high", "floppy_disk")
        return None
    if sst_base is not None:
        if case.exists():
            shutil.rmtree(case)
        prepare_sst(sst_base, case)
    else:
        if case.exists():
            shutil.rmtree(case)
        if run([sys.executable, str(HERE / "build_case_v3.py"), "--case", str(case), "--planform", outline, *COMMON, *(extra or []),
                "--label", label or f"E {name}: baseline, probe, 200 mL, 300 rpm"], ST, ST / "logs" / f"build_E_{name}.out"):
            add_error(f"E_{name}", "build failed (logs/build_E_<name>.out)")
            return None
        rc = run(["nice", "-n", "10", sys.executable, str(HERE / "mesh_v3.py"), str(case), "--passes", "4"], ST, case / "mesh_v3.out")
        if rc:
            add_error(f"E_{name}", f"meshing / volume failed (mesh_v3.py rc {rc})")
            notify(f"{name} FAILED", f"meshing failed (rc {rc})", "high", "x")
            return None
        run([sys.executable, str(HERE / "mesh_quality_v3.py"), str(case), "--id", f"E_{name}"], ST, case / "mesh_quality.out")
        mq = (case / "mesh_quality.out").read_text()
        flag = re.search(r"^flag\s+(\S+)", mq, re.M).group(1)
        if flag == "FAIL":
            add_error(f"E_{name}", "mesh FAIL: " + (re.search(r"^flag_reasons\s*(.*)$", mq, re.M) or [None, ""])[1], result="not run")
            notify(f"{name} FAILED", "mesh FAIL (see mesh_quality.out)", "high", "x")
            return None
    say(f"{name}: solving (nice 10, governed)")
    rc, wall, paused = solve(case, name, ["openfoam", "./Allrun"])
    if rc:
        add_error(f"E_{name}", f"Allrun failed (rc {rc})")
        notify(f"{name} FAILED", f"solver rc {rc}", "high", "x")
        return None
    ck = checks(case, f"E_{name}")
    if ck["status"].startswith("FAILED") and all(f.startswith("not converged") for f in ck.get("fails", [])):
        add_error(f"E_{name}", "; ".join(ck["fails"]), cause="slow convergence", fix="attempt 1: restart 3000 -> 6000",
                  result="running", counts="yes (attempt 1)", attempts=1)
        cdict = case / "system" / "controlDict"
        s = cdict.read_text()
        s = re.sub(r"^endTime\s+\d+;", "endTime         6000;", s, count=1, flags=re.M)
        s = re.sub(r"^startFrom\s+\w+;", "startFrom       latestTime;", s, count=1, flags=re.M)
        cdict.write_text(s)
        (case / "log.simpleFoam").rename(case / "log.simpleFoam.0-3000")
        (case / "log.postProcess").unlink(missing_ok=True)
        rc, w2, p2 = solve(case, name, ["openfoam", "-c", "simpleFoam > log.simpleFoam 2>&1 && postProcess -latestTime -func "
                                        "writeCellVolumes > log.postProcess 2>&1"])
        wall, paused = wall + w2, paused + p2
        ck = checks(case, f"E_{name}")
        add_error(f"E_{name}", f"after attempt 1: {ck['status']}", cause="slow convergence", fix="attempt 1 done", result=ck["status"],
                  counts="yes (attempt 1)", attempts=1, status="resolved" if not ck["status"].startswith("FAILED") else "open")
    ck.update(wall_time_h=wall, paused_h=paused)
    record(name, ck)
    notify(f"{name} done", f"N_p {ck['Np_total']:.3f} (lower {ck['Np_lower']:.3f}, upper {ck['Np_upper']:.3f}); {ck['status']}; "
           f"{ck.get('cells')} cells; {wall:.1f} h ({paused:.1f} h paused by the governor)", "low", "white_check_mark")
    say(f"{name}: {ck['status']}, N_p {ck['Np_total']:.4f}, {ck.get('cells')} cells, {wall:.2f} h")
    return ck


def gci(f1, f2, f3, N1, N2, N3):
    """Celik et al. (2008): 1 fine, 3 coarse. Returns dict (p, extrapolated value, GCI_fine, GCI_medium, ...)."""
    r21, r32 = (N1 / N2) ** (1 / 3), (N2 / N3) ** (1 / 3)
    e21, e32 = f2 - f1, f3 - f2
    out = dict(r21=r21, r32=r32, e21=e21, e32=e32)
    if e21 == 0 or e32 == 0:
        return dict(out, note="zero difference")
    s = math.copysign(1, e32 / e21)
    out["convergence"] = "oscillatory" if s < 0 else ("monotonic" if abs(e21) < abs(e32) else "divergent")
    p = 1.0
    for _ in range(200):
        q = math.log((r21**p - s) / (r32**p - s))
        p_new = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        if abs(p_new - p) < 1e-10:
            break
        p = p_new
    ext = (r21**p * f1 - f2) / (r21**p - 1)
    out.update(p=p, f_ext=ext, ea21_pct=abs((f1 - f2) / f1) * 100, eext21_pct=abs((ext - f1) / ext) * 100,
               GCI_fine_pct=1.25 * abs((f1 - f2) / f1) / (r21**p - 1) * 100,
               GCI_medium_pct=1.25 * abs((f2 - f3) / f2) / (r32**p - 1) * 100)
    return out


def report(outline):
    R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
    g = json.loads((ST / "results" / "power_gate.json").read_text()) if (ST / "results" / "power_gate.json").exists() else {}
    L = ["# Numerical uncertainty, geometry v3 baseline (item E, 2026-12-04 night queue)", "",
         f"> Baseline heights 23.8/53.8 mm, outline **{outline}**, pH probe, 200 mL, 300 rpm, steady MRF, water at 37 °C. Model "
         "results only. PROVISIONAL." + (f" **Power gate flag:** {g['flag']}" if g.get("flag") else ""), "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/run_uncertainty_v3.py` (results/uncertainty_v3.json).", "",
         "| case | what | cells | N_p lower | N_p upper | **N_p total** | vs medium | P_ε/P_shaft | ε near surface (m²/s³) | checks | wall (h) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    med = R.get("mesh_medium", {})
    what = {"mesh_coarse": "background mesh / 1.25", "mesh_medium": "standard mesh (= speed-sweep case)", "mesh_fine": "background mesh × 1.25",
            "zones": f"rotor zones r {ZONE_R * 1e3:.2f} mm (1.39 D; 1.5 D blocked by the probe clearance rule)", "sst": "k-ω SST, medium mesh"}
    for n in ("mesh_coarse", "mesh_medium", "mesh_fine", "zones", "sst"):
        c = R.get(n)
        if not c or "Np_total" not in c:
            L.append(f"| {n} | {what[n]} | – | – | – | – | – | – | – | {'not run / failed' if n in R or c is None else ''} | – |")
            continue
        d = (c["Np_total"] / med["Np_total"] - 1) * 100 if med.get("Np_total") else float("nan")
        L.append(f"| {n} | {what[n]} | {c.get('cells')} | {c['Np_lower']:.4f} | {c['Np_upper']:.4f} | **{c['Np_total']:.4f}** | "
                 f"{d:+.2f} % | {c['P_ratio']:.3f} | {c.get('surface', {}).get('eps_surf', float('nan')):.3g} | {c['status']} | "
                 f"{c.get('wall_time_h', float('nan')):.2f} |")
    if all(R.get(n, {}).get("Np_total") and R[n].get("cells") for n in ("mesh_coarse", "mesh_medium", "mesh_fine")):
        F, M, C = R["mesh_fine"], R["mesh_medium"], R["mesh_coarse"]
        o = gci(F["Np_total"], M["Np_total"], C["Np_total"], int(F["cells"]), int(M["cells"]), int(C["cells"]))
        R["gci"] = o
        OUTJ.write_text(json.dumps(R, indent=1, default=str))
        L += ["", "## Mesh study (total N_p; Celik et al. 2008, J. Fluids Eng. 130:078001)", "",
              "| quantity | value |", "|---|---|",
              f"| refinement ratios r21 / r32 (from cell counts) | {o['r21']:.3f} / {o['r32']:.3f} |",
              f"| convergence type | {o.get('convergence', o.get('note'))} |"]
        if o.get("convergence") == "divergent":
            L += [f"| fine vs medium | {100 * (F['Np_total'] / M['Np_total'] - 1):+.2f} % |",
                  f"| medium vs coarse | {100 * (M['Np_total'] / C['Np_total'] - 1):+.2f} % |",
                  "", "**Divergent: the change grows with refinement (fine vs medium larger than medium vs coarse), so the "
                  "meshes are not in the asymptotic range. No apparent order, extrapolation or GCI is quoted (Celik et al. 2008 "
                  "do not define them for this case).** Mesh uncertainty of the medium mesh: at least the fine-medium difference."]
        elif "p" in o:
            L += [f"| apparent order p | {o['p']:.2f} |", f"| extrapolated N_p | {o['f_ext']:.4f} |",
                  f"| GCI fine (fine mesh) | {o['GCI_fine_pct']:.2f} % |", f"| GCI medium (the production mesh, from coarse/medium) | "
                  f"{o['GCI_medium_pct']:.2f} % |", f"| approximate relative error fine/medium | {o['ea21_pct']:.2f} % |"]
        if o.get("convergence") == "oscillatory":
            L += ["", "With oscillatory convergence the GCI is only indicative."]
        L += ["", "The production mesh of every other run is the medium mesh."]
    OUTM.write_text("\n".join(L) + "\n")
    return OUTM


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--outline", required=True, choices=["ellipse", "segment"])
    ap.add_argument("--own-medium", action="store_true", help="build the medium mesh here (the speed sweep does not run)")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        print(report(a.outline))
        return
    UD.mkdir(parents=True, exist_ok=True)
    (ST / "logs" / "run_uncertainty_v3.pid").write_text(str(os.getpid()))
    notify("started", f"mesh study (coarse / medium / fine), enlarged zones, k-omega SST; outline {a.outline}; one serial job at a "
           f"time (nice 10), paused if it slows the main jobs by > 15 %. About 8-10 h.", "default", "hourglass")
    job("mesh_coarse", a.outline, ["--mesh-scale", "0.8"])
    job("zones", a.outline, ["--zone-r", str(ZONE_R)])
    if a.own_medium:
        job("mesh_medium", a.outline)
        medium = UD / "mesh_medium"
    else:
        medium = ST / "cases" / "sweep200" / f"{a.outline}_probe_z23.8_300rpm"
    job("mesh_fine", a.outline, ["--mesh-scale", "1.25"])
    say(f"waiting for the medium mesh case {medium.relative_to(ST)}")
    for _ in range(24 * 60):
        if (medium / "checks.json").exists():
            break
        time.sleep(60)
    if (medium / "checks.json").exists():
        ck = json.loads((medium / "checks.json").read_text())
        if (medium / "surface_turb.json").exists():
            ck["surface"] = json.loads((medium / "surface_turb.json").read_text())
        record("mesh_medium", dict(ck, source=str(medium.relative_to(ST))))
        job("sst", a.outline, sst_base=medium)
    else:
        add_error("E_sst", "medium case never finished (24 h); SST and the GCI skipped", result="skipped")
    out = report(a.outline)
    R = json.loads(OUTJ.read_text())
    gi = R.get("gci", {})
    notify("finished", f"GCI medium {gi.get('GCI_medium_pct', float('nan')):.1f} %, p {gi.get('p', float('nan')):.2f}; zones "
           f"{(R.get('zones', {}).get('Np_total', float('nan')) / R.get('mesh_medium', {}).get('Np_total', float('nan')) - 1) * 100:+.1f} %, "
           f"SST {(R.get('sst', {}).get('Np_total', float('nan')) / R.get('mesh_medium', {}).get('Np_total', float('nan')) - 1) * 100:+.1f} % "
           f"vs medium.\nresults/uncertainty_v3.md", "high", "tada")
    say(f"finished: {out}")


if __name__ == "__main__":
    main()
