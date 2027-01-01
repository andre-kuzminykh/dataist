#!/bin/bash
# Прогоняет страницу в браузере, около минуты. Сначала build.sh. Снимки ложатся в $OUT/shots
T="$(cd "$(dirname "$0")" && pwd)/browser"; export OUT="${OUT:-/tmp/2027-essay}"; mkdir -p "$OUT"
for n in act stress width hash site nojs tabs; do node "$T/$n.js" > "$OUT/$n.log" 2>&1 & done; wait
for n in act stress width hash site nojs tabs; do echo "== $n"; cut -c1-900 "$OUT/$n.log"; done
