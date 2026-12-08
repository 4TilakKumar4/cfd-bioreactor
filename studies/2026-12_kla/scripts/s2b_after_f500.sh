#!/bin/bash
# user 2026-12-07: when F 500 settles (queue_20261207b writes results/bubble_oneway_compare_500.json and reruns S2), rerun
# S2b (F 500 section), S2 again (its tables read S2b's json) and the hub-pocket check (section 5: trapped share at 500 rpm).
# Exits when queue 12-07b finishes either way. No git writes.
cd "$(dirname "$0")/.." || exit 1
until [ -f results/bubble_oneway_compare_500.json ] || grep -q "queue 12-07b finished" logs/queue_20261207b.out 2>/dev/null; do sleep 300; done
sleep 120   # let the queue's s2_bubbles.py rerun finish
if [ -f results/bubble_oneway_compare_500.json ]; then
  nice -n 10 python3 scripts/s2b_breakup.py >> logs/s2b_breakup.out 2>&1
  nice -n 10 python3 scripts/s2_bubbles.py >> logs/s2_bubbles.out 2>&1
fi
W=/private/tmp/claude-501/-Users-saros-research-cfd-bioreactor/4ff5f0b8-667e-4104-ac79-f1c2e9330689/scratchpad/hubchk
[ -d "$W" ] && nice -n 10 python3 scripts/hub_pocket_check.py --work "$W" >> logs/hub_pocket_check.out 2>&1
python3 scripts/notify.py -t "S2, S2b and hub check updated after F 500" -p default -g bubbles \
  "results/s2_bubbles.md (holdup ratio 500/300 headline), results/s2b_breakup.md, results/hub_pocket_geometry_check.md (trapped share by speed)" 2>/dev/null || true
