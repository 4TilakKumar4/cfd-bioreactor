#!/usr/bin/env python3
"""summary_0800.py: one phone message with the state of the night queue at 08:00 (user 2026-12-04). Sleeps until the next
08:00 (or --now), then reads results/power_gate.json, v3_checks.json, v3_sweep200.json, uncertainty_v3.json,
cases/ami/*/ami.json or the AMI log, cases/twophase/*, logs/status.json and logs/error_log.md, and sends one 'default'
priority event. Usage: nohup python3 summary_0800.py &   |   python3 summary_0800.py --now --dry
"""
import glob
import json
import re
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ST = HERE.parent
sys.path.insert(0, str(HERE))
import notify as NT  # noqa: E402


def j(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def build():
    L = []
    g = j(ST / "results" / "power_gate.json")
    A = j(ST / "results" / "v3_checks.json")
    nA = sum(1 for c in A.values() if c.get("Np_total"))
    nT = sum(1 for c in A.values() if c.get("tracer"))
    if not (ST / "results" / "gate_v3.json").exists() and not (ST / "results" / "v3_checks_m141.json").exists():
        L.append(f"A: {nA}/12 steady, {nT}/4 mixing done")
    else:
        G = j(ST / "results" / "v3_checks_m141.json")
        L.append(f"Gate cases (mesh 1.41): {sum(1 for c in G.values() if c.get('Np_total'))}/4 done")
    g2 = j(ST / "results" / "gate_v3.json")
    if g2:
        L.append(f"Gate mesh 1.41: {g2['decision'].split(':')[0]} -> {g2['chosen']}" + (" (FLAGGED)" if g2.get("flag") else "") + "; "
                 + "; ".join(f"{pf} {o['noprobe']['Np'] or 0:.2f}/{o['probe']['Np'] or 0:.2f}" for pf, o in g2["outlines"].items()))
    elif g:
        L.append(f"B: {g['decision'].split(':')[0]} -> {g['chosen']}" + (" (FLAGGED)" if g.get("flag") else ""))
    C = j(ST / "results" / "v3_sweep200.json")
    okC = sum(1 for c in C.values() if c.get("Np_total") and not str(c.get("status", "")).startswith("FAILED"))
    failC = sum(1 for c in C.values() if str(c.get("status", "")).startswith(("FAILED", "SKIPPED")))
    L.append(f"C: {okC}/24 done" + (f", {failC} failed" if failC else ""))
    ami = sorted(glob.glob(str(ST / "cases" / "ami" / "*_AMI")))
    if ami:
        a = j(Path(ami[-1]) / "ami.json")
        if a:
            L.append(f"D: done, AMI N_p {a['Np_total']:.2f} (vs 2.12), eps_surf AMI/steady {a.get('ratio_eps_surf_ami_steady', float('nan')):.2f}")
        else:
            log = Path(ami[-1]) / "log.pimpleFoam"
            t = re.findall(r"^Time = (\S+)", log.read_text(errors="replace"), re.M) if log.exists() else []
            L.append(f"D: running, t = {float(t[-1]):.2f} s of max 12" if t else "D: preparing")
    else:
        L.append("D: not started")
    E = j(ST / "results" / "uncertainty_v3.json")
    L.append("E: " + (", ".join(f"{k} {v['Np_total']:.3f}" for k, v in E.items() if isinstance(v, dict) and v.get("Np_total")) or "running / none yet"))
    tp = sorted(glob.glob(str(ST / "cases" / "twophase" / "*")))
    L.append("F: " + ("started (" + Path(tp[-1]).name + ")" if tp else "not started"))
    s = NT.get_status()
    if s:
        L.append(f"now: {s.get('batch')} {s.get('state')}, ETA {str(s.get('eta', '?')).split(' (')[0]}")
    try:
        t = (ST / "logs" / "error_log.md").read_text()
        a = t[t.index("## (a)"):t.index("## (b)")]
        n_open = len(re.findall(r"\| open \|$", a, re.M))
        L.append(f"errors open: {n_open}")
    except (OSError, ValueError):
        pass
    L.append(f"disk {shutil.disk_usage(str(ST)).free / 1e9:.0f} GB free")
    return "\n".join(L)


def main():
    if "--now" not in sys.argv:
        now = datetime.now()
        t = now.replace(hour=8, minute=0, second=0, microsecond=0)
        if t <= now:
            t += timedelta(days=1)
        time.sleep((t - now).total_seconds())
    msg = build()
    if "--dry" in sys.argv:
        print(msg)
        return
    NT.notify(f"08:00 status: night queue", msg, "default", "sunrise")


if __name__ == "__main__":
    main()
