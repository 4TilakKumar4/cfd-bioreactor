#!/bin/bash
# Overnight 2026-11-20: three runs on this Mac, one after the other, nothing else alongside.
#   1. cases/rung3f_ambrBladesAMI   AMI, 6 s, 4 ranks (hierarchical 1 1 4)      -> rung3f_ami.py --csv
#   2. cases/rung3t_staircase       transient MRF, rung 3 L1 mesh, to 2.8 s, maxCo 1
#   3. cases/rung3t_cylindrical     transient MRF, rung 3e mesh, to 2.8 s, maxCo 1   -> rung3t_report.py
# Pre-approved: up to 3 h per run. For 2 and 3 a cost check at t = 0.004 -> 0.014 s projects the run to 2.8 s; if it
# predicts > 3 h, maxCo is raised to 2 while the run continues (runTimeModifiable), and that is logged in STATUS.md.
# Start (from the repo root):  nohup caffeinate -dimsu bash scripts/night_rung3_20261120.sh > cases/night_rung3.out 2>&1 &
# Each case writes its own run.pid (the solver launcher). Stop one run: bash scripts/stop_rung4.sh cases/<case>
# (the driver then moves on to the next run). Stop the whole night: kill the driver first
# (kill $(cat cases/night_rung3.pid)), then stop the running case the same way.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 1
echo $$ > cases/night_rung3.pid
LOG=cases/night_rung3.log
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
note() { echo "- $(date '+%Y-%m-%d %H:%M') $2" >> "cases/$1/STATUS.md"; }   # append to the case's STATUS.md log

solver_run() {   # case, shell command (run inside the openfoam launcher, in the case folder)
    ( cd "cases/$1" && exec openfoam -c "$2" ) > "cases/$1/run.out" 2>&1 &
    echo $! > "cases/$1/run.pid"
}

cost_check() {   # case: wait until t >= 0.014 s, project to 2.8 s, raise maxCo to 2 if > 3 h
    python3 - "$1" <<'EOF'
import re, sys, time
from pathlib import Path
case = Path("cases") / sys.argv[1]
log, pid = case / "log.pimpleFoam", int((case / "run.pid").read_text())
import os
def alive():
    try: os.kill(pid, 0); return True
    except OSError: return False
while True:
    time.sleep(20)
    txt = log.read_text(errors="replace") if log.exists() else ""
    pairs = [(float(a), float(b)) for a, b in re.findall(r"^Time = (\S+).*?^ExecutionTime = \S+ s\s+ClockTime = (\S+) s", txt, re.M | re.S)]
    if pairs and pairs[-1][0] >= 0.014:
        break
    if not alive():
        print("solver ended before the cost check"); sys.exit(0)
a = min(pairs, key=lambda p: abs(p[0] - 0.004)); b = pairs[-1]
cost = (b[1] - a[1]) / (b[0] - a[0])
proj = cost * (2.8 - b[0]) / 3600 + b[1] / 3600
dts = re.findall(r"^deltaT = (\S+)", txt, re.M); co = re.findall(r"^Courant Number mean: \S+ max: (\S+)", txt, re.M)
msg = (f"cost check t {a[0]:.4f}->{b[0]:.4f} s: {cost:.0f} s wall per simulated s at maxCo 1 (Delta t {float(dts[-1]):.3e} s, "
       f"max Co {float(co[-1]):.2f}); projected total to 2.8 s: {proj:.2f} h")
if proj > 3.0:
    c = case / "system" / "controlDict"
    c.write_text(re.sub(r"^maxCo\s+\S+;.*$", "maxCo           2;              // RAISED from 1 by the cost check: maxCo 1 projected > 3 h",
                        c.read_text(), flags=re.M))
    msg += " > 3 h -> maxCo raised to 2 (pre-approved fallback)"
else:
    msg += " <= 3 h -> maxCo stays 1"
print(msg)
EOF
}

say "night start"

# ---------- 1. rung 3f AMI ----------
C=rung3f_ambrBladesAMI
say "$C: start (6 s, 4 ranks)"
note $C "run started (6 s, 4 ranks, driver scripts/night_rung3_20261120.sh)"
solver_run $C 'if [ -f log.pimpleFoam ]; then n=1; while [ -f log.pimpleFoam.$n ]; do n=$((n+1)); done; mv log.pimpleFoam log.pimpleFoam.$n; fi; mpirun -np 4 pimpleFoam -parallel -decomposeParDict system/decomposeParDict.mac4 > log.pimpleFoam 2>&1; reconstructPar -newTimes > log.reconstructPar 2>&1'
wait $(cat cases/$C/run.pid)
tl=$(grep '^Time =' cases/$C/log.pimpleFoam | tail -1)
if grep -q '^End' cases/$C/log.pimpleFoam; then
    say "$C: finished ($tl)"; note $C "run finished ($tl)"
    python3 scripts/post/rung3f_ami.py --csv > cases/$C/log.rung3f_ami 2>&1 && say "$C: rung3f_ami.py -> results/rung3f_report.md" \
        || say "$C: rung3f_ami.py FAILED (see cases/$C/log.rung3f_ami)"
else
    say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl); see log.pimpleFoam"
fi

# ---------- 2. and 3. rung 3t ----------
for C in rung3t_staircase rung3t_cylindrical; do
    say "$C: start (to 2.8 s, maxCo 1, 4 ranks)"
    note $C "run started (to 2.8 s, maxCo 1, 4 ranks)"
    solver_run $C './Allrun'
    msg=$(cost_check $C); say "$C: $msg"; note $C "$msg"
    wait $(cat cases/$C/run.pid)
    tl=$(grep '^Time =' cases/$C/log.pimpleFoam | tail -1)
    if grep -q '^End' cases/$C/log.pimpleFoam; then say "$C: finished ($tl)"; note $C "run finished ($tl)"
    else say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl)"; fi
done
python3 scripts/post/rung3t_report.py > cases/rung3t_report.log 2>&1 && say "rung3t_report.py -> results/rung3t_report.md" \
    || say "rung3t_report.py FAILED (see cases/rung3t_report.log)"
say "night end"
rm -f cases/night_rung3.pid
