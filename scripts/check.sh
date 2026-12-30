#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
blood check
blood lint
blood test
mkdir -p build
blood build -o build/bloodscape
build/bloodscape --version
build/bloodscape --headless bloodscape:fixture > build/fixture.txt
grep -F 'Bloodscape engine' build/fixture.txt
build/bloodscape --dump-dom bloodscape:fixture > build/fixture.json
build/bloodscape --query-tag a bloodscape:fixture > build/query.json
python3 - <<'PYTEST'
import json
d=json.load(open('build/fixture.json'))
ids=json.load(open('build/query.json'))
assert d['nodes'][0]['kind']=='Document'
assert len(ids)==2 and all(d['nodes'][i]['name']=='a' for i in ids)
PYTEST
python3 scripts/smoke-local.py build/bloodscape
python3 -m unittest discover -s conformance -v
if [ "${CHECK_GPU:-0}" = 1 ]; then
  build/bloodscape --screenshot build/fixture.png bloodscape:fixture
  python3 - <<'PY'
from pathlib import Path
p=Path("build/fixture.png")
assert p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n') and p.stat().st_size > 1000
PY
fi
