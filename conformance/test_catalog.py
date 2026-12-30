import tempfile
import unittest
from pathlib import Path

from catalog import snapshot, gate, digest, write, read


class BaselineGate(unittest.TestCase):
    def test_raw_reports_missing_mapping_and_skips_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            data, manifest, target, proof, report, headed, headless = [
                root / (name + ".json") for name in ("data", "manifest", "target", "proof", "report", "headed", "headless")
            ]
            feature = lambda name, baseline: {"kind": "feature", "name": name, "status": {"baseline": baseline}}
            write(data, {"features": {"a": feature("A", "high"), "b": feature("B", "low"),
                                      "c": feature("C", False), "old": {"kind": "moved"}}})
            write(manifest, {"version": 1, "data": {"a": ["/a.html"]}})
            commit, wpt = "a" * 40, "b" * 40
            snapshot(data, "test", manifest, wpt, target)
            self.assertEqual(set(read(target)["features"]), {"a", "b"})
            evidence = {"schema": 1, "target_sha256": digest(target), "engine_commit": commit,
                        "wpt_commit": wpt, "features": {"a": {"coverage_review": "approved", "review_reference": "review-a"}}}
            result = [{"test": "/a.html", "status": "PASS", "subtests": []}]
            write(headed, {"run_info": {"headless": False}, "results": result})
            write(headless, {"run_info": {"headless": True}, "results": result})
            def run():
                evidence["reports"] = {"headed": digest(headed), "headless": digest(headless)}
                write(proof, evidence)
                return gate(target, manifest, proof, headed, headless, report, commit)
            self.assertEqual(run(), 1)
            evidence["features"]["b"] = {"additional_tests": ["/b.html"], "coverage_review": "approved", "review_reference": "review-b"}
            result.append({"test": "/b.html", "status": "SKIP", "subtests": []})
            write(headed, {"run_info": {"headless": False}, "results": result})
            write(headless, {"run_info": {"headless": True}, "results": result})
            self.assertEqual(run(), 1)
            result[-1]["status"] = "PASS"
            write(headed, {"run_info": {"headless": False}, "results": result})
            write(headless, {"run_info": {"headless": True}, "results": result})
            self.assertEqual(run(), 0)
            result[-1] = {"test": "/b.html", "status": "OK", "subtests": [{"name": "assertion", "status": "FAIL"}]}
            write(headless, {"run_info": {"headless": True}, "results": result})
            self.assertEqual(run(), 1)

    def test_empty_catalog_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "catalog.json"
            write(path, {"features": {}})
            with self.assertRaises(ValueError):
                snapshot(path, "test", path, "a"*40, Path(d) / "out.json")


if __name__ == "__main__":
    unittest.main()
