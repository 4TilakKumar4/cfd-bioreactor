#!/bin/bash
# User 2026-11-22 ~22:00: impeller-height SENSITIVITY TEST. After isolation test B has finished and its report is
# regenerated (scripts/chain_isolationB_ext.sh ends), build and run th30_t1.5_w0.40 at 250 mL / 441 rpm with the impellers
# at 17/47 mm (zones, tube outlet and flow monitors moved with them; same tube rule, clearances, tracer and probes):
#   1. steady MRF (simpleFoam, 3000 it, purgeWrite 0): N_p, M, discharge angles (check_case_v2.py)
#   2. AMI from it (build_ami_v2.py, writeInterval 0.5 s, purgeWrite 0, flow monitors, watcher): cost test 0.1 s ->
#      estimate -> phone message; go ahead only if the expected finish is before 2026-11-23 15:00
#      (expected = settle as long as at 24/54 mm (6.6 s) + tracer to the 12 s cap, tracer phase 4 % dearer, as measured)
#   3. settle (2 % rule, cap 12 s) -> tracer (cap 12 s, 2 s hold, at least 6 s) -> analyse -> side-by-side report
ST=$(cd "$(dirname "$0")/.." && pwd); ROOT=$(cd "$ST/../.." && pwd)
LOG=$ST/logs/run_log.md
ID=th30_t1.5_w0.40_250mL_441rpm_z17_47
C=$ST/cases/candidates/$ID; A=${C}_AMI
DEADLINE="2026-11-23 15:00"
say() { echo "$(date '+%Y-%m-%d %H:%M:%S')  z17/47 AMI chain: $*" >> "$LOG"; }
note() { say "$*"; "$ST/scripts/notify.sh" "CFD z17/47: $*"; }
fail() { python3 "$ST/scripts/errlog.py" "$ID" "$1" --result "chain stopped" > /dev/null 2>&1; note "STOPPED: $1"; exit 1; }

BPID=$(cat "$ST/logs/chain_isolationB_ext.pid")
say "waiting for the isolation B extension chain (pid $BPID) to end"
while kill -0 "$BPID" 2>/dev/null; do sleep 60; done
sleep 30
grep -q "isolation B extension chain: report rc 0" "$LOG" || say "warning: B's report step did not log rc 0 (continuing; check results/twophase_isolation.md)"
if pgrep -x pimpleFoam > /dev/null || pgrep -x simpleFoam > /dev/null || pgrep -f reactingTwoPhaseEulerFoam > /dev/null; then
    fail "a solver is still running; not started"
fi
[ -e "$C" ] && fail "$C exists already; not overwriting"
cd "$ROOT" || exit 1

# ---- 1. steady MRF
say "build + mesh (impellers 17/47 mm)"
python3 "$ST/scripts/build_case_v2.py" --case "$C" --blades ear --theta 30 --t 0.0015 --w 0.40 --rpm 441 --r-out 0.008 \
    --fill-mL 250 --keep-writes --zimp 0.017 0.047 \
    --label "SENSITIVITY TEST of impeller heights (17/47 mm): candidate th30_t1.5_w0.40 at 250 mL, 441 rpm" > "$C.build.out" 2>&1 \
    || fail "build failed (see $C.build.out)"
mv "$C.build.out" "$C/build.out"
python3 "$ST/scripts/mesh_v2.py" "$C" --passes 4 > "$C/mesh_v2.out" 2>&1 || fail "meshing / volume failed: $(tail -1 "$C/mesh_v2.out")"
say "$(tail -1 "$C/mesh_v2.out")"
python3 "$ST/scripts/mesh_quality_v2.py" "$C" --id "$ID" > "$C/mesh_quality.out" 2>&1
FLAG=$(grep '^flag ' "$C/mesh_quality.out" | awk '{print $2}')
say "mesh $FLAG $(grep '^flag_reasons' "$C/mesh_quality.out" | cut -c26-)"
[ "$FLAG" = "FAIL" ] && fail "mesh FAIL: $(grep '^flag_reasons' "$C/mesh_quality.out" | cut -c26-)"
say "steady MRF run started (simpleFoam, 3000 iterations; ~30 min at 24/54 mm)"
( cd "$C" && caffeinate -dimsu openfoam ./Allrun > run.out 2>&1 ) || fail "steady Allrun failed"
python3 "$ST/scripts/mesh_quality_v2.py" "$C" --id "$ID" --yplus > "$C/mesh_quality.out" 2>&1
python3 "$ST/scripts/check_case_v2.py" "$C" --id "$ID" > "$C/checks.out" 2>&1
STS=$(grep '^status' "$C/checks.out" | awk '{print $2}')
NP=$(python3 -c "import json;d=json.load(open('$C/checks.json'));print(f\"N_p {d['Np_total']:.3f} (lower {d['Np_lower']:.3f}, upper {d['Np_upper']:.3f}); M {d['M_streamfunction']:.3f}; discharge {d['discharge_angle_lower_deg']:.0f}/{d['discharge_angle_upper_deg']:.0f} deg\")" 2>/dev/null)
note "steady MRF done, checks $STS: $NP (24/54 mm: N_p 1.337, M 0.872, discharge 64/-3 deg)"
case "$STS" in FAILED*) python3 "$ST/scripts/errlog.py" "$ID" "steady checks failed: $(grep '^fails' "$C/checks.out" | cut -c30-)" --result "AMI continues from it; flagged" > /dev/null;; esac

# ---- 2. AMI case, cost test, estimate, decision
python3 "$ST/scripts/build_ami_v2.py" "$C" --write-interval 0.5 > "$C/build_ami.out" 2>&1 || fail "build_ami_v2 failed"
( cd "$A" && openfoam ./Allrun.pre > allrunpre.out 2>&1 ) || fail "AMI Allrun.pre failed (see allrunpre.out)"
say "AMI case ready; cost test to 0.1 s"
python3 "$ST/scripts/ami_v2.py" test "$A" --end 0.1 > "$A/ami_test.out" 2>&1 || fail "AMI cost test failed (see ami_test.out)"
read -r COST OK FIN WORST <<< "$(python3 - "$A/test.json" "$DEADLINE" <<'EOF'
import json, sys, time
from datetime import datetime, timedelta
j = json.load(open(sys.argv[1]))
c = j["wall_s_per_sim_s"]
bad = j["rc"] != 0 or j["fatal"] or j["nan"] or not (c == c)
exp_s = c * (6.6 + 1.04 * 12.0) + 600            # settle as at 24/54 mm + tracer to the cap + start-ups / analysis
worst_s = c * (12.0 + 1.04 * 12.0) + 600         # settle also to its 12 s cap
now = datetime.now()
fin, worst = now + timedelta(seconds=exp_s), now + timedelta(seconds=worst_s)
ok = (not bad) and fin <= datetime.strptime(sys.argv[2], "%Y-%m-%d %H:%M")
print(f"{c:.0f} {'yes' if ok else 'no'} {fin:%H:%M} {worst:%d-%H:%M}")
EOF
)"
CO=$(python3 -c "import json;j=json.load(open('$A/test.json'));print(f\"max Co {j['Co_max']:.2f}; AMI weights {j['ami_source_min']:.3f}-{j['ami_source_max']:.3f}\")" 2>/dev/null)
if [ "$OK" != "yes" ]; then
    note "AMI NOT started: cost $COST s per simulated s ($CO); expected finish $FIN, worst case $WORST (day-hh:mm) -- after $DEADLINE or test failed. Waiting for your word."
    exit 0
fi
echo $$ > "$ST/logs/ami_z17.pid"
nohup python3 -u "$ST/scripts/watch_run.py" "$A" --driver-pid "$ST/logs/ami_z17.pid" > "$ST/logs/watch_AMI_z17.out" 2>&1 &
echo $! > "$ST/logs/watch_AMI_z17.pid"
say "watcher started (pid $(cat "$ST/logs/watch_AMI_z17.pid"))"
note "AMI cost $COST s per simulated s ($CO; 24/54 mm: 1870). Expected finish ~$FIN (settle 6.6 s + tracer to the 12 s cap), worst case $WORST (day-hh:mm) if the settle also runs to 12 s. Before $DEADLINE: going ahead."

# ---- 3. settle -> tracer -> analyse -> report
caffeinate -dimsu python3 "$ST/scripts/ami_v2.py" settle "$A" --cap 12
say "settle phase rc $?"
python3 - "$A/case.json" "$COST" <<'EOF' >> "$LOG"
import json, sys, time
from datetime import datetime, timedelta
j = json.load(open(sys.argv[1])); s = j["settle"]; c = float(sys.argv[2])
fin = datetime.now() + timedelta(seconds=c * 1.04 * 12 + 300)
print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  z17/47 AMI chain: settled {s['settled']} at t = {s['t_written']:.2f} s; "
      f"tracer to at most 12 s ends by ~{fin:%H:%M}")
EOF
"$ST/scripts/notify.sh" "CFD z17/47: $(tail -1 "$LOG" | cut -c22-)"
caffeinate -dimsu python3 "$ST/scripts/ami_v2.py" inject "$A" --tracer-cap 12
say "inject phase rc $?"
python3 "$ST/scripts/ami_v2.py" analyse "$A" > "$A/analyse.out" 2>&1
say "analyse rc $?"
echo "$(date '+%Y-%m-%d %H:%M:%S')  AMI driver finished" >> "$LOG"
rm -f "$ST/logs/ami_z17.pid"
python3 "$ST/scripts/ami_heights_report.py" > "$A/heights_report.out" 2>&1
say "side-by-side report rc $? (results/ami_heights_sensitivity.md)"
"$ST/scripts/notify.sh" "CFD z17/47 AMI done; results/ami_heights_sensitivity.md written"
say "chain finished"
