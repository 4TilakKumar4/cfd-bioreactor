#!/usr/bin/env python3
"""run_sweep200.py: speed sweep at 200 mL (user 2026-12-04 night queue, item C).

150, 200, 300, 400, 500, 650 rpm x heights 23.8/53.8 and 17/47 mm x planforms ellipse / segment, all with the pH probe,
down-pumping, water at 37 C (24 steady cases, simpleFoam, 3000 iterations, purgeWrite 1), 4 serial jobs at a time. The
baseline-height 300 rpm case of the outline chosen by the power gate (results/power_gate.json) runs first (D and E start
from it). Same steps and checks as run_v3_checks.py (build_case_v3 -> mesh_v3 for 200 mL -> mesh_quality_v3 -> watcher ->
Allrun -> checks; automatic fix attempt 1 = restart to 6000 iterations when only the convergence check fails), then
scripts/surface_turb.py (near-surface epsilon and k: area-weighted mean over the cell layer under the free surface, and
1 mm depth profiles over the top 10 mm). Free disk is checked before each case (< 12 GB: case not started, logged).
Results: results/v3_sweep200.json and results/speed_sweep_200mL.csv. Usage: python3 run_sweep200.py [--jobs 4] [--only ...]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
from errlog import add_error  # noqa: E402
import notify as NT  # noqa: E402

RUN = ST / "logs" / "run_log.md"
JOBS = 4
MESH_SCALE = 1.0          # --mesh-scale (2026-12-05: C on mesh 1.41)
FIRST = None              # --first outline (default: results/power_gate.json)
OUT = ST / "results" / "v3_sweep200.json"
CSV = ST / "results" / "speed_sweep_200mL.csv"
CD = ST / "cases" / "sweep200"
RPMS = (300, 150, 200, 400, 500, 650)
DISK_MIN_GB = 12
LOCK = threading.Lock()
SIDE = False              # --side (2026-12-05, 350 rpm add-on on the fifth core): no batch status snapshot / watchdog / pid file
Z = {"z23.8": (0.0238, 0.0538), "z17": (0.017, 0.047)}


def cases():
    g = json.loads((ST / "results" / "power_gate.json").read_text()) if (ST / "results" / "power_gate.json").exists() else {}
    first = FIRST or g.get("chosen", "ellipse")
    L = []
    # --first OUTLINE (user 2026-12-05): only that outline (12 cases); the other outline's sweep is deferred.
    # Without --first (night queue 2026-12-04): both outlines, the gate's choice first.
    outlines = (first,) if FIRST else (first, "segment" if first == "ellipse" else "ellipse")
    for pf in outlines:
        for zk in ("z23.8", "z17"):
            for rpm in RPMS:
                L.append(dict(name=f"{pf}_probe_{zk}_{rpm}rpm", planform=pf, probe=True, zk=zk, pump="down", rpm=rpm, fill=200))
    L.sort(key=lambda c: (0 if (c["planform"] == first and c["zk"] == "z23.8" and c["rpm"] == 300) else 1))
    return L


def free_gb():
    import shutil as _sh
    return _sh.disk_usage(str(ST)).free / 1e9


def say(msg):
    with LOCK:
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  v3 checks: {msg}"
        print(line, flush=True)
        with open(RUN, "a") as f:
            f.write(line + "\n")


EST = {"steady": 65 * 60, "tracer": 45 * 60}       # first estimates (build test); replaced by measured means as cases finish
S = dict(total=0, done=[], failed=[], running={}, durations={"steady": [], "tracer": []}, order=[])


def notify(title, msg, prio="low", tags=""):
    """One event: ASCII title, UTF-8 message (several lines), priority low/default/high/urgent (scripts/notify.py)."""
    try:
        NT.notify(title, msg, prio, tags)
    except Exception as e:  # noqa: BLE001
        say(f"notify failed: {e!r}")


def est(kind):
    d = S["durations"][kind]
    return sum(d) / len(d) if d else EST[kind]


def eta():
    """Lower-bound finish time: remaining work (queued + rest of the running jobs) spread over the 4 slots, but never before
    the longest running job's expected end."""
    now = time.time()
    queued = [j for j in S["order"] if j not in S["done"] and j not in S["failed"] and j not in S["running"]]
    rest_run = [max(est(k) - (now - t0), 300) for j, (k, t0) in S["running"].items()]
    work = sum(est("tracer" if j.endswith("_tracer") else "steady") for j in queued) + sum(rest_run)
    t = now + max(work / max(JOBS, 1), max(rest_run, default=0))
    return datetime.fromtimestamp(t).strftime("%H:%M"), (t - now) / 3600


def progress():
    e, h = eta()
    return f"{len(S['done'])}/{S['total']} done" + (f", {len(S['failed'])} failed" if S["failed"] else "") + f"; all done ~{e} ({h:.1f} h)"


def push_status(state="running"):
    if SIDE:                              # the main line owns logs/status.json
        return
    with LOCK:
        e, h = eta()
        queued = [j for j in S["order"] if j not in S["done"] and j not in S["failed"] and j not in S["running"]]
        NT.set_status(state=state, batch="C: speed sweep 200 mL", total=S["total"], done=len(S["done"]),
                      failed=len(S["failed"]), running=sorted(S["running"]), next=", ".join(queued[:4]),
                      eta=f"{e} ({h:.1f} h from now; estimate per steady case {est('steady') / 60:.0f} min, tracer {est('tracer') / 60:.0f} min)",
                      expected_silence_s=1800, driver_pid=os.getpid(),
                      cases=[f"{j}: {'FAILED' if j in S['failed'] else 'done' if j in S['done'] else 'running' if j in S['running'] else 'queued'}"
                             for j in S["order"]])


def start_job(j, kind):
    with LOCK:
        S["running"][j] = (kind, time.time())
    push_status()


def end_job(j, ok):
    with LOCK:
        kind, t0 = S["running"].pop(j, ("steady", time.time()))
        (S["done"] if ok else S["failed"]).append(j)
        if ok:
            S["durations"][kind].append(time.time() - t0)
    push_status()


def heartbeat():
    """Refresh the snapshot every 10 min while some running case's newest log was written in the last 20 min: a hung batch
    (no log moving) stops refreshing it and the watchdog sends 'Runner silent' after 30 min."""
    while True:
        time.sleep(600)
        fresh = False
        for j in list(S["running"]):
            c = CD / j
            logs = list(c.glob("log.*")) + list(c.glob("mesh*.out"))
            if logs and time.time() - max(p.stat().st_mtime for p in logs) < 1200:
                fresh = True
        if fresh:
            push_status()


def short(c):
    return f"{c['rpm']} rpm, {c['planform']}, {'23.8/53.8' if c['zk'] == 'z23.8' else '17/47'} mm, 200 mL, probe"


CSV_COLS = ("case planform heights rpm mesh_scale Re status Np_lower Np_upper Np_total P_shaft_W P_eps_W P_ratio discharge_lower_deg iterations cells mesh_flag "
            "H_mm eps_surf k_surf eps_surf_vol k_surf_vol layer_h_mm eps_top10 k_top10 eps_tank "
            + " ".join(f"eps_d{d}mm k_d{d}mm" for d in range(10)) + " source").split()


def write_csv_row(name, c, ck):
    import csv
    sf = ck.get("surface", {})
    row = dict(case=name, planform=c["planform"], heights="23.8/53.8" if c["zk"] == "z23.8" else "17/47", rpm=c["rpm"],
               Re=round(c["rpm"] / 60 * 0.0262**2 / 6.96e-7), status=ck["status"], Np_lower=round(ck["Np_lower"], 4),
               Np_upper=round(ck["Np_upper"], 4), Np_total=round(ck["Np_total"], 4), P_ratio=round(ck["P_ratio"], 3), mesh_scale=MESH_SCALE,
               P_shaft_W=f"{ck.get('P_shaft_W', float('nan')):.5g}", P_eps_W=f"{ck.get('P_eps_W', float('nan')):.5g}",
               discharge_lower_deg=round(ck.get("discharge_angle_lower_deg") or float("nan"), 1), iterations=ck.get("iterations"),
               cells=ck.get("cells"), mesh_flag=ck.get("mesh_flag"), H_mm=round(sf.get("H_mm", float("nan")), 3),
               source=f"studies/2026-12_kla/cases/sweep200/{name} (check_case_v3.py, surface_turb.py)")
    for k in ("eps_surf", "k_surf", "eps_surf_vol", "k_surf_vol", "eps_top10", "k_top10", "eps_tank"):
        row[k] = f"{sf.get(k, float('nan')):.5g}"
    row["layer_h_mm"] = round(sf.get("layer_h_mm", float("nan")), 3)
    for p in sf.get("profile", []):
        d = int(p["depth_mm"])
        row[f"eps_d{d}mm"], row[f"k_d{d}mm"] = f"{p['eps']:.5g}", f"{p['k']:.5g}"
    with LOCK:
        rows = list(csv.DictReader(open(CSV))) if CSV.exists() else []
        rows = [r for r in rows if r["case"] != name] + [row]
        with open(CSV, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)


def record(name, d):
    with LOCK:
        R = json.loads(OUT.read_text()) if OUT.exists() else {}
        R.setdefault(name, {}).update(d)
        OUT.write_text(json.dumps(R, indent=1, default=str))


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def with_watcher(case, fn):
    token = subprocess.Popen(["sleep", "86400"])
    (case / ".driver.pid").write_text(str(token.pid))
    w = subprocess.Popen([sys.executable, "-u", str(HERE / "watch_run.py"), str(case), "--driver-pid", str(case / ".driver.pid"),
                          "--interval", "60"], stdout=open(case / "watch.out", "a"), stderr=subprocess.STDOUT)
    try:
        return fn()
    finally:
        token.kill()
        threading.Thread(target=lambda: (w.wait(timeout=900) if True else None), daemon=True).start()


def checks(case, name):
    run([sys.executable, str(HERE / "mesh_quality_v3.py"), str(case), "--id", name, "--yplus"], ST, case / "mesh_quality.out")
    run([sys.executable, str(HERE / "check_case_v3.py"), str(case), "--id", name], ST, case / "checks.out")
    return json.loads((case / "checks.json").read_text())


def steady(c, done):
    name, case = c["name"], CD / c["name"]
    t0 = time.time()
    start_job(name, "steady")
    ok = False
    try:
        dl = os.environ.get("V3_DEADLINE")
        if dl and datetime.now() > datetime.fromisoformat(dl):
            say(f"{name}: not started (past the deadline {dl})")
            record(name, dict(status="SKIPPED deadline", note=f"not started: past {dl}"))
            return name, "SKIPPED deadline"
        if free_gb() < DISK_MIN_GB:
            add_error(name, f"not started: free disk {free_gb():.1f} GB < {DISK_MIN_GB} GB", cause="disk", result="skipped")
            say(f"{name}: not started (free disk {free_gb():.1f} GB)")
            return name, "SKIPPED disk"
        if (case / "checks.json").exists():
            say(f"{name}: checks.json exists, skipped")
            ok = True
            return name, "exists"
        args = ["--case", str(case), "--planform", c["planform"], "--pump", c["pump"], "--zimp", *map(str, Z[c["zk"]]),
                "--label", f"v3 speed sweep {name}: 200 mL, {c['rpm']} rpm", "--fill-mL", str(c["fill"]), "--rpm", str(c["rpm"])] + \
               (["--probe"] if c["probe"] else []) + (["--mesh-scale", str(MESH_SCALE)] if MESH_SCALE != 1.0 else [])
        if run([sys.executable, str(HERE / "build_case_v3.py"), *args], ST, ST / "logs" / f"build_{name}.out"):
            add_error(name, "build failed (see logs/build_<case>.out)")
            record(name, dict(status="FAILED", note="build"))
            return name, "FAILED build"
        rc = run([sys.executable, str(HERE / "mesh_v3.py"), str(case), "--passes", "4"], ST, case / "mesh_v3.out")
        mo = (case / "mesh_v3.out").read_text().strip().splitlines()
        say(f"{name}: {mo[-1] if mo else '?'} (rc {rc})")
        if rc:
            add_error(name, f"meshing / volume failed (mesh_v3.py rc {rc})")
            record(name, dict(status="FAILED", note=f"mesh rc {rc}"))
            return name, "FAILED mesh"
        run([sys.executable, str(HERE / "mesh_quality_v3.py"), str(case), "--id", name], ST, case / "mesh_quality.out")
        mq = (case / "mesh_quality.out").read_text()
        flag = re.search(r"^flag\s+(\S+)", mq, re.M).group(1)
        reasons = (re.search(r"^flag_reasons\s*(.*)$", mq, re.M) or [None, ""])[1]
        cells = re.search(r"^cells\s+(\S+)", mq, re.M)
        say(f"{name}: mesh {flag} {reasons} ({cells.group(1) if cells else '?'} cells)")
        if flag == "FAIL":
            add_error(name, f"mesh FAIL: {reasons}", result="not run")
            record(name, dict(status="FAILED", note=f"mesh FAIL {reasons}"))
            return name, "FAILED mesh"
        say(f"{name}: solving (3000 iterations)")
        rc = with_watcher(case, lambda: run(["openfoam", "./Allrun"], case, case / "run.out"))
        if rc:
            add_error(name, f"Allrun failed (rc {rc}; see log.simpleFoam)")
            record(name, dict(status="FAILED", note=f"solver rc {rc}"))
            return name, "FAILED solver"
        ck = checks(case, name)
        conv_only = ck["status"].startswith("FAILED") and all(f.startswith("not converged") for f in ck.get("fails", []))
        if conv_only:
            add_error(name, "; ".join(ck["fails"]), cause="slow convergence", fix="attempt 1: restart 3000 -> 6000 iterations",
                      result="running", counts="yes (attempt 1)", attempts=1)
            cdict = case / "system" / "controlDict"
            s = cdict.read_text()
            s = re.sub(r"^endTime\s+\d+;", "endTime         6000;", s, count=1, flags=re.M)
            s = re.sub(r"^startFrom\s+\w+;", "startFrom       latestTime;", s, count=1, flags=re.M)
            cdict.write_text(s)
            (case / "log.simpleFoam").rename(case / "log.simpleFoam.0-3000")
            (case / "log.postProcess").unlink(missing_ok=True)
            say(f"{name}: not converged at 3000 ({'; '.join(ck['fails'])}); fix attempt 1: restart to 6000")
            notify(f"Restart (fix 1): {short(c)}", f"Not converged at 3000 iterations: {'; '.join(ck['fails'])}.\nRestarting to 6000 "
                   f"(about 1 h more).", "default", "warning")
            rc = with_watcher(case, lambda: run(["openfoam", "-c", "simpleFoam > log.simpleFoam 2>&1 && postProcess -latestTime "
                                                 "-func writeCellVolumes > log.postProcess 2>&1"], case, case / "run2.out"))
            ck = checks(case, name)
            add_error(name, f"after attempt 1: {ck['status']}" + (f" ({'; '.join(ck.get('fails', []))})" if ck.get("fails") else ""),
                      cause="slow convergence", fix="attempt 1 done", result=ck["status"], counts="yes (attempt 1)", attempts=1,
                      status="resolved" if not ck["status"].startswith("FAILED") else "open")
        ck["wall_time_h"] = (time.time() - t0) / 3600
        ck.update(planform=c["planform"], probe=c["probe"], pump=c["pump"], heights=c["zk"], rpm_set=c["rpm"])
        try:
            subprocess.run([sys.executable, str(HERE / "surface_turb.py"), str(case)], cwd=ST, capture_output=True, timeout=1800)
            ck["surface"] = json.loads((case / "surface_turb.json").read_text())
        except Exception as e:  # noqa: BLE001
            ck["surface"] = {"error": repr(e)}
            add_error(name, f"surface_turb.py failed: {e!r}", result="N_p kept; surface values missing")
        write_csv_row(name, c, ck)
        record(name, ck)
        msg = (f"{name}: {ck['status']}, N_p {ck['Np_total']:.3f} (lower {ck['Np_lower']:.3f}, upper {ck['Np_upper']:.3f}), "
               f"P_eps/P_shaft {ck['P_ratio']:.2f}, discharge lower {ck.get('discharge_angle_lower_deg', float('nan')):.0f} deg, "
               f"{ck['wall_time_h']:.2f} h")
        say(msg)
        tgt = 2.12                         # paper, with probe and line, 250 mL (reference only at 200 mL)
        failed = ck["status"].startswith("FAILED")
        ok = not failed
        end_job(name, ok)
        k = len(S["done"]) + len(S["failed"])
        notify(f"{'Case FAILED' if failed else 'Case done'} ({k}/{S['total']}): {short(c)}",
               f"N_p {ck['Np_total']:.2f} (paper 2.12 at 250 mL: {(ck['Np_total'] / tgt - 1) * 100:+.0f} %)\n"
               f"near-surface eps {ck.get('surface', {}).get('eps_surf', float('nan')):.2e} m2/s3, k {ck.get('surface', {}).get('k_surf', float('nan')):.2e} m2/s2\n"
               f"lower {ck['Np_lower']:.2f} | upper {ck['Np_upper']:.2f} | P_eps/P_shaft {ck['P_ratio']:.2f} | "
               f"discharge {ck.get('discharge_angle_lower_deg', float('nan')):.0f} deg\n"
               + (f"checks FAILED: {'; '.join(ck.get('fails', []))}\n" if failed else f"checks {ck['status']}, {ck['wall_time_h'] * 60:.0f} min\n")
               + f"Batch: {progress()}", "high" if failed else "low", "x" if failed else "white_check_mark")
        if failed:
            add_error(name, "checks failed: " + "; ".join(ck.get("fails", [])), result="FAILED (reported)")
        return name, ck["status"]
    except Exception as e:  # noqa: BLE001
        add_error(name, f"driver exception: {e!r}")
        say(f"{name}: driver exception {e!r}")
        notify(f"Driver error: {short(c)}", f"{e!r}\nThe batch continues with the other cases.", "high", "x")
        return name, f"exception {e!r}"
    finally:
        if name in S["running"]:          # every exit that did not go through the result message above
            end_job(name, ok)
            if not ok:
                last = (RUN.read_text().strip().splitlines() or [""])[-1].split("v3 checks: ")[-1]
                notify(f"Case FAILED: {short(c)}", f"{last}\nDetails in logs/error_log.md. The batch continues.\nBatch: {progress()}",
                       "high", "x")
        done[name].set()


def tracer(name, done):
    done[name].wait()
    case = CD / name
    j = name + "_tracer"
    start_job(j, "tracer")
    ok = False
    try:
        if not (case / "checks.json").exists():
            say(f"{name}: no steady result, tracer skipped")
            return name + "_tracer", "SKIPPED"
        tr = case.parent / (name + "_tracer")
        run([sys.executable, str(HERE / "mixing_v3.py"), "setup", str(case), "--tend", "15"], ST, case / "mixing_setup.out")
        say(f"{name}: frozen-flow tracer (feed r 25 mm, 3 mm below the surface; 15 s)")
        rc = with_watcher(tr, lambda: run([sys.executable, str(HERE / "mixing_v3.py"), "run", str(case)], ST, case / "mixing_run.out"))
        if rc:
            add_error(name + "_tracer", f"tracer run failed (rc {rc})")
            notify(f"Tracer FAILED: {name}", f"scalarTransportFoam rc {rc}.\nBatch: {progress()}", "high", "x")
            return name + "_tracer", "FAILED"
        run([sys.executable, str(HERE / "mixing_v3.py"), "analyse", str(case)], ST, case / "mixing.out")
        js = json.loads((tr / "tracer.json").read_text())
        record(name, dict(tracer=js.get("results"), tracer_plane=js.get("plane"), tracer_N=js.get("N")))
        r = js["results"]["C07"]
        p = 57.6 if "_probe_" in name else 37.8
        msg = (f"{name} tracer: N t_m (paper criterion) {r['N_t_m_paper']:.1f}, N theta95 CoV {r['N_theta95_volume_CoV']:.1f} "
               f"(Sc_t 0.7; paper {p})")
        say(msg)
        ok = True
        end_job(j, True)
        notify(f"Mixing done: {name.replace('_z23.8_down', '')}",
               f"N·t_m {r['N_t_m_paper']:.1f} vs paper {p} ({(r['N_t_m_paper'] / p - 1) * 100:+.0f} %), frozen flow, Sc_t 0.7\n"
               f"whole-volume CoV: N·θ95 {r['N_theta95_volume_CoV']:.1f}\nBatch: {progress()}", "low", "white_check_mark")
        return name + "_tracer", "OK"
    except Exception as e:  # noqa: BLE001
        add_error(name + "_tracer", f"driver exception: {e!r}")
        notify(f"Driver error: {j}", f"{e!r}", "high", "x")
        return name + "_tracer", f"exception {e!r}"
    finally:
        if j in S["running"]:
            end_job(j, ok)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--no-tracer", action="store_true")
    ap.add_argument("--mesh-scale", type=float, default=1.0)
    ap.add_argument("--first", choices=["ellipse", "segment"], help="run only this outline (12 cases), its baseline 300 rpm case first")
    ap.add_argument("--rpms", type=int, nargs="+", help="speeds to run instead of the sweep's (e.g. 350: add-on cases)")
    ap.add_argument("--side", action="store_true", help="side run next to the main line: no status snapshot, watchdog or pid file")
    a = ap.parse_args()
    global MESH_SCALE, FIRST, RPMS, SIDE
    MESH_SCALE, FIRST, SIDE = a.mesh_scale, a.first, a.side
    if a.rpms:
        RPMS = tuple(a.rpms)
    CD.mkdir(parents=True, exist_ok=True)
    (ST / "logs" / ("run_sweep200_side.pid" if SIDE else "run_sweep200.pid")).write_text(str(__import__("os").getpid()))
    L = [c for c in cases() if not a.only or c["name"] in a.only]
    done = {c["name"]: threading.Event() for c in L}
    trc = []
    global JOBS
    JOBS = a.jobs
    S["order"] = [c["name"] for c in L] + [n + "_tracer" for n in trc]
    S["total"] = len(S["order"])
    say(f"start: {len(L)} steady cases + {len(trc)} tracers, {a.jobs} jobs at a time")
    push_status()
    if not SIDE:   # one watchdog per batch (it exits 10 min after the state leaves 'running')
        subprocess.Popen([sys.executable, str(HERE / "watchdog.py")], stdout=open(ST / "logs" / "watchdog.out", "a"),
                         stderr=subprocess.STDOUT, start_new_session=True)
    threading.Thread(target=heartbeat, daemon=True).start()
    tag = f"Add-on {'/'.join(map(str, RPMS))} rpm" if SIDE else "Step C"
    notify(f"{tag} started: speed sweep 200 mL ({len(L)} cases)",
           f"{len(L)} steady cases (150-650 rpm x 2 heights x 2 outlines, probe on), {a.jobs} at a time.\n"
           f"Estimated finish ~{eta()[0]} ({eta()[1]:.1f} h).\nQuiet updates per case; loud only for failures and the end.",
           "default", "hourglass")
    try:
        with ThreadPoolExecutor(a.jobs) as ex:
            fs = [ex.submit(steady, c, done) for c in L] + [ex.submit(tracer, n, done) for n in trc]
            res = [f.result() for f in fs]
    except BaseException as e:
        push_status("aborted")
        notify(f"{tag} ABORTED: speed sweep", f"{e!r}", "urgent", "rotating_light")
        raise
    say("all done: " + "; ".join(f"{n} {s}" for n, s in res))
    R_ = json.loads(OUT.read_text()) if OUT.exists() else {}
    base = sorted((c["rpm_set"], c["Np_total"]) for n, c in R_.items() if "Np_total" in c and "z23.8" in n and n.startswith(cases()[0]["planform"]))
    push_status("finished")
    notify(f"{tag} finished: speed sweep ({len(S['done'])} ok, {len(S['failed'])} failed)",
           f"baseline heights, {cases()[0]['planform']}: " + ", ".join(f"{r} rpm N_p {n:.2f}" for r, n in base)
           + "\nresults/speed_sweep_200mL.csv", "high", "tada")


if __name__ == "__main__":
    main()
