#!/bin/bash
# Night of 2026-11-20 (user instruction): after the B2 splits -> decomposition report -> tube rule -> sweep (4 serial
# jobs side by side). First batch of 4 is timed; STOP (and report) if the projected total for 36 cases > 6 h, if >= 2
# of the first 4 fail, or on a systematic failure (sweep_blades.py exit 3). Rung 3f stays paused; no gas-off control.
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); cd "$ROOT" || exit 1
ST=studies/2026-11_geometry_sweep
echo $$ > $ST/logs/night_sweep.pid
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" | tee -a $ST/logs/run_log.md; }
while [ -f $ST/logs/splits.pid ] && kill -0 "$(cat $ST/logs/splits.pid)" 2>/dev/null; do sleep 30; done
say "night: splits finished; writing the decomposition report"
python3 $ST/scripts/splits_report.py > $ST/logs/splits_report.out 2>&1 && say "results/bridge_splits_report.md written" || say "splits_report.py FAILED (logs/splits_report.out)"
python3 - <<'PY' >> $ST/logs/run_log.md 2>&1
import json, sys
sys.path.insert(0, "scripts/post")
from foamio import ladder_row, append_ladder, REPO
ST = REPO / "studies/2026-11_geometry_sweep"
desc = {"B2": "B1 + v2 hardware (24/54 mm, shaft, hubs, boss, tube r_out 8 mm), surface for 200 mL", "B2a": "B2 without the tube",
        "B2b": "B1 at heights 24/54 only (v2 zones, hub collars)", "B2c": "B2 with the tube outlet at r = 15 mm"}
rows = []
for b, d in desc.items():
    p = ST / f"cases/bridge/{b}/checks.json"
    if not p.exists():
        continue
    c = json.loads(p.read_text())
    note = f"study 2026-11_geometry_sweep; {b}: {d}; P_eps/P_shaft {c['P_ratio']:.3f}; stream-function M {c.get('M_streamfunction', float('nan')):.3f}; {c['status']}"
    for q, v, ref in (("Np_impellerLower", c["Np_lower"], None), ("Np_impellerUpper", c["Np_upper"], None), ("Np_total", c["Np_total"], 1.34)):
        rows.append(ladder_row(f"rungG_bridge_{b}", ST / f"cases/bridge/{b}", q, v, "-", reference=ref, note=note, rpm=300, n_cells=c.get("cells"), iterations=c["iterations"]))
append_ladder(rows, str(REPO / "results/ladder.csv"))
PY
R=$(python3 $ST/scripts/tube_rule.py > $ST/logs/tube_rule.out 2>&1; echo $?)
if [ "$R" != "0" ]; then say "tube rule could not be applied (logs/tube_rule.out): STOP, no sweep"; rm -f $ST/logs/night_sweep.pid; exit 1; fi
ROUT=$(tail -1 $ST/logs/tube_rule.out)
say "tube rule: sweep with the sparge outlet at r = $ROUT m (results/sweep_baseline_rule.md)"
T0=$(date +%s)
python3 $ST/scripts/sweep_blades.py --jobs 4 --first 4 --r-out $ROUT > $ST/logs/sweep_batch1.out 2>&1; RC=$?
T1=$(date +%s)
NF=$(python3 -c "
import csv
r=[x for x in csv.DictReader(open('$ST/results/blade_sweep.csv'))][:]
print(sum(1 for x in r if x['checks_status'].startswith('FAILED')))" 2>/dev/null || echo 4)
PROJ=$(python3 -c "print(f'{($T1-$T0)*9/3600:.2f}')")
say "sweep first batch (4 cases): $(( (T1-T0)/60 )) min wall; projected total for 36 cases ${PROJ} h; failed in batch: $NF; driver rc $RC"
echo "- first batch: $(( (T1-T0)/60 )) min for 4 cases side by side; projected 36 cases: ${PROJ} h; failures: $NF" >> $ST/logs/sweep_timing.md
if [ "$RC" = "3" ] || [ "$NF" -ge 2 ] || python3 -c "import sys; sys.exit(0 if $PROJ > 6 else 1)"; then
    say "sweep STOPPED after the first batch (projection > 6 h, >= 2 failures, or systematic): waiting for the user"
    rm -f $ST/logs/night_sweep.pid; exit 0
fi
say "sweep: continuing with the remaining 32 cases"
python3 $ST/scripts/sweep_blades.py --jobs 4 --skip 4 --r-out $ROUT > $ST/logs/sweep_rest.out 2>&1; RC=$?
say "sweep: all cases finished (driver rc $RC)"
rm -f $ST/logs/night_sweep.pid
