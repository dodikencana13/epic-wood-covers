#!/bin/sh
# Install the cover-watchdog cron job (run once on the machine that hosts the repo).
# If crontab is unavailable, prints the line to add manually via `crontab -e`.
set -e
DIR="$(cd "$(dirname "$0")/.." && pwd)"
LINE="0 * * * * cd $DIR && /usr/bin/python3 tools/ensure_covers.py --quiet >> logs/ensure_covers.log 2>&1"
if command -v crontab >/dev/null 2>&1; then
    (crontab -l 2>/dev/null | grep -v "tools/ensure_covers.py"; echo "$LINE") | crontab -
    echo "Cron job installed. Current crontab:"
    crontab -l
else
    echo "crontab not found on this machine. Add this line manually with 'crontab -e':"
    echo "$LINE"
fi
