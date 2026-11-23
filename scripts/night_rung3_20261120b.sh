#!/bin/bash
# 2026-11-20, part b: replaces the rest of scripts/night_rung3_20261120.sh after the rung 3f AMI result
# (torque flat for 10 revolutions, then rising 20-30 % from 2 to 5.2 s). One run at a time, nothing else alongside.
#   1. cases/rung3t_cylindrical  already running (started by part a at 13:54); its endTime was raised from 2.8 to 6 s
#                                while it ran (runTimeModifiable). Wait for it, then reconstruct all new times.
#   2. cases/rung3t_staircase    finished 2.8 s in part a; restart from 2.8 to 6 s (startFrom latestTime).
#   3. cases/rung3f_ambrBladesAMI  extend from 6 s to 16 s (startFrom latestTime, same settings; ~3.5 h).
#   then: rung3t_report.py, rung3f_long.py --csv.
# Pre-approved: up to 3 h per run (rung 3f: ~3.5 h, asked for explicitly). For the rung 3t runs a cost check projects
# the run to endTime; if > 3 h, maxCo is raised to 2 (runTimeModifiable) and that is logged.
# Start (from the repo root):  nohup caffeinate -dimsu bash scripts/night_rung3_20261120b.sh > cases/night_rung3b.out 2>&1 &
# Stop one run: bash scripts/stop_rung4.sh cases/<case> (the driver moves on). Stop everything: kill the driver
# (kill $(cat cases/night_rung3.pid)), then stop the running case the same way.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 1
echo $$ > cases/night_rung3.pid
LOG=cases/night_rung3.log
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
note() { echo "- $(date '+%Y-%m-%d %H:%M') $2" >> "cases/$1/STATUS.md"; }

solver_run() {   # case, shell command (inside the openfoam launcher, in the case folder)
    ( cd "cases/$1" && exec openfoam -c "$2" ) > "cases/$1/run.out" 2>&1 &
    echo $! > "cases/$1/run.pid"
}
wait_pid() { while kill -0 "$1" 2>/dev/null; do sleep 30; done; }
reconstruct_new() { ( cd "cases/$1" && openfoam -c 'reconstructPar -newTimes > log.reconstructPar.newTimes 2>&1' ); }
ended() { tail -5 "cases/$1/log.pimpleFoam" | grep -q '^End'; }

cost_check() {   # case, t0: after the solver has advanced 0.01 s past t0 (and 20 steps), project to endTime
    python3 - "$1" "$2" <<'EOF'
import os, re, sys, time
from pathlib import Path
case, t0 = Path("cases") / sys.argv[1], float(sys.argv[2])
log, pid = case / "log.pimpleFoam", int((case / "run.pid").read_text())
cd = case / "system" / "controlDict"
t_end = float(re.search(r"^endTime\s+(\S+);", cd.read_text(), re.M).group(1))
def alive():
    try: os.kill(pid, 0); return True
    except OSError: return False
while True:
    time.sleep(20)
    txt = log.read_text(errors="replace") if log.exists() else ""
    pairs = [(float(a), float(b)) for a, b in re.findall(r"^Time = (\S+).*?^ExecutionTime = \S+ s\s+ClockTime = (\S+) s", txt, re.M | re.S)]
    if len(pairs) > 40 and pairs[-1][0] >= t0 + 0.01:
        break
    if not alive():
        print("solver ended before the cost check"); sys.exit(0)
a, b = pairs[10], pairs[-1]
cost = (b[1] - a[1]) / (b[0] - a[0])
proj = cost * (t_end - b[0]) / 3600
co = re.findall(r"^Courant Number mean: \S+ max: (\S+)", txt, re.M)
msg = (f"cost check t {a[0]:.4f}->{b[0]:.4f} s: {cost:.0f} s wall per simulated s (max Co {float(co[-1]):.2f}); "
       f"projected {proj:.2f} h for the remaining {t_end - b[0]:.2f} s to {t_end:g} s")
if proj > 3.0:
    cd.write_text(re.sub(r"^maxCo\s+\S+;.*$", "maxCo           2;              // RAISED from 1 by the cost check: maxCo 1 projected > 3 h",
                         cd.read_text(), flags=re.M))
    msg += " > 3 h -> maxCo raised to 2 (pre-approved fallback)"
else:
    msg += " <= 3 h -> maxCo stays 1"
print(msg)
EOF
}

say "part b start (driver scripts/night_rung3_20261120b.sh): rung3t runs extended to 6 s, then rung 3f 6 -> 16 s"

# ---------- 1. rung3t_cylindrical (already running) ----------
C=rung3t_cylindrical
P=$(cat cases/$C/run.pid)
say "$C: endTime raised 2.8 -> 6 s while running (pid $P); waiting"
note $C "endTime raised from 2.8 to 6 s while running (runTimeModifiable), to cover the 2-5.2 s window of the rung 3f torque rise"
wait_pid "$P"
tl=$(grep '^Time =' cases/$C/log.pimpleFoam | tail -1)
if ended $C; then say "$C: finished ($tl)"; note $C "run finished ($tl)"; else say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl)"; fi
reconstruct_new $C; say "$C: reconstructPar -newTimes done"

# ---------- 2. rung3t_staircase: restart 2.8 -> 6 s ----------
C=rung3t_staircase
say "$C: restart from 2.8 s to 6 s (4 ranks, maxCo 1)"
note $C "restart from 2.8 s to 6 s (startFrom latestTime, maxCo 1, 4 ranks), driver scripts/night_rung3_20261120b.sh"
solver_run $C './Allrun'
msg=$(cost_check $C 2.8); say "$C: $msg"; note $C "$msg"
wait_pid "$(cat cases/$C/run.pid)"
tl=$(grep '^Time =' cases/$C/log.pimpleFoam | tail -1)
if ended $C; then say "$C: finished ($tl)"; note $C "run finished ($tl)"; else say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl)"; fi
reconstruct_new $C; say "$C: reconstructPar -newTimes done"

python3 scripts/post/rung3t_report.py > cases/rung3t_report.log 2>&1 && say "rung3t_report.py -> results/rung3t_report.md" \
    || say "rung3t_report.py FAILED (see cases/rung3t_report.log)"

# ---------- 3. rung 3f AMI: 6 -> 16 s ----------
C=rung3f_ambrBladesAMI
sed -i '' 's|^endTime .*|endTime         16.0;           // EXTENDED 2026-11-20 from 6 s (30 rev) to 16 s (80 rev): torque had not settled|' cases/$C/system/controlDict
say "$C: restart from 6 s to 16 s (4 ranks, same settings; ~3.5 h at 1,266 s per simulated s)"
note $C "restart from 6 s to 16 s (startFrom latestTime, same settings, 4 ranks; ~3.5 h expected), driver scripts/night_rung3_20261120b.sh"
solver_run $C 'n=1; while [ -f log.pimpleFoam.$n ]; do n=$((n+1)); done; mv log.pimpleFoam log.pimpleFoam.$n; mpirun -np 4 pimpleFoam -parallel -decomposeParDict system/decomposeParDict.mac4 > log.pimpleFoam 2>&1; reconstructPar -newTimes > log.reconstructPar 2>&1'
wait_pid "$(cat cases/$C/run.pid)"
tl=$(grep '^Time =' cases/$C/log.pimpleFoam | tail -1)
if ended $C; then
    say "$C: finished ($tl)"; note $C "run finished ($tl)"
else
    say "$C: solver did NOT end normally ($tl)"; note $C "solver did not end normally ($tl); see log.pimpleFoam"
fi
python3 scripts/post/rung3f_long.py --csv > cases/$C/log.rung3f_long 2>&1 && say "$C: rung3f_long.py -> results/rung3f_long_report.md" \
    || say "$C: rung3f_long.py FAILED (see cases/$C/log.rung3f_long)"
say "night end (part b)"
rm -f cases/night_rung3.pid
