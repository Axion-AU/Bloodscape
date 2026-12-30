#!/usr/bin/env python3
"""Lock the Baseline target and gate raw WPT results in both execution modes.

This development-only tool never runs page code or substitutes another browser.
Future Bloodscape WebDriver integration must produce the raw WPT reports.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8")


def mapping(path: Path) -> dict[str, list[str]]:
    manifest = read(path)
    if manifest.get("version") != 1 or not isinstance(manifest.get("data"), dict):
        raise ValueError("Invalid WEB_FEATURES_MANIFEST schema")
    return manifest["data"]


def snapshot(data_path: Path, version: str, wpt_path: Path, wpt_commit: str, out: Path):
    data = read(data_path)
    if not isinstance(data.get("features"), dict) or not data["features"]:
        raise ValueError("Empty or invalid upstream feature catalog")
    if not re.fullmatch("[0-9a-f]{40}", wpt_commit):
        raise ValueError("Full WPT commit required")
    wpt = mapping(wpt_path)
    entries = {}
    for key, feature in sorted(data["features"].items()):
        status = feature.get("status", {})
        if feature.get("kind") != "feature" or status.get("baseline") not in ("high", "low"):
            continue
        entries[key] = {
            "name": feature["name"],
            "baseline": status["baseline"],
            "wpt_variants": len(set(wpt.get(key, []))),
        }
    if not entries:
        raise ValueError("No Baseline features found; refusing empty target")
    target = {
        "schema": 1,
        "upstream": "web-features",
        "version": version,
        "source_sha256": digest(data_path),
        "wpt_commit": wpt_commit,
        "wpt_manifest_sha256": digest(wpt_path),
        "features": entries,
    }
    write(out, target)
    counts = Counter(v["baseline"] for v in entries.values())
    mapped = sum(v["wpt_variants"] > 0 for v in entries.values())
    tests = {case for key in entries for case in wpt.get(key, [])}
    print(f"Target locked: {len(entries)} ({counts['high']} widely, {counts['low']} newly available); "
          f"{mapped} mapped, {len(entries)-mapped} unmapped; {len(tests)} unique WPT variants")


def report_index(path: Path) -> dict[str, bool]:
    """Consume wptreport JSON. No result, skip, timeout, error, or duplicate can pass."""
    report = read(path)
    if not isinstance(report.get("results"), list) or not report["results"]:
        raise ValueError(f"Empty or invalid wptreport: {path}")
    index = {}
    for result in report["results"]:
        case = result.get("test")
        if not isinstance(case, str) or not case.startswith("/") or case in index:
            raise ValueError(f"Invalid or duplicate WPT test variant: {case}")
        subtests = result.get("subtests", [])
        unique = len(set(s.get("name") for s in subtests)) == len(subtests)
        # WPT reftests use PASS; testharness uses OK and per-subtest PASS.
        # A harness OK with zero checks is refused rather than counted optimistically.
        status = result.get("status")
        index[case] = (
            status in ("PASS", "OK")
            and (status != "OK" or bool(subtests))
            and unique
            and all(s.get("status") == "PASS" for s in subtests)
        )
    return index


def gate(target_path: Path, manifest_path: Path, review_path: Path,
         headed_path: Path, headless_path: Path, output: Path, engine_commit: str):
    target = read(target_path)
    review = read(review_path)
    if target.get("schema") != 1 or not target.get("features"):
        raise ValueError("Invalid/empty target")
    if digest(manifest_path) != target.get("wpt_manifest_sha256"):
        raise ValueError("WPT manifest differs from locked target")
    if review.get("schema") != 1 or review.get("target_sha256") != digest(target_path):
        raise ValueError("Coverage review does not match locked target")
    if not re.fullmatch("[0-9a-f]{40}", engine_commit) or review.get("engine_commit") != engine_commit:
        raise ValueError("Evidence does not match requested full engine commit")
    if review.get("wpt_commit") != target["wpt_commit"]:
        raise ValueError("Evidence uses a different WPT revision")
    modes = {"headed": headed_path, "headless": headless_path}
    mode_proof = review.get("reports", {})
    indexes = {}
    for mode, path in modes.items():
        if mode_proof.get(mode) != digest(path):
            raise ValueError(f"{mode} WPT report differs from reviewed evidence")
        indexes[mode] = report_index(path)
    if digest(headed_path) == digest(headless_path):
        raise ValueError("Headed and headless reports must be from distinct runs")
    records = review.get("features", {})
    if set(records) - set(target["features"]):
        raise ValueError("Evidence contains unknown feature IDs")
    wpt = mapping(manifest_path)
    failures = {}
    for key, feature in target["features"].items():
        item = records.get(key, {})
        upstream = set(wpt.get(key, []))
        if len(upstream) != feature["wpt_variants"]:
            raise ValueError(f"Feature mapping changed: {key}")
        extra = item.get("additional_tests", [])
        if not isinstance(extra, list) or any(not isinstance(case, str) or not case.startswith("/") for case in extra):
            failures[key] = "invalid supplemental tests"
            continue
        required = upstream | set(extra)
        if not required:
            failures[key] = "no mapped or supplemental test cases"
        elif item.get("coverage_review") != "approved" or not item.get("review_reference"):
            failures[key] = "coverage not independently reviewed against specification"
        else:
            missing = {mode: sum(not index.get(case, False) for case in required)
                       for mode, index in indexes.items()}
            if any(missing.values()):
                failures[key] = {"unverified_cases": missing}
    report = {
        "target_sha256": digest(target_path),
        "target_version": target["version"],
        "engine_commit": engine_commit,
        "wpt_commit": target["wpt_commit"],
        "total": len(target["features"]),
        "verified": len(target["features"]) - len(failures),
        "failures": failures,
        "passed": not failures,
    }
    write(output, report)
    print(f"Verified {report['verified']}/{report['total']} target features across both modes")
    return 0 if report["passed"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    snap = sub.add_parser("snapshot")
    snap.add_argument("catalog", type=Path)
    snap.add_argument("--version", required=True)
    snap.add_argument("--wpt-manifest", type=Path, required=True)
    snap.add_argument("--wpt-commit", required=True)
    snap.add_argument("--out", type=Path, required=True)
    check = sub.add_parser("gate")
    check.add_argument("target", type=Path)
    check.add_argument("manifest", type=Path)
    check.add_argument("review", type=Path)
    check.add_argument("--headed", type=Path, required=True)
    check.add_argument("--headless", type=Path, required=True)
    check.add_argument("--commit", required=True)
    check.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "snapshot":
        snapshot(args.catalog, args.version, args.wpt_manifest, args.wpt_commit, args.out)
        return 0
    return gate(args.target, args.manifest, args.review, args.headed, args.headless,
                args.out, args.commit)


if __name__ == "__main__":
    sys.exit(main())
