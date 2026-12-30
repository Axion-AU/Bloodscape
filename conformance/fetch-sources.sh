#!/bin/sh
# Pinned, integrity-verified inputs; no user profile, network testing, or auto-updating.
set -eu
cd "$(dirname "$0")/.."
mkdir -p conformance/out/sources
d=conformance/out/sources
curl -fsSL --retry 2 https://registry.npmjs.org/web-features/-/web-features-3.51.0.tgz -o "$d/web-features.tgz"
python3 - "$d/web-features.tgz" <<'PY'
import base64, hashlib, sys
expected = 'cQ5ukSa2VlHO8aUog12K4oEJhAZwDLSI8yyD+7ig/f6wDDmf8MzbJbpjTga0O22LGuWJ1/EkMkH5Q+8bTdlfrg=='
assert base64.b64encode(hashlib.sha512(open(sys.argv[1], 'rb').read()).digest()).decode() == expected
PY
tar -xOzf "$d/web-features.tgz" package/data.json > "$d/web-features.json"
curl -fsSL --retry 2 https://github.com/web-platform-tests/wpt/releases/download/merge_pr_67250/WEB_FEATURES_MANIFEST-47a6529f76eef245152d83f09df6fa71c71d873c.json.gz -o "$d/wpt.json.gz"
echo "6ac9afe2f544614019d05b39d181884cd9fba1fa159fc382c96d87594820be40  $d/wpt.json.gz" | sha256sum -c -
gzip -dc "$d/wpt.json.gz" > "$d/wpt.json"
python3 conformance/catalog.py snapshot "$d/web-features.json" --version 3.51.0 --wpt-manifest "$d/wpt.json" --wpt-commit 47a6529f76eef245152d83f09df6fa71c71d873c --out "$d/target.json"
cmp conformance/target.json "$d/target.json"
