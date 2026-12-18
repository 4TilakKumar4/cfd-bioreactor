#!/usr/bin/env python3
"""queue_20261208.py: queue change of 2026-12-08 (user). No git writes; phone alerts as usual. No clock-based cutoffs.

Takes over from queue_20261207b.py (stopped; F 500's driver twophase_v3.py keeps running untouched) and from
s2b_after_f500.sh (stopped). Nothing runs alongside F 500; afterwards one step after another:
  wait  until F 500's driver (pid in logs/status.json driver_pid, or --f500-pid) has exited; usable() as queue 12-07b
        (trapped-gas flag reported, not a failure). Phone message "F 500 finished" with its main results.
        F 500 not usable -> F_HOLD + alert, then the independent steps (b..e) as the queue rule (user 2026-12-07).
  a     oneway_check.py at 500 rpm -> results/bubble_oneway_compare_500.*; s2_bubbles.py; s2b_breakup.py; s2_bubbles.py again
        (its tables read S2b's json): holdup ratio 500/300, F vs one-way, headline in both. Ratio alert.
  b     hub_pocket_check.py (pocket mesh quality, one-way gas at the hubs, force balance, trapped share by speed); Xu's
        correlation column and the data-implied split are in the S2 / S2b reports rerun in (a).
  c     S3: single-phase reference segment_m071_450rpm_tube20 (mesh 0.71, sparge outlet r 20 mm, as the 300/400/500 rpm refs),
        then one-way runs at 6 and 20 mL/min in parallel, then s3_gas_rate.py -> results/s3_gas_rate.md.
  d     k-omega SST and enlarged rotor zones at mesh 1.41 (step E did them on the standard mesh 1.0 only): steady, 200 mL,
        300 rpm, segment, probe, k-epsilon base cases/uncertainty/mesh4_s141 (done 2026-12-05). Zones: 1.5 D (19.65 mm) is
        blocked by the probe clearance rule (probe inner edge r 19.5 mm, 1 mm rule + 0.25 mm margin) -> 18.25 mm (1.39 D) as
        in E. The two jobs in parallel; results appended to results/uncertainty_v3.md (section "Mesh 1.41").
  e     rounded-hub test only if (b) points at the hub shape or mesh (worst-cell or kink flag, or most pocket cells against
        the hub / above or below it); otherwise skipped with the reason. Not prepared yet: if it is needed, alert and wait.
  end   phone message with the main results. Then F 400 only if the 500 rpm a-ratio check failed by > 15 % (user 2026-12-07).
Usage: nohup python3 -u scripts/queue_20261208.py >> logs/queue_20261208.out 2>&1 &
"""
import argparse
import json
import re
import os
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
import queue_20261206 as Q  # noqa: E402
import queue_20261207 as Q7  # noqa: E402  (sets V3_RESIDUAL_ALPHA_AIR=1e-6, V3_BLEND_NONE=1 for F 400)
import queue_20261207b as QB  # noqa: E402
import notify as NT  # noqa: E402

PID = ST / "logs" / "queue_20261208.pid"
LOG = ST / "logs" / "run_log.md"
TP, REFS, OW, UD = ST / "cases" / "twophase", ST / "cases" / "twophase_refs", ST / "cases" / "bubble_oneway", ST / "cases" / "uncertainty"
F5 = TP / "segment_m071_500rpm_tube20_2p"
HUBW = ST / "cases" / "hub_pocket_work"
HOLD = ST / "logs" / "F_HOLD"
U = Q.U
notify, note, fstat = Q.notify, Q.note, Q7.fstat
RLOCK = threading.Lock()
R = {}


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  queue 12-08: {msg}"
    print(line, flush=True)
    with Q.LOCK, open(LOG, "a") as f:
        f.write(line + "\n")


def status(batch, running, total=1, done=0):
    NT.set_status(state="running", batch=batch, total=total, done=done, failed=0, running=running, cases=running, eta="?",
                  expected_silence_s=4 * 3600, driver_pid=os.getpid())


def py(script, *args, log=None):
    p = subprocess.run(["nice", "-n", "10", sys.executable, str(HERE / script), *map(str, args)], cwd=ST, capture_output=True, text=True)
    if log:
        with open(ST / "logs" / log, "a") as f:
            f.write(f"--- {datetime.now():%F %T}\n{p.stdout}{p.stderr}")
    return p.returncode, p


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def early_reason(case, fatal, label="F500"):
    """Why a run ended without its stop-rule record (user 2026-12-09: the final message must state the reason, not a generic
    'ended early'). In order: FOAM FATAL (first error line), a decision recorded in results/f_status_s2.json (e.g. the
    acceptance check), a stop reason in case.json, writeNow / endTime in the controlDict, else the last time in the log."""
    log = case / "log.reactingTwoPhaseEulerFoam"
    tail = b""
    if log.exists():
        with open(log, "rb") as fh:
            fh.seek(max(0, log.stat().st_size - 2_000_000))
            tail = fh.read()
    t_last = None
    for m in re.finditer(rb"\nTime = ([0-9.eE+-]+)", tail):
        t_last = m.group(1).decode()
    at = f" at t = {float(t_last):.3g} s" if t_last else ""
    if fatal:
        i = tail.find(b"FOAM FATAL")
        first = tail[i:i + 400].decode(errors="replace").split("\n")
        detail = next((ln.strip() for ln in first[1:] if ln.strip()), "")
        return f"solver crashed{at}: FOAM FATAL ({detail[:120]})"
    fs = ST / "results" / "f_status_s2.json"
    if fs.exists():
        v = str(json.loads(fs.read_text()).get(label, ""))
        if v.startswith("not usable"):
            return v[len("not usable: "):] if v.startswith("not usable: ") else v
    js = json.loads((case / "case.json").read_text()) if (case / "case.json").exists() else {}
    for k in ("stop_reason", "stopped", "stop"):
        if js.get(k):
            return f"{js[k]}{at}"
    cd = case / "system" / "controlDict"
    if cd.exists() and re.search(r"^stopAt\s+writeNow;", cd.read_text(), re.M):
        return f"stopped by hand (stopAt writeNow){at}; no reason recorded"
    return f"run ended without a stop-rule record{at}; reason not recorded (see the log and STATUS.md)"


# ---------------------------------------------------------------- F 500
def wait_f500(pid):
    say(f"waiting for F 500 (driver pid {pid}) to finish; nothing else runs meanwhile")
    while alive(pid):
        time.sleep(60)
    time.sleep(30)
    js = json.loads((F5 / "case.json").read_text()) if (F5 / "case.json").exists() else {}
    log = F5 / "log.reactingTwoPhaseEulerFoam"
    fatal = False
    if log.exists():
        with open(log, "rb") as fh:
            fh.seek(max(0, log.stat().st_size - 2_000_000))
            fatal = b"FOAM FATAL" in fh.read()
    if not js.get("stop_rule"):
        ok, why, tnote = False, early_reason(F5, fatal), ""
    else:
        ok, why, tnote = QB.usable(F5, 1 if fatal else 0)
    summ = Q7.summary(F5) if F5.exists() else ""
    fstat(F500=("settled: " if ok else "not usable: ") + why, F500_trapped=tnote)
    note(f"F 500 rpm ended: {why}; {summ}; {tnote}")
    say(f"F 500: {'usable' if ok else 'NOT usable'}: {why}; {summ}; {tnote}")
    o = json.loads((F5 / "twophase.json").read_text()) if (F5 / "twophase.json").exists() else {}
    tr = (o.get("trapped") or [{}])[-1]
    R["F500"] = dict(ok=ok, why=why, summary=summ, trapped_pct=tr.get("share_pct"))
    notify("F 500 finished" + ("" if ok else ": NOT usable"),
           f"{why}\n{summ}\n{tnote}\nF 300: trapped share 10.4-11 % (settled)\nnext: one-way check + S2/S2b ratio, then hub check, S3, SST/zones",
           "default" if ok else "high", "checkered_flag" if ok else "x")
    if not ok:
        add_error(F5.name, f"F 500 not usable: {why}", result="held; waiting for the user (no automatic fix); queue carries on")
        HOLD.write_text(f"queue 12-08: F 500 not usable ({why}); waiting for the user\n")
    return ok


# ---------------------------------------------------------------- a, b
def step_a():
    status("12-08 a: one-way check 500 rpm, S2, S2b", ["oneway_check 500", "s2_bubbles", "s2b_breakup"])
    v, msg = QB.oneway(F5, 500)
    rc1, _ = py("s2_bubbles.py", log="s2_bubbles.out")
    rc2, _ = py("s2b_breakup.py", log="s2b_breakup.out")
    rc3, _ = py("s2_bubbles.py", log="s2_bubbles.out")
    S = json.loads((ST / "results" / "s2_bubbles.json").read_text())
    rp, rat = S.get("ratio_500_300_pass"), S.get("ratio_500_300") or {}
    lines = []
    for reg, d in rat.items():
        h, a = d.get("holdup", {}), d.get("a", {})
        lines.append(f"{reg}: holdup ratio F {h.get('F', float('nan')):.2f} vs one-way {h.get('oneway', float('nan')):.2f} "
                     f"({h.get('diff_pct', float('nan')):+.0f} %); a ratio F {a.get('F', float('nan')):.2f} vs {a.get('oneway', float('nan')):.2f} "
                     f"({a.get('diff_pct', float('nan')):+.0f} %)")
    R["a"] = dict(valid=v, oneway_500=msg, ratio_pass=rp, ratio=lines, rc=(rc1, rc2, rc3))
    fstat(ratio_500_300=dict(valid=v, passed=rp, summary="; ".join(lines), oneway_500=msg))
    note(f"12-08 (a): one-way vs F at 500 rpm: {msg}. " + "; ".join(lines) + f"; a-ratio check {'PASS' if rp else 'FAIL' if rp is False else 'n/a'} "
         f"(results/s2_bubbles.md, s2b_breakup.md; rc {rc1}/{rc2}/{rc3})")
    notify(f"F 500 vs one-way: ratio check {'PASS' if rp else 'FAIL' if rp is False else 'not evaluated'}",
           f"{msg}\n" + "\n".join(lines) + "\nresults/s2_bubbles.md, results/s2b_breakup.md", "default" if rp else "high", "bubbles")


def step_b():
    status("12-08 b: hub geometry check", ["hub_pocket_check"])
    rc, p = py("hub_pocket_check.py", "--work", HUBW, log="hub_pocket_check.out")
    ok = rc == 0
    R["b"] = dict(rc=rc)
    if not ok:
        add_error("hub_pocket_check", f"rerun after F 500 rc {rc}: {(p.stderr or '')[-200:]}", result="report not updated")
    note(f"12-08 (b): hub geometry check rerun rc {rc} (results/hub_pocket_geometry_check.md); Xu column and Fig. 1b split refreshed in (a)")
    notify("Hub check updated" if ok else "Hub check FAILED", "results/hub_pocket_geometry_check.md (trapped share by speed)" if ok
           else f"rc {rc}; see logs/hub_pocket_check.out", "low" if ok else "high", "mag")
    return ok


def decide_e():
    j = ST / "results" / "hub_pocket_geometry_check.json"
    if not j.exists():
        return None, "hub check results missing"
    H = json.loads(j.read_text())
    L = H["location"]
    n = max(L["n_cells"], 1)
    hubn = sum(v for k, v in L["nearest_patch"].items() if k.endswith(("_hub", "shaft", "boss")))
    vs = L.get("vs_hub", {})
    ends = vs.get("below_hub", 0) + vs.get("above_hub", 0)
    reasons = []
    if H.get("worst_flag"):
        reasons.append("worst mesh cells in the pocket")
    if H.get("kink_flag"):
        reasons.append("snapping kink at the pocket")
    if hubn > 0.5 * n:
        reasons.append(f"{hubn}/{n} pocket cells have the hub as nearest wall")
    if ends > 0.5 * n:
        reasons.append(f"{ends}/{n} pocket cells above or below the hub")
    if reasons:
        return True, "; ".join(reasons)
    return False, (f"no worst-cell or kink flag; nearest wall of the pocket cells: "
                   f"{', '.join(f'{k} {v}' for k, v in L['nearest_patch'].items())}; {vs.get('beside_hub')} beside the hub, "
                   f"{ends} above or below it; gas {L['blade_side']['under_blade_gas_pct']:.0f} % under the blades. "
                   "The trap is at the blade roots, not at the hub ends, so a rounded hub would not test it")


# ---------------------------------------------------------------- c: S3
def ow_run(q):
    src = REFS / "segment_m071_450rpm_tube20"
    dest = OW / f"segment_m071_450rpm_tube20_q{q:g}_1way"
    if (dest / "bubble.json").exists():
        return True
    if not Q.disk_ok(f"one-way 450 rpm {q:g} mL/min"):
        return False
    g = U.Governed([sys.executable, "-u", str(HERE / "bubble_oneway.py"), "all", str(src), "--dest", str(dest), "--q", str(q),
                    "--report", str(dest / "report.md")], ST, ST / "logs" / f"bubble_oneway_450rpm_q{q:g}.out", ST / "logs")
    rc = g.wait()
    ok = rc == 0 and (dest / "bubble.json").exists()
    if ok:
        b = json.loads((dest / "bubble.json").read_text())
        m = (f"holdup {b.get('holdup', float('nan')):.2e}, a {b.get('a_tank_m2_m3', float('nan')):.3g} m2/m3, gas balance "
             f"{b.get('balance_err_pct', float('nan')):+.2f} %, inflow {b.get('q_in_mL_min', float('nan')):.2f} mL/min")
        note(f"12-08 (c): one-way 450 rpm {q:g} mL/min ({dest.name}): {m}")
        notify(f"One-way 450 rpm {q:g} mL/min done", m, "low", "bubbles")
    else:
        add_error(f"oneway_450_q{q:g}", f"bubble_oneway.py all rc {rc}", result="one-way run missing")
        notify(f"One-way 450 rpm {q:g} mL/min FAILED", f"rc {rc}; logs/bubble_oneway_450rpm_q{q:g}.out", "high", "x")
    return ok


def step_c():
    status("12-08 c: S3 reference 450 rpm", ["segment_m071_450rpm_tube20 (single-phase, serial)"])
    name = "segment_m071_450rpm_tube20"
    ck = Q.fifth_job(name, "segment", ["--mesh-scale", "0.71", "--rpm", "450", "--r-out", "0.020"], REFS,
                     ST / "results" / "twophase_refs.json",
                     f"S3 reference {name}: segment, probe, 200 mL, 450 rpm, mesh 0.71, sparge outlet r 20 mm")
    ok = bool(ck) and not str(ck.get("status", "")).startswith("FAILED") and bool(ck.get("Np_total"))
    msg = f"N_p {ck['Np_total']:.3f} ({ck['status']}, {ck.get('cells')} cells)" if ck and ck.get("Np_total") else "FAILED"
    note(f"12-08 (c): S3 reference {name}: {msg}")
    notify("S3 reference 450 rpm " + ("done" if ok else "FAILED"), msg, "low" if ok else "high", "white_check_mark" if ok else "x")
    R["c"] = dict(ref=msg)
    if not ok:
        R["c"]["result"] = "not run: reference failed"
        return
    status("12-08 c: S3 one-way runs (parallel)", ["one-way 450 rpm 6 mL/min", "one-way 450 rpm 20 mL/min"])
    res = {}
    th = [threading.Thread(target=lambda q=q: res.__setitem__(q, ow_run(q))) for q in (6.0, 20.0)]
    [t.start() for t in th]
    [t.join() for t in th]
    if not all(res.values()):
        R["c"]["result"] = f"one-way runs incomplete: {res}"
        return
    status("12-08 c: S3 predictions", ["s3_gas_rate"])
    rc, p = py("s3_gas_rate.py", log="s3_gas_rate.out")
    if rc:
        add_error("s3_gas_rate", f"rc {rc}: {(p.stderr or '')[-300:]}", result="report missing")
        R["c"]["result"] = f"s3_gas_rate.py rc {rc}"
        notify("S3 predictions FAILED", f"rc {rc}; logs/s3_gas_rate.out", "high", "x")
        return
    S = json.loads((ST / "results" / "s3_gas_rate.json").read_text())
    lines = []
    for key, fr in S["results"].items():
        f5 = [x for x in fr if x["yh0_pct_air"] == 5.0][0]
        a, b = f5["rows"]
        lines.append(f"{key}: 6 mL/min {a['pred_median']:.2f} ({a['miss_over_sigma']:+.1f}σ), 20 mL/min {b['pred_median']:.2f} "
                     f"({b['miss_over_sigma']:+.1f}σ), ratio {f5['ratio_20_6']['median']:.2f}")
    R["c"]["result"] = lines
    note("12-08 (c): S3 (results/s3_gas_rate.md), measured 2.12 / 4.60 h-1, ratio 2.17: " + "; ".join(lines))
    notify("S3 gas-rate predictions", "measured 2.12 (6) / 4.60 (20 mL/min), ratio 2.17\n" + "\n".join(lines) + "\nresults/s3_gas_rate.md",
           "default", "bar_chart")


# ---------------------------------------------------------------- d: SST, zones at mesh 1.41
def step_d():
    U.UD, U.OUTJ = UD, ST / "results" / "uncertainty_v3_m141.json"
    rec = U.record

    def locked(n, d):
        with RLOCK:
            rec(n, d)
    U.record = locked
    base = UD / "mesh4_s141"
    jobs = {"sst_m141": dict(sst_base=base),
            "zones_m141": dict(extra=["--mesh-scale", "1.41", "--zone-r", "0.01825"],
                               label="12-08 d zones_m141: baseline, probe, 200 mL, 300 rpm, mesh 1.41, rotor zones r 18.25 mm (1.39 D)")}
    if not Q.disk_ok("d: SST and zones at mesh 1.41"):
        R["d"] = "not started (disk)"
        return
    status("12-08 d: SST and zones at mesh 1.41 (parallel, serial jobs)", list(jobs), total=2)
    out = {}

    def go(n, kw):
        try:
            out[n] = U.job(n, "segment", **kw)
        except Exception as e:  # noqa: BLE001
            add_error(f"d_{n}", f"driver exception: {e!r}", result="case marked FAILED")
            out[n] = None
    th = [threading.Thread(target=go, args=(n, kw)) for n, kw in jobs.items()]
    [t.start() for t in th]
    [t.join() for t in th]
    U.record = rec
    b = json.loads((base / "checks.json").read_text())
    rows = [("mesh4_s141", "k-ε base (mesh 1.41, done 2026-12-05)", b)] + [(n, "k-ω SST, mesh of mesh4_s141" if n.startswith("sst")
                                                                          else "rotor zones r 18.25 mm (1.39 D), mesh 1.41", out.get(n)) for n in jobs]
    f = lambda x, s="{:.4f}": "-" if x is None else s.format(x)  # noqa: E731
    L = ["", "## Mesh 1.41: k-ω SST and enlarged rotor zones (queue 12-08, user 2026-12-08)", "",
         f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/queue_20261208.py` (results/uncertainty_v3_m141.json). Steady MRF, 200 mL, "
         "300 rpm, segment, pH probe, mesh 1.41 (step E above used the standard mesh 1.0). Rotor zones: 1.5 D (19.65 mm) is blocked by the "
         "probe clearance rule (probe inner edge r 19.5 mm; 1 mm rule + 0.25 mm margin), so 18.25 mm (1.39 D) as in E. Model results only.", "",
         "| case | what | cells | N_p lower | N_p upper | **N_p total** | vs base | P_ε/P_shaft | checks | wall (h) |", "|---|---|---|---|---|---|---|---|---|---|"]
    summ = []
    for n, what, c in rows:
        if not c:
            L.append(f"| {n} | {what} | - | - | - | - | - | - | FAILED (no result) | - |")
            summ.append(f"{n} FAILED")
            continue
        d = 100 * (c["Np_total"] / b["Np_total"] - 1)
        L.append(f"| {n} | {what} | {c.get('cells')} | {f(c.get('Np_lower'))} | {f(c.get('Np_upper'))} | **{f(c.get('Np_total'))}** | "
                 f"{d:+.2f} % | {f(c.get('P_ratio'), '{:.3f}')} | {c.get('status')} | {f(c.get('wall_time_h'), '{:.2f}')} |")
        if n != "mesh4_s141":
            summ.append(f"{n}: N_p {c['Np_total']:.3f} ({d:+.1f} % vs k-ε base), {c.get('status')}")
    L.append("")
    md = ST / "results" / "uncertainty_v3.md"
    s = md.read_text()
    k = s.find("\n## Mesh 1.41: k-ω SST")
    md.write_text((s if k < 0 else s[:k]).rstrip("\n") + "\n" + "\n".join(L))
    R["d"] = summ
    note("12-08 (d): " + "; ".join(summ) + " (results/uncertainty_v3.md, section Mesh 1.41)")
    notify("SST and zones at mesh 1.41 done", "\n".join(summ) + f"\nbase k-ε N_p {b['Np_total']:.3f}\nresults/uncertainty_v3.md", "default", "white_check_mark")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--f500-pid", type=int)
    a = ap.parse_args()
    PID.write_text(str(os.getpid()))
    pid = a.f500_pid or json.loads((ST / "logs" / "status.json").read_text()).get("driver_pid")
    try:
        f_ok = wait_f500(pid)
        if f_ok:
            step_a()
        else:
            R["a"] = dict(ratio_pass=None, ratio=[f"(a) not run: F 500 not usable ({R['F500']['why']})"])
        b_ok = step_b()
        step_c()
        step_d()
        need, why = decide_e() if b_ok else (None, "hub check failed")
        R["e"] = ("NEEDED (not prepared): " if need else "skipped: " if need is False else "undecided: ") + why
        note(f"12-08 (e): rounded-hub test {R['e']}")
        if need:
            notify("Rounded-hub test needed: waiting for you", why + "\nnot prepared yet; nothing started", "high", "raised_hand")
    except Exception as e:  # noqa: BLE001
        add_error("queue_20261208", f"exception: {e!r}", result="queue stopped")
        notify("Queue 12-08: error", repr(e), "urgent", "rotating_light")
        raise
    rp = (R.get("a") or {}).get("ratio_pass")
    msg = [f"F 500: {R['F500']['why']}; {R['F500']['summary']}", *((R.get('a') or {}).get('ratio') or []),
           "S3: " + ("; ".join(R["c"]["result"]) if isinstance((R.get("c") or {}).get("result"), list) else str((R.get("c") or {}).get("result"))),
           "SST/zones m1.41: " + ("; ".join(R["d"]) if isinstance(R.get("d"), list) else str(R.get("d"))),
           f"rounded hub: {R['e']}"]
    if rp is False:
        msg.append("a-ratio check failed > 15 %: F 400 starts now (user rule 2026-12-07)")
    notify("Queue 12-08 finished", "\n".join(msg), "high", "checkered_flag")
    NT.set_status(state="finished", batch="queue 12-08", total=0, done=0, failed=0, running=[], cases=[], eta="-", driver_pid=None)
    say("queue 12-08 finished (main steps): " + " | ".join(msg))
    (ST / "results" / "queue_20261208_summary.json").write_text(json.dumps(R, indent=1, default=str))
    if rp is False:
        c4, ok, why, tnote = QB.run_F(400)
        if ok:
            v, m = QB.oneway(c4, 400)
            py("s2_bubbles.py", log="s2_bubbles.out")
            notify("F 400 finished", f"{why}\n{tnote}\none-way at 400 rpm: {m}", "high", "checkered_flag")
        else:
            QB.held(400, why)
    say("queue 12-08 finished")


if __name__ == "__main__":
    main()
