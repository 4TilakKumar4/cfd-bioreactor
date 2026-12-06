#!/bin/sh
# Phone notification (ntfy) for this study: thin wrapper around scripts/notify.py (title, priority, tags, event history in
# logs/events.jsonl, line in logs/run_log.md). Old style:  notify.sh "<message>"  (title and priority guessed from the text)
# New style:  notify.sh -t "Title (ASCII)" -p low|default|high|urgent -g tag1,tag2 "message (UTF-8, may be several lines)"
exec python3 "$(dirname "$0")/notify.py" "$@"
