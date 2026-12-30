#!/bin/bash
# Пересобирает всё после правки текстов и сверяет числа между файлами.
# bash content/2026-itogi/tools/build.sh          копии страниц для просмотра лягут в /tmp/2027-essay
set -e
T="$(cd "$(dirname "$0")" && pwd)"; OUT="${OUT:-/tmp/2027-essay}"; mkdir -p "$OUT/shots"
export PYTHONDONTWRITEBYTECODE=1
python3 "$T/voice.py" | tail -1
python3 "$T/reels.py" > /dev/null
python3 "$T/cues.py"
python3 "$T/consist.py"
python3 "$T/../web/build.py" "$OUT/artifact.html"
python3 "$T/tabs.py" "$OUT/tabs.html"
