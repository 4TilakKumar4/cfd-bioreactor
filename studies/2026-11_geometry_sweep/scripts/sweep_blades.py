#!/usr/bin/env python3
"""Blade sweep driver (GEOMETRY_SWEEP.md 3.2): 4 x 3 x 3 = 36 steady single-phase cases on the B2 hardware with
elephant-ear blades, run as --jobs serial jobs side by side (default 4).

Per case (cases/sweep/<id>, id = th<theta>_t<t mm>_w<w>):
  build    scripts/build_case_v2.py --blades ear --theta --t --w (from config/geometry_v2.yaml levels)
  mesh     scripts/mesh_v2.py (free surface for 200 mL +-0.1 %; re-meshes from scratch on every pass and every rerun)
           -> scripts/mesh_quality_v2.py -> results/mesh_quality.csv; FAIL -> not run (logged)
  solve    openfoam ./Allrun (simpleFoam, serial); mesh_quality_v2.py --yplus; check_case_v2.py -> checks.json
  record   one row in results/blade_sweep.csv (replaced on rerun)
  tidy     keeps the final iteration's fields, 0/, constant/ and postProcessing/ (monitors); purgeWrite 1 already
           keeps only the last write; processor* are never made (serial)
Errors: every failure is added to logs/error_log.md by scripts/errlog.py (row at the end of table (a), status open;
counters table (b) updated in the same write)
and the case is marked FAILED in the CSV; fixes are applied by hand (at most two per case) and the case rerun with
--only. If the same error class hits >= 3 cases the driver stops scheduling new cases (systematic).
Usage: python3 sweep_blades.py [--jobs 4] [--only ID ...] [--first N] [--extra TH:TMM:W ...] [--dry-run]
"""
import argparse
import csv
import json
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v2 as G  # noqa: E402

ST = G.STUDY
SW = ST / "cases" / "sweep"
CSV = ST / "results" / "blade_sweep.csv"
ERR = ST / "logs" / "error_log.md"
RUN = ST / "logs" / "run_log.md"
COLS = ("id theta t_mm w height_mm r_out_mm H_mm V_liquid_mL cells mesh_flag Np_lower Np_upper Np_total P_shaft_mW P_eps_mW P_ratio M_streamfunction "
        "M_disc_v2 disch_lower_deg disch_upper_deg Np_shaft wall_time_h iterations converged checks_status notes").split()
LOCK = threading.Lock()
DEADLINE = None       # datetime: no new case starts after it (user: nothing new after 09:30)
R_OUT = None          # sparge outlet radius (m) for all sweep cases; None = config (8 mm, B2 hardware)
ERRCOUNT = {}
ZIMP = None           # impeller centres (m) for --zimp (17/47 mm sweep, user 2026-12-03); None = config 24/54 mm
WATCH = False         # --watch: a watcher with phone alerts on every case (user 2026-12-03)
STOP = threading.Event()


def cid(th, t, w):
    return f"th{th:g}_t{t*1e3:g}_w{w:.2f}"


def say(msg):
    with LOCK:
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
        print(line, flush=True)
        with open(RUN, "a") as f:
            f.write(line + "\n")


def error(case_id, err, cls):
    from errlog import add_error            # row at the end of table (a) + counters (b), same write (never below (b)/(c))
    with LOCK:
        add_error(case_id, err)
        ERRCOUNT[cls] = ERRCOUNT.get(cls, 0) + 1
        if ERRCOUNT[cls] >= 3:
            STOP.set()
    say(f"{case_id}: ERROR {err}" + (" -- same error class in >= 3 cases: STOPPING the sweep (systematic?)" if STOP.is_set() else ""))


def write_row(row):
    with LOCK:
        old = list(csv.DictReader(open(CSV))) if CSV.exists() else []
        for r in old:
            r["height_mm"] = r.get("height_mm") or "24"          # rows from before the column (all 24/54 mm)
        old = [r for r in old if r["id"] != row["id"]] + [row]
        old.sort(key=lambda r: (-float(r["height_mm"] or 24), float(r["t_mm"]), float(r["w"]), float(r["theta"])))
        with open(CSV, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows([{k: r.get(k, "") for k in COLS} for r in old])


def run(cmd, cwd, log):
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT).returncode


def ztag():
    return f"z{ZIMP[0]*1e3:g}_{ZIMP[1]*1e3:g}" if ZIMP else ""


def one(th, t, w):
    i = cid(th, t, w) + (f"_{ztag()}" if ZIMP else "")       # CSV / mesh_quality id; the folder name stays cid
    case = (ST / "cases" / f"sweep_{ztag()}" if ZIMP else SW) / cid(th, t, w)
    row = dict(id=i, theta=th, t_mm=t * 1e3, w=w, height_mm=f"{ZIMP[0]*1e3:g}" if ZIMP else "24")
    t0 = time.time()
    if STOP.is_set():
        return i, "not started (sweep stopped)"
    if DEADLINE and datetime.now() > DEADLINE:
        say(f"{i}: not started (after the {DEADLINE:%H:%M} start deadline)")
        write_row({**row, "checks_status": "SKIPPED", "notes": f"not started: after the {DEADLINE:%H:%M} deadline"})
        return i, "skipped (deadline)"
    say(f"{i}: build + mesh")
    r = subprocess.run([sys.executable, str(ST / "scripts" / "build_case_v2.py"), "--case", str(case), "--blades", "ear",
                        "--theta", str(th), "--t", str(t), "--w", str(w), "--label", f"sweep {i}"]
                       + (["--r-out", str(R_OUT)] if R_OUT is not None else [])
                       + (["--zimp", repr(ZIMP[0]), repr(ZIMP[1])] if ZIMP else []), capture_output=True, text=True)
    if r.returncode:
        error(i, f"build failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}", "build")
        write_row({**row, "checks_status": "FAILED", "notes": "build failed"})
        return i, "build failed"
    # mesh_v2.py: free surface set for 200 mL +-0.1 %, every pass re-meshes from scratch (logs and old mesh cleared)
    rc = run([sys.executable, str(ST / "scripts" / "mesh_v2.py"), str(case)], ST, case / "mesh_v2.out")
    if rc:
        txt = (case / "mesh_v2.out").read_text(errors="replace").strip().splitlines()
        snap = case / "log.snappyHexMesh"
        fatal = next((l for l in snap.read_text(errors="replace").splitlines() if "FATAL" in l), "") if snap.exists() else ""
        what = "meshing failed" if rc == 1 else "liquid volume not within 0.1 % after 3 passes"
        error(i, f"{what}: {fatal or (txt[-1] if txt else '')}", ("mesh:" + re.sub(r"\d+", "#", fatal)[:60]) if rc == 1 else "volume")
        write_row({**row, "checks_status": "FAILED", "notes": what})
        return i, what
    info = json.loads((case / "case.json").read_text())
    row.update(r_out_mm=round(float(info.get("r_out") or 0) * 1e3, 2), H_mm=round(info["derived"]["H"] * 1e3, 3),
               V_liquid_mL=round(info["derived"].get("V_liquid_mL", float("nan")), 4))
    r = run([sys.executable, str(ST / "scripts" / "mesh_quality_v2.py"), str(case), "--id", i], ST, case / "mesh_quality.out")
    mq = (case / "mesh_quality.out").read_text(errors="replace")
    flag = (re.search(r"^flag\s+(\S+)", mq, re.M) or [None, "?"])[1]
    row["cells"] = (re.search(r"^cells\s+(\S+)", mq, re.M) or [None, ""])[1]
    row["mesh_flag"] = flag
    if r or flag == "FAIL":
        reason = (re.search(r"^flag_reasons\s+(.*)$", mq, re.M) or [None, "mesh_quality_v2 failed"])[1]
        error(i, f"mesh check {flag}: {reason}", "meshFAIL:" + re.sub(r"[\d.+-]+", "#", reason)[:60])
        write_row({**row, "checks_status": "FAILED", "notes": f"mesh {flag}: {reason}"})
        return i, "mesh FAIL"
    say(f"{i}: mesh {flag} ({row['cells']} cells); solving")
    token = watcher = None
    if WATCH:                                              # driver token: the watcher's "finished" alert comes after the checks
        token = subprocess.Popen(["sleep", "86400"])
        (case / ".driver.pid").write_text(str(token.pid))
        watcher = subprocess.Popen([sys.executable, "-u", str(ST / "scripts" / "watch_run.py"), str(case), "--driver-pid",
                                    str(case / ".driver.pid"), "--interval", "60"], stdout=open(case / "watch.out", "w"),
                                   stderr=subprocess.STDOUT)

    def stop_watch():
        if token:
            token.kill()
            try:
                watcher.wait(timeout=600)
            except subprocess.TimeoutExpired:
                watcher.kill()
    if run(["openfoam", "./Allrun"], case, case / "run.out"):
        error(i, "Allrun failed (see run.out, log.simpleFoam)", "solve")
        write_row({**row, "checks_status": "FAILED", "notes": "solver failed"})
        stop_watch()
        return i, "solve failed"
    run([sys.executable, str(ST / "scripts" / "mesh_quality_v2.py"), str(case), "--id", i, "--yplus"], ST, case / "mesh_quality.out")
    run([sys.executable, str(ST / "scripts" / "check_case_v2.py"), str(case), "--id", i], ST, case / "checks.out")
    threading.Thread(target=stop_watch, daemon=True).start()
    c = json.loads((case / "checks.json").read_text())
    conv_ok = all(v < 0.5 for v in c["convergence_pct"].values())
    row.update(Np_lower=round(c["Np_lower"], 5), Np_upper=round(c["Np_upper"], 5), Np_total=round(c["Np_total"], 5),
               P_shaft_mW=round(c["P_shaft_W"] * 1e3, 5), P_eps_mW=round(c["P_eps_W"] * 1e3, 5), P_ratio=round(c["P_ratio"], 4),
               M_streamfunction=round(c.get("M_streamfunction", float("nan")), 4), M_disc_v2=round(c.get("M_disc_v2", float("nan")), 4),
               disch_lower_deg=round(c.get("discharge_angle_lower_deg", float("nan")), 1),
               disch_upper_deg=round(c.get("discharge_angle_upper_deg", float("nan")), 1),
               Np_shaft=round(c.get("Np_shaft", float("nan")), 5), wall_time_h=round((time.time() - t0) / 3600, 3),
               iterations=c["iterations"], converged="yes" if conv_ok else "no", checks_status=c["status"],
               notes="; ".join(c["fails"] + c["marks"]))
    write_row(row)
    if c["fails"]:
        error(i, "checks failed: " + "; ".join(c["fails"]), "checks:" + re.sub(r"[\d.+-]+", "#", c["fails"][0])[:50])
    say(f"{i}: done, N_p {row['Np_total']}, P_eps/P_shaft {row['P_ratio']}, M {row['M_streamfunction']}, {c['status']}, "
        f"{row['wall_time_h']:.2f} h")
    return i, c["status"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--first", type=int)
    ap.add_argument("--skip", type=int, help="skip the first N cases of the standard order")
    ap.add_argument("--r-out", type=float, help="sparge outlet radius for all cases, m (default: config, 8 mm)")
    ap.add_argument("--deadline", help="HH:MM (next occurrence): no new case starts after it")
    ap.add_argument("--extra", nargs="*", metavar="TH:TMM:W",
                    help="run these (theta deg, t mm, w/D) instead of the configured levels, e.g. 45:1.2:0.15 "
                         "(extension cases requested by the user; the config levels stay unchanged)")
    ap.add_argument("--zimp", nargs=2, type=float, metavar=("ZL", "ZU"),
                    help="impeller centres, m (17/47 mm sweep: 0.017 0.047): folder cases/sweep_z17_47, ids <id>_z17_47, height_mm 17")
    ap.add_argument("--watch", action="store_true", help="watcher with phone alerts on every case")
    ap.add_argument("--add", nargs="*", metavar="TH:TMM:W", help="like --extra, but appended to the configured levels")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    lev = G.CFG["blades_ear"]
    combos = [(th, t, w) for t in lev["t"]["levels"] for w in lev["w_over_D"]["levels"] for th in lev["theta_deg"]["levels"]]
    if a.extra:
        combos = [(float(x.split(":")[0]), float(x.split(":")[1]) * 1e-3, float(x.split(":")[2])) for x in a.extra]
    if a.add:                                            # appended to the configured levels (one batch: 36 + 3)
        combos += [(float(x.split(":")[0]), float(x.split(":")[1]) * 1e-3, float(x.split(":")[2])) for x in a.add]
    if a.only:
        combos = [c for c in combos if cid(*c) in a.only]
    if a.skip:
        combos = combos[a.skip:]
    if a.first:
        combos = combos[:a.first]
    global R_OUT, DEADLINE, ZIMP, WATCH
    R_OUT = a.r_out
    ZIMP = a.zimp
    WATCH = a.watch
    if a.deadline:
        from datetime import timedelta
        hh, mm = map(int, a.deadline.split(":"))
        now = datetime.now()
        DEADLINE = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if DEADLINE < now - timedelta(hours=12):
            DEADLINE += timedelta(days=1)
    print(f"{len(combos)} cases, {a.jobs} jobs:", ", ".join(cid(*c) for c in combos))
    if a.dry_run:
        return
    (ST / "cases" / f"sweep_{ztag()}" if ZIMP else SW).mkdir(parents=True, exist_ok=True)
    say(f"sweep: start {len(combos)} cases{' at impeller heights ' + ztag() if ZIMP else ''}, {a.jobs} serial jobs side by side, sparge outlet r = "
        f"{(a.r_out if a.r_out is not None else G.v('sparge_tube.r_out')) * 1e3:.0f} mm")
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = [ex.submit(one, *c) for c in combos]
        for f in as_completed(futs):
            i, st = f.result()
    say("sweep: finished" + (" (STOPPED: systematic error)" if STOP.is_set() else ""))
    sys.exit(3 if STOP.is_set() else 0)


if __name__ == "__main__":
    main()
