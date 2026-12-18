#!/usr/bin/env python3
"""sst_attempt2.py: fix attempt 2 (the last) for E_sst_m141 (user 2026-12-09).

Continue cases/uncertainty/sst_m141 from 6000 with more under-relaxation (U 0.7 -> 0.5, k/omega 0.7 -> 0.5; SIMPLEC unchanged)
for up to 4000 more iterations (endTime 10000), with a run-length cap of 2 h of solver wall time: if the cap is reached the
run is stopped with `stopAt writeNow` (a duration cap the user set, not a clock cutoff). Watcher + phone alerts as usual.
Then: N_p per impeller and total, mean eps and P_eps/P_shaft as the MEAN over the last 2000 iterations, with the
oscillation amplitude (min to max over the same window) as the uncertainty. Marked "indicative (steady SST does not
converge to 0.5%; averaged)" whatever the outcome. No further attempts.
Outputs: results/uncertainty_v3_m141.json (key sst_m141_attempt2), a section appended to results/uncertainty_v3.md,
logs/error_log.md (attempt 2), STATUS.md note, phone alert.
Usage: python3 sst_attempt2.py [--analyse-only]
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
from errlog import add_error  # noqa: E402
import notify as NT  # noqa: E402
import run_uncertainty_v3 as U  # noqa: E402  (with_watcher, checks)

CASE = ST / "cases" / "uncertainty" / "sst_m141"
OUTJ = ST / "results" / "uncertainty_v3_m141.json"
OUTM = ST / "results" / "uncertainty_v3.md"
RUN = ST / "logs" / "run_log.md"
START, END, CAP_H, WIN = 6000, 10000, 2.0, 2000
RELAX_U, RELAX_OTHER = 0.5, 0.5
MARK = "indicative (steady SST does not converge to 0.5%; averaged)"


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  SST attempt 2: {msg}"
    print(line, flush=True)
    with open(RUN, "a") as f:
        f.write(line + "\n")


def status_note(msg):
    p = ST / "STATUS.md"
    t = p.read_text()
    now = f"{datetime.now():%Y-%m-%d %H:%M}"
    t = re.sub(r"^_Updated .*_$", f"_Updated {now}_", t, count=1, flags=re.M)
    lines = t.split("\n")
    # newest note first, under the first "- 20" note line
    i = next(k for k, l in enumerate(lines) if re.match(r"^- 20\d\d-", l))
    lines.insert(i, f"- {now} {msg}")
    p.write_text("\n".join(lines))


def notify(title, msg, prio="low", tags=""):
    try:
        NT.notify(title, msg, prio, tags)
    except Exception:  # noqa: BLE001
        pass


def prepare():
    fv = CASE / "system" / "fvSolution"
    if not (CASE / "system" / "fvSolution.attempt1").exists():
        shutil.copy(fv, CASE / "system" / "fvSolution.attempt1")
    s = fv.read_text()
    s = re.sub(r"^(\s*U\s+)0\.7;.*$", rf"\g<1>{RELAX_U};    // attempt 2 (2026-12-09): was 0.7", s, count=1, flags=re.M)
    s = re.sub(r'^(\s*"\.\*"\s+)0\.7;.*$', rf"\g<1>{RELAX_OTHER};    // attempt 2 (2026-12-09): was 0.7 (k, omega)", s, count=1, flags=re.M)
    assert f"{RELAX_U};    // attempt 2" in s and f"{RELAX_OTHER};    // attempt 2 (2026-12-09): was 0.7 (k" in s, "relaxation lines not found"
    fv.write_text(s)
    cd = CASE / "system" / "controlDict"
    c = cd.read_text()
    c = re.sub(r"^endTime\s+\d+;", f"endTime         {END};", c, count=1, flags=re.M)
    c = re.sub(r"^startFrom\s+\w+;", "startFrom       latestTime;", c, count=1, flags=re.M)
    c = re.sub(r"^stopAt\s+\w+;", "stopAt          endTime;", c, count=1, flags=re.M)
    cd.write_text(c)
    if (CASE / "log.simpleFoam").exists() and not (CASE / "log.simpleFoam.3000-6000").exists():
        (CASE / "log.simpleFoam").rename(CASE / "log.simpleFoam.3000-6000")
    (CASE / "log.postProcess").unlink(missing_ok=True)
    if (CASE / "checks.json").exists() and not (CASE / "checks_attempt1.json").exists():
        shutil.copy(CASE / "checks.json", CASE / "checks_attempt1.json")


def solve():
    def go():
        p = subprocess.Popen(["openfoam", "-c", "simpleFoam > log.simpleFoam 2>&1"], cwd=CASE, stdout=open(CASE / "run.out", "w"),
                             stderr=subprocess.STDOUT, start_new_session=True)
        (CASE / ".solver.pgid").write_text(str(p.pid))
        t0, capped = time.time(), False
        while p.poll() is None:
            time.sleep(30)
            if not capped and time.time() - t0 > CAP_H * 3600:
                cd = CASE / "system" / "controlDict"
                cd.write_text(re.sub(r"^stopAt\s+\w+;", "stopAt          writeNow;", cd.read_text(), count=1, flags=re.M))
                capped = True
                say(f"2 h cap reached: stopAt writeNow")
        rc = p.wait()
        if rc == 0:
            rc = subprocess.run(["openfoam", "-c", "postProcess -latestTime -func writeCellVolumes > log.postProcess 2>&1"],
                                cwd=CASE).returncode
        return rc, (time.time() - t0) / 3600, capped
    return U.with_watcher(CASE, go)


def load(fo, fname):
    rows, names = [], None
    for d in sorted((CASE / "postProcessing" / fo).iterdir(), key=lambda p: float(p.name)):
        f = d / fname
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            if line.startswith("# Time"):
                names = line[1:].replace("\t", " ").split()
            elif line and not line.startswith("#"):
                rows.append([float(x) for x in line.split()])
    a = np.array(rows)
    # keep the last entry for each iteration (restarts overlap)
    _, idx = np.unique(a[::-1, 0], return_index=True)
    a = a[::-1][idx]
    return names, a


def vol_header():
    for d in (CASE / "postProcessing" / "tankAverage").iterdir():
        m = re.search(r"# Volume\s*:\s*(\S+)", (d / "volFieldValue.dat").read_text()[:400])
        if m:
            return float(m.group(1))


def analyse(wall_h=None, capped=None, ck=None, dry=False):
    info = json.loads((CASE / "checks.json").read_text())
    rho, rpm, D = info["rho"], info["rpm"], info["D"]
    N = rpm / 60
    nl, ml = load("impellerLowerForces", "moment.dat")
    nu, mu = load("impellerUpperForces", "moment.dat")
    nt, ta = load("tankAverage", "volFieldValue.dat")
    last = int(min(ml[-1, 0], mu[-1, 0], ta[-1, 0]))
    lo = last - WIN
    pick = lambda a: a[(a[:, 0] > lo) & (a[:, 0] <= last)]  # noqa: E731
    ml, mu, ta = pick(ml), pick(mu), pick(ta)
    # torque every iteration, tank averages every 10: N_p from all torque samples; eps and P_eps/P_shaft on the shared iterations
    it_t = np.intersect1d(ml[:, 0], mu[:, 0])
    it = np.intersect1d(it_t, ta[:, 0])
    sel = lambda a, i: a[np.isin(a[:, 0], i)]  # noqa: E731
    Mz_l = np.abs(sel(ml, it_t)[:, nl.index("total_z")])
    Mz_u = np.abs(sel(mu, it_t)[:, nu.index("total_z")])
    Mz_l10 = np.abs(sel(ml, it)[:, nl.index("total_z")])
    Mz_u10 = np.abs(sel(mu, it)[:, nu.index("total_z")])
    eps = sel(ta, it)[:, nt.index("volAverage(epsilon)")]
    k = f"{len(it_t)} torque / {len(it)} tank-average"
    V = vol_header()
    c = 2 * math.pi * N / (rho * N**3 * D**5)
    S = dict(Np_lower=c * Mz_l, Np_upper=c * Mz_u, Np_total=c * (Mz_l + Mz_u), mean_eps=eps,
             P_ratio=rho * eps * V / (2 * math.pi * N * (Mz_l10 + Mz_u10)))
    out = dict(case="sst_m141", attempt=2, mark=MARK, window=f"iterations {int(it_t[0])}-{int(it_t[-1])} ({k} samples)",
               last_iteration=last, relax=dict(U=RELAX_U, k_omega=RELAX_OTHER, before=0.7), wall_h=wall_h, capped_at_2h=capped,
               source="cases/uncertainty/sst_m141/postProcessing (impeller*Forces moment.dat total_z, tankAverage volAverage(epsilon)); "
                      "P_eps = rho * volAverage(eps) * V_tank (V from the tankAverage header); N_p = 2 pi N |M_z| / (rho N^3 D^5)")
    for key, s in S.items():
        out[key] = dict(mean=float(s.mean()), min=float(s.min()), max=float(s.max()), amplitude=float(s.max() - s.min()),
                        amplitude_pct=float((s.max() - s.min()) / abs(s.mean()) * 100))
    if ck:
        out["checks_status"] = ck.get("status")
        out["checks_fails"] = ck.get("fails")
        out["convergence_pct"] = ck.get("convergence_pct")
    R = json.loads(OUTJ.read_text()) if OUTJ.exists() else {}
    if dry:
        R = dict(R)
    base = R.get("mesh4_s141", {}).get("Np_total", 1.8787)
    out["vs_kEps_base_pct"] = (out["Np_total"]["mean"] / base - 1) * 100
    out["base_Np_total"] = base
    if dry:
        return out
    R["sst_m141_attempt2"] = out
    OUTJ.write_text(json.dumps(R, indent=1, default=str))
    return out


def write_md(o):
    f = lambda key, n=4: f"{o[key]['mean']:.{n}f} ({o[key]['min']:.{n}f} to {o[key]['max']:.{n}f}; ±{o[key]['amplitude_pct'] / 2:.1f} %)"  # noqa: E731
    conv = o.get("convergence_pct") or {}
    sec = f"""
### k-ω SST at mesh 1.41, fix attempt 2 (the last; user 2026-12-09): **{MARK}**

Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/sst_attempt2.py` (results/uncertainty_v3_m141.json, key sst_m141_attempt2).
Continued from 6000 with under-relaxation U 0.7 → {RELAX_U}, k/ω 0.7 → {RELAX_OTHER} (SIMPLEC unchanged), up to 4000 more
iterations with a 2 h cap; ran to iteration {o['last_iteration']}{' (stopped at the 2 h cap)' if o.get('capped_at_2h') else ''},
wall {o['wall_h'] if o['wall_h'] is None else f"{o['wall_h']:.2f}"} h. Values = mean over the last {WIN} iterations
({o['window']}); in brackets min to max over the same window (the oscillation amplitude, taken as the uncertainty) and
± half of it in %. The 0.5 % convergence check over the last 20 %: {', '.join(f"{k} {v:.2f} %" for k, v in conv.items()) or 'n/a'}
({o.get('checks_status', 'n/a')}). Model results only; no further attempts (user).

| quantity | k-ω SST, mean (min to max; ± half-amplitude) | k-ε base mesh4_s141 |
|---|---|---|
| N_p lower | {f('Np_lower')} | 1.0713 |
| N_p upper | {f('Np_upper')} | 0.8074 |
| **N_p total** | **{f('Np_total')}** | **1.8787** |
| mean ε (m²/s³) | {o['mean_eps']['mean']:.3e} ({o['mean_eps']['min']:.3e} to {o['mean_eps']['max']:.3e}; ±{o['mean_eps']['amplitude_pct'] / 2:.1f} %) | (see mesh4_s141) |
| P_ε/P_shaft | {f('P_ratio', 3)} | 0.728 |

Total N_p vs the k-ε base: {o['vs_kEps_base_pct']:+.2f} %. SST's P_ε/P_shaft stays well below k-ε's: with ε = 0.09 k ω the
SST dissipation in the tank accounts for less of the shaft power (the rest is dissipated in the wall-function / near-wall
cells and by numerical dissipation, not in the volume integral), so mean ε from SST is not a like-for-like substitute
for k-ε's in the kLa models.
"""
    with open(OUTM, "a") as fh:
        fh.write(sec)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyse-only", action="store_true")
    a = ap.parse_args()
    if a.analyse_only:
        o = analyse(dry=True)
        print(json.dumps(o, indent=1))
        return
    free = shutil.disk_usage(str(ST)).free / 1e9
    if free < 15:
        notify("[kla] SST attempt 2 not started", f"free disk {free:.0f} GB < 15 GB", "high", "floppy_disk")
        sys.exit(1)
    prepare()
    add_error("E_sst_m141", "after attempt 1: FAILED-CHECKS (not converged)", cause="slow convergence (steady SST oscillates)",
              fix=f"attempt 2 (user 2026-12-09, the last): continue 6000 -> {END}, relaxation U 0.7 -> {RELAX_U}, k/omega 0.7 -> {RELAX_OTHER}, 2 h cap",
              result="running", counts="yes (attempt 2)", attempts=2)
    NT.set_status(state="running", batch="SST attempt 2 (user 2026-12-09)", total=1, done=0, failed=0, running=["sst_m141"],
                  cases=["sst_m141"], eta="about 1.8 h (2 h cap)", expected_silence_s=3 * 3600, driver_pid=__import__("os").getpid())
    notify("[kla] SST attempt 2 started", f"sst_m141 from 6000 to {END}\nrelax U {RELAX_U}, k/omega {RELAX_OTHER}\ncap 2 h (about 1.8 h expected)",
           "low", "arrow_forward")
    say(f"started (6000 -> {END}, relax U {RELAX_U}, k/omega {RELAX_OTHER}, cap {CAP_H} h)")
    rc, wall, capped = solve()
    if rc:
        add_error("E_sst_m141", f"attempt 2: solver rc {rc} (see log.simpleFoam)", cause="see log", fix="attempt 2", result="FAILED",
                  counts="yes (attempt 2)", attempts=2)
        notify("[kla] SST attempt 2 FAILED", f"solver rc {rc}; see log.simpleFoam. No further attempts (user).", "high", "x")
        status_note(f"SST attempt 2 FAILED (solver rc {rc}); no further attempts (user)")
        NT.set_status(state="finished", batch="SST attempt 2", total=1, done=0, failed=1, running=[], cases=[], eta="-", driver_pid=None)
        sys.exit(1)
    ck = U.checks(CASE, "E_sst_m141")
    o = analyse(wall, capped, ck)
    write_md(o)
    add_error("E_sst_m141", f"after attempt 2: {ck['status']} ({'; '.join(ck.get('fails', [])) or 'no fails'})",
              cause="steady SST oscillates", fix="attempt 2 done; reported as last-2000-iteration mean with min-max amplitude",
              result=f"{MARK}: N_p {o['Np_total']['mean']:.3f}", counts="yes (attempt 2, the last)", attempts=2, status="resolved")
    msg = (f"N_p {o['Np_total']['mean']:.3f} ± {o['Np_total']['amplitude_pct'] / 2:.1f} % ({o['vs_kEps_base_pct']:+.1f} % vs k-eps 1.879)\n"
           f"lower {o['Np_lower']['mean']:.3f}, upper {o['Np_upper']['mean']:.3f}; P_eps/P_shaft {o['P_ratio']['mean']:.2f}\n"
           f"checks: {ck['status']}; to it {o['last_iteration']}{', 2 h cap hit' if capped else ''}; {wall:.1f} h\nindicative (averaged)")
    notify("[kla] SST attempt 2 done", msg, "low", "white_check_mark")
    status_note(f"SST attempt 2 (last) done: N_p {o['Np_total']['mean']:.3f} (min-max ±{o['Np_total']['amplitude_pct'] / 2:.1f} %, "
                f"{o['vs_kEps_base_pct']:+.1f} % vs k-ε), P_ε/P_shaft {o['P_ratio']['mean']:.2f}; checks {ck['status']}; marked {MARK} "
                f"(results/uncertainty_v3.md)")
    NT.set_status(state="finished", batch="SST attempt 2", total=1, done=1, failed=0, running=[], cases=[], eta="-", driver_pid=None)
    say(f"done: {ck['status']}, N_p {o['Np_total']['mean']:.4f}")


if __name__ == "__main__":
    main()
