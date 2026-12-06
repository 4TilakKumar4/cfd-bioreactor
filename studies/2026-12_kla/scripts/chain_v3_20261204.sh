#!/bin/bash
# Start the v3 power-number + mixing checks (user 2026-12-04, items 2-3) after the 2026-11 study's injection test ends
# (never two 4-core jobs at once). Then the report. Usage: nohup scripts/chain_v3_20261204.sh &
ST=$(cd "$(dirname "$0")/.." && pwd)
echo $$ > "$ST/logs/chain_v3_20261204.pid"
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  chain v3: $*" >> "$ST/logs/run_log.md"; }
say "waiting for the injection test (studies/2026-11_geometry_sweep/logs/chain_inject_20261204.pid) and any running solver"
while [ -f "$ST/../2026-11_geometry_sweep/logs/chain_inject_20261204.pid" ]; do sleep 60; done
while pgrep -x pimpleFoam > /dev/null || pgrep -x simpleFoam > /dev/null || pgrep -x scalarTransportFoam > /dev/null; do sleep 60; done
say "starting scripts/run_v3_checks.py"
cd "$ST" && caffeinate -dimsu python3 -u scripts/run_v3_checks.py --jobs 4 > logs/run_v3_checks.out 2>&1
say "run_v3_checks.py ended (rc $?)"
rm -f "$ST/logs/chain_v3_20261204.pid"
