#!/bin/bash
# Fetch outlet locations from OpenStreetMap (Overpass API) for the birthday perks map.
# Usage: bash fetch.sh   (run from this folder). Writes osm-sg.json and osm-my.json.
cd "$(dirname "$0")"
EP=(https://overpass-api.de/api/interpreter https://overpass.private.coffee/api/interpreter https://overpass.kumi.systems/api/interpreter)
for cc in sg my; do
  [ -s "osm-$cc.json" ] && grep -q '"elements"' "osm-$cc.json" && { echo "$cc already done"; continue; }
  ok=0
  for try in 1 2 3 4 5 6; do
    ep=${EP[$(( (try-1) % 3 ))]}
    echo "$cc: try $try via $ep"
    code=$(curl -sS -m 960 -A "birthday-perks-map/1.0" -o "osm-$cc.tmp" -w "%{http_code}" --data-urlencode "data@query-$cc.overpassql" "$ep")
    if [ "$code" = "200" ] && grep -q '"elements"' "osm-$cc.tmp" && ! grep -q '"remark": "runtime error' "osm-$cc.tmp"; then mv "osm-$cc.tmp" "osm-$cc.json"; ok=1; break; fi
    echo "  got HTTP $code; waiting"; sleep $(( try * 20 ))
  done
  [ $ok = 1 ] && echo "$cc: saved $(wc -c < osm-$cc.json) bytes" || echo "$cc: FAILED"
done
rm -f osm-*.tmp
