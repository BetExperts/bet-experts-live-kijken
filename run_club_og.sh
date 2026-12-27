#!/bin/bash
# Deelafbeeldingen van de clubpagina's verversen (LaunchAgent com.betexperts.clubkaarten, 06:10 en 23:20). Alleen clubs waarvan stand, vorm of programma veranderd is.
cd "$(dirname "$0")" || exit 1
set -a; . ../superodd-agent/.env; set +a
export WEBFLOW_TOKEN="${WEBFLOW_TOKEN:-$WEBFLOW_API_TOKEN}"
echo "$(date '+%d-%m %H:%M')"
exec ../superodd-agent/.venv/bin/python club_og.py "$@"
