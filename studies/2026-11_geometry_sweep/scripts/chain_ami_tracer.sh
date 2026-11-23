#!/bin/bash
# User 2026-11-22 ~06:15: "sure queue it" -- rerun the AMI tracer after the gas-off control.
# The first tracer phase (6.59-16.59 s) ran without the tracer (controlDict lost the tracerFunctions include; fixed in
# scripts/ami_v2.py). Waits for scripts/chain_gasoff.sh to end, then: inject a new slug at the latest settled-flow time
# (16.5865 s), run to mixed + 2 s (at least 6 s, at most 10 s; ~3-5 h), analyse. First run's results kept as *_run1.
ST=$(cd "$(dirname "$0")/.." && pwd); C=$ST/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI
LOG=$ST/logs/run_log.md
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  th30_t1.5_w0.40_250mL_441rpm_AMI tracer-rerun chain: $*" >> "$LOG"; }

GPID=$(cat "$ST/logs/chain_gasoff.pid")
say "waiting for the gas-off chain (pid $GPID) to end"
while kill -0 "$GPID" 2>/dev/null; do sleep 60; done
sleep 30
if pgrep -x pimpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    say "NOT started: a solver is still running"; "$ST/scripts/notify.sh" "CFD AMI tracer rerun NOT started: a solver is still running"; exit 1
fi
echo $$ > "$ST/logs/ami.pid"
for f in ami.json analyse.out; do [ -f "$C/$f" ] && cp "$C/$f" "$C/${f%.*}_run1.${f##*.}"; done
# watcher: keep its run-log offset, clear the phases of the first run so this one reports started/injected/finished
python3 - "$C/.watch_state.json" "$LOG" <<'EOF'
import json, os, sys
p, log = sys.argv[1], sys.argv[2]
s = json.load(open(p)); s["phases"] = ["settled"]; s["runlog_off"] = os.path.getsize(log)
json.dump(s, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
EOF
nohup python3 -u "$ST/scripts/watch_run.py" "$C" --driver-pid "$ST/logs/ami.pid" > "$ST/logs/watch_AMI_tracer.out" 2>&1 &
echo $! > "$ST/logs/watch_AMI.pid"
say "starting (watch_run pid $(cat "$ST/logs/watch_AMI.pid"))"
python3 "$ST/scripts/ami_v2.py" inject "$C" --tracer-cap 10
say "inject phase rc $?"
python3 "$ST/scripts/ami_v2.py" analyse "$C" > "$C/analyse.out" 2>&1
say "analyse rc $?"
echo "$(date '+%Y-%m-%d %H:%M:%S')  AMI driver finished" >> "$LOG"
rm -f "$ST/logs/ami.pid"
