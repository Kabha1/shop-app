#!/bin/bash
# Homework 14, Part B2: release to one colour safely.
# Usage: ./release.sh green (or: ./release.sh blue)
set -euo pipefail

target="${1:-}"
case "$target" in
  blue) other=green ;;
  green) other=blue ;;
  *) echo "Usage: $0 blue|green"; exit 1 ;;
esac

# 1. Never switch to a colour that is not healthy
# Before anything changes, the script asks the target colour's /health page from inside
# the proxy container, the same network path real users will take. If web-$target does
# not answer, the script stops and changes nothing, so the colour that works stays live.
echo "Checking web-$target ..."
if ! docker compose exec -T proxy wget -qO- "http://web-$target:8000/health"; then
  echo
  echo "web-$target is not healthy. Release stopped: web-$other stays live."
  exit 1
fi
echo

# 2. Make the target live and the other idle
# sed edits nginx.conf in place: the line of the other colour gets a "#" (idle) and the
# line of the target colour loses its "#" (live). It matches the line with or without a
# "#" and with any spaces, so it works whichever colour is live now. This is the same
# "move the #" we did by hand in Labs 39 and 40, but without typing mistakes.
sed -E -i \
  -e "s|^[[:space:]]*#?[[:space:]]*server web-$other:8000;.*|    # server web-$other:8000;   # idle|" \
  -e "s|^[[:space:]]*#?[[:space:]]*server web-$target:8000;.*|    server web-$target:8000;      # live|" \
  proxy/nginx.conf

# 3. Check the new configuration, then reload without dropping connections
# nginx -t tests the edited file first; because of set -e a broken file stops the script
# here and nginx keeps the old configuration. nginx -s reload starts new workers with the
# new file and lets the old workers finish their open requests, so no customer gets an
# error. The last line prints the command for a rollback.
docker compose exec -T proxy nginx -t
docker compose exec -T proxy nginx -s reload
echo "web-$target is live. To roll back: $0 $other"
