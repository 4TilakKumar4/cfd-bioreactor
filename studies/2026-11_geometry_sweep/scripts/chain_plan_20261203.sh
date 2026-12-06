#!/bin/bash
# Plan of 2026-12-03 (user, 23:09): 1 -> 2 -> 3 -> 4 -> 5, never two 4-rank jobs at once, anything that won't finish by
# 2026-12-04 11:00 is skipped and noted in STATUS.md, a phone alert when each step finishes, a watcher on every run.
#   1 mixing map (done by hand at 23:18, results/mixing_map.md)
#   2 steady sensitivity batch (scripts/sens_20261203.py, started 23:19; this chain waits for it)
#   3 injection-position test: SKIPPED (cannot finish by its own 01:00 limit: >= 6 s of AMI at ~1,950 s per simulated s)
#   4 17/47 mm blade sweep (36 + 3 cases, 200 mL, 300 rpm, 4 serial jobs, watcher per case) -> gp_heights.py
#   5 LaheyKEpsilon gas-off check (cases/rung4iL_gasOffLaheyKEpsilon, 4 ranks, to 1.0 s) -> scripts/post/lahey_check.py
ST=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(cd "$ST/../.." && pwd)
LOG=$ST/logs/run_log.md
END_ALL="2026-12-04 11:00"
echo $$ > "$ST/logs/chain_plan_20261203.pid"
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  plan 2026-12-03 chain: $*" >> "$LOG"; }
note() { say "$*"; "$ST/scripts/notify.sh" "CFD plan: $*" > /dev/null; }
status() { python3 - "$ST/STATUS.md" "$(date '+%Y-%m-%d %H:%M')" "$*" <<'EOF'
import sys
p, t, msg = sys.argv[1:]
s = open(p).read()
m = "<!-- plan 2026-12-03 chain notes -->"
s = s.replace(m, m + f"\n- {t} {msg}", 1) if m in s else s
open(p, "w").write(s)
EOF
}
epoch() { date -j -f '%Y-%m-%d %H:%M' "$1" +%s; }
LIMIT=$(epoch "$END_ALL")

# ---- 2: wait for the steady batch
SPID=$(cat "$ST/logs/sens_20261203.pid")
say "waiting for the steady sensitivity batch (pid $SPID)"
while kill -0 "$SPID" 2>/dev/null; do sleep 60; done
python3 "$ST/scripts/sens_20261203.py" --report > /dev/null 2>&1
SUM=$(python3 - "$ST/results/sensitivities_20261203.json" <<'EOF'
import json, sys
R = json.load(open(sys.argv[1]))
ok = [k for k, v in R.items() if v.get("status") not in (None, "FAILED")]
bad = [k for k, v in R.items() if v.get("status") == "FAILED" or str(v.get("status", "")).startswith("FAILED")]
print(f"{len(ok)} of {len(R)} done" + (f", FAILED: {', '.join(b.split('_')[-1] + ('@17/47' if 'z17' in b else '@24/54') for b in bad)}" if bad else ""))
EOF
)
note "item 2 done (steady sensitivities, $SUM): results/sensitivities_20261203.md"
status "item 2 finished: $SUM; results/sensitivities_20261203.md."

# ---- 3: skipped
note "item 3 (injection-position test) SKIPPED: cannot finish by 01:00 (needs >= 6 s of AMI, ~3.3 h at ~1,950 s per simulated s)"
status "item 3 SKIPPED: the injection-position test could not finish by its 01:00 limit (queue reached at $(date '+%H:%M'); the tracer needs at least 6 s of AMI = ~3.3 h, up to 12 s = ~6.5 h). Waiting for your word on when to run it."

# ---- 4: 17/47 mm sweep
NOW=$(date +%s); EST=$((39 * 1800 / 4 + 900))          # ~0.5 h per case at 4 side by side (24/54 sweep: 4 h 10 min for 36) + start / GP
if [ $((NOW + EST)) -gt $LIMIT ]; then
    note "item 4 (17/47 mm sweep) SKIPPED: projected end $(date -r $((NOW + EST)) '+%H:%M') after $END_ALL"
    status "item 4 SKIPPED: projected end $(date -r $((NOW + EST)) '+%H:%M') is after $END_ALL."
else
    say "item 4: 17/47 mm sweep started (39 cases, 4 serial jobs, watcher per case; projected end $(date -r $((NOW + EST)) '+%H:%M'); no new case after 10:25)"
    status "item 4 started: 17/47 mm blade sweep, 39 cases (cases/sweep_z17_47/), projected end $(date -r $((NOW + EST)) '+%H:%M')."
    ( cd "$ROOT" && caffeinate -dimsu python3 -u "$ST/scripts/sweep_blades.py" --zimp 0.017 0.047 --add 45:1.2:0.15 45:1.2:0.20 45:1.2:0.25 \
        --watch --jobs 4 --deadline 10:25 > "$ST/logs/sweep_z17_47.out" 2>&1 )
    RC=$?
    python3 "$ST/scripts/gp_heights.py" > "$ST/logs/gp_heights.out" 2>&1
    S4=$(python3 - "$ST/results/blade_sweep.csv" "$ST/results/gp_heights.json" <<'EOF'
import csv, json, sys
r = [x for x in csv.DictReader(open(sys.argv[1])) if x.get("height_mm") == "17"]
ok = sum(x["checks_status"].startswith("OK") for x in r); fl = sum(x["checks_status"].startswith("FAILED") for x in r)
sk = sum(x["checks_status"] == "SKIPPED" for x in r)
g = json.load(open(sys.argv[2]))["outputs"]
print(f"{ok} OK, {fl} FAILED, {sk} skipped of {len(r)}; GP LOO RMSE total {g['Np_total']['loo_all']['rmse_pct']:.2f} %, "
      f"lower {g['Np_lower']['loo_all']['rmse_pct']:.2f} %")
EOF
)
    note "item 4 done (17/47 mm sweep, rc $RC): $S4; results/gp_heights.md"
    status "item 4 finished (sweep rc $RC): $S4. results/blade_sweep.csv (height_mm column), results/gp_heights.md."
fi

# ---- 5: LaheyKEpsilon gas-off check (4 ranks; nothing else runs now)
C=$ROOT/cases/rung4iL_gasOffLaheyKEpsilon
NOW=$(date +%s); EST=$((10300 + 1200))                   # 1.0 s at test B's ~9,400-10,300 s per simulated s + set-up / post
if pgrep -x simpleFoam > /dev/null || pgrep -x pimpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    note "item 5 NOT started: a solver is still running"
    status "item 5 NOT started: a solver was still running."
elif [ $((NOW + EST)) -gt $LIMIT ]; then
    note "item 5 (LaheyKEpsilon check) SKIPPED: projected end $(date -r $((NOW + EST)) '+%H:%M') after $END_ALL"
    status "item 5 SKIPPED: projected end $(date -r $((NOW + EST)) '+%H:%M') is after $END_ALL."
else
    cd "$C" || exit 1
    nohup caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 &
    echo $! > run.pid
    say "item 5: LaheyKEpsilon gas-off check started (run.pid $(cat run.pid))"
    status "item 5 started: cases/rung4iL_gasOffLaheyKEpsilon to 1.0 s (4 ranks)."
    sleep 60
    nohup python3 -u "$ST/scripts/watch_run.py" "$C" --driver-pid "$C/run.pid" > "$C/watch.out" 2>&1 &
    say "item 5: watcher started (pid $!)"
    sleep 540
    read -r RATE FIN <<< "$(python3 - "$C/log.reactingTwoPhaseEulerFoam" <<'EOF'
import re, sys, time
t = open(sys.argv[1], errors="replace").read()
ts = [float(x) for x in re.findall(r"^Time = (\S+)", t, re.M)]
ex = [float(x) for x in re.findall(r"ExecutionTime = (\S+) s", t)]
if len(ts) > 20 and len(ex) > 20:
    k = len(ex) // 5
    rate = (ex[-1] - ex[k]) / (ts[min(len(ts), len(ex)) - 1] - ts[k])
    print(f"{rate:.0f} {int(time.time() + (1.0 - ts[-1]) * rate + 900)}")
else:
    print("nan 0")
EOF
)"
    if [ "$RATE" = "nan" ]; then
        note "item 5: could not measure the cost after 10 min (see $C/log.reactingTwoPhaseEulerFoam); run continues, watcher on"
    elif [ "$FIN" -gt "$LIMIT" ]; then
        bash "$ROOT/scripts/stop_rung4.sh" "cases/rung4iL_gasOffLaheyKEpsilon" > /dev/null 2>&1 || kill "$(cat run.pid)"
        note "item 5 STOPPED: cost $RATE s per simulated s, projected end $(date -r $FIN '+%H:%M') after $END_ALL"
        status "item 5 STOPPED after the cost test: $RATE s wall per simulated s, projected end $(date -r $FIN '+%H:%M') after $END_ALL."
    else
        note "item 5: cost $RATE s per simulated s (test B ~9,400); expected end ~$(date -r $FIN '+%H:%M')"
    fi
    while kill -0 "$(cat run.pid)" 2>/dev/null; do sleep 60; done
    say "item 5: Allrun ended; latest time $(ls -d "$C"/[0-9]* 2>/dev/null | xargs -n1 basename | sort -g | tail -1)"
    openfoam -c "reconstructPar -fields '(U.water nut.water k.water)' -newTimes > log.reconstructPar.flowmon 2>&1"
    cd "$ROOT" && python3 scripts/post/flowmon.py cases/rung4iL_gasOffLaheyKEpsilon --name rung4iL_gasOffLaheyKEpsilon \
        --md results/figures/flowmon/rung4iL_gasOffLaheyKEpsilon.md > /dev/null 2>&1; say "item 5: flowmon rc $?"
    V=$(python3 scripts/post/lahey_check.py > /dev/null 2>&1; grep -o 'LaheyKEpsilon \*\*[^*]*\*\*' results/twophase_lahey_check.md | head -1 | tr -d '*')
    note "item 5 done: without gas, $V (results/twophase_lahey_check.md)"
    status "item 5 finished: without gas, $V; results/twophase_lahey_check.md."
fi
say "chain finished"
rm -f "$ST/logs/chain_plan_20261203.pid"
