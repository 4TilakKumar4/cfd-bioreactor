#!/bin/bash
# AMI test (user 2026-11-21, option "check weights, then run"): settle (cap 12 s) -> inject tracer only if settled
# (cap 10 s after injection) -> analyse. Driver: scripts/ami_v2.py
ST=$(cd "$(dirname "$0")/.." && pwd); C=$ST/cases/candidates/th30_t1.5_w0.40_250mL_441rpm_AMI
echo $$ > $ST/logs/ami.pid
python3 $ST/scripts/ami_v2.py settle $C --cap 12 && \
python3 $ST/scripts/ami_v2.py inject $C --tracer-cap 10
python3 $ST/scripts/ami_v2.py analyse $C > $C/analyse.out 2>&1
echo "$(date '+%Y-%m-%d %H:%M:%S')  AMI driver finished" >> $ST/logs/run_log.md
rm -f $ST/logs/ami.pid
