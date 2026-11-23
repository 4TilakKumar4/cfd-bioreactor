#!/bin/sh
# One-line phone notification for this study's runs (ntfy). Usage: scripts/notify.sh "<message>"
# Topic: $NTFY_TOPIC if set, else config/ntfy_topic. Every message sent is also appended to logs/run_log.md.
ST=$(cd "$(dirname "$0")/.." && pwd)
TOPIC=${NTFY_TOPIC:-$(head -1 "$ST/config/ntfy_topic" 2>/dev/null)}
[ -n "$TOPIC" ] || { echo "notify.sh: no topic (config/ntfy_topic or NTFY_TOPIC)" >&2; exit 1; }
[ -n "$1" ] || { echo "usage: notify.sh \"<message>\"" >&2; exit 1; }
MSG=$(printf '%s' "$1" | head -1 | cut -c1-200)
curl -s -o /dev/null -m 30 -d "$MSG" "ntfy.sh/$TOPIC"; rc=$?
echo "$(date '+%Y-%m-%d %H:%M:%S')  ntfy sent (rc $rc): $MSG" >> "$ST/logs/run_log.md"
exit $rc
