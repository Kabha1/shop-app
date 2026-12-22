#!/bin/bash
# Session 14: plays a customer. Asks the shop 5 times a second and counts failed requests.
# Run it in a second terminal: ./watch.sh (stop with Ctrl+C)
ok=0
failed=0
while true; do
code=$(curl -s -o /tmp/shop-page.html -w '%{http_code}' --max-time 2
http://localhost:8080/)
version=$(grep -o 'version [0-9.a-z]*' /tmp/shop-page.html 2>/dev/null | head -1)
if [ "$code" = "200" ]; then ok=$((ok + 1)); else failed=$((failed + 1)); fi
echo "$(date +%T) HTTP $code ${version:-no page} ok=$ok failed=$failed"
sleep 0.2
done
