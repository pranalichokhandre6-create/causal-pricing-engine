import json
import sys
import tempfile
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from project_run_status import read_status, sha256


class ProjectRunStatusTests(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)

        self.history = self.root / ".complete_project_runs"

        self.history.mkdir()

        self.latest = self.history / "latest.json"

        standalone = {
            f"reports/output_{i}.csv": {}
            for i in range(65)
        }

        core = {
            "stage_outputs": {
                "test_stage": [
                    f"output_{i}.csv"
                    for i in range(30)
                ]
            }
        }

        self.raw = [
            "data/raw/products.csv",
            "data/raw/panel.csv",
            "data/raw/truth.csv"
        ]

        config = {
            "standalone_artifacts": standalone,
            "expected_total_artifacts": 95,
            "expected_execution_groups": 6,
            "stages": [{} for _ in range(6)],
            "test_suites": [{} for _ in range(7)],
            "expected_total_regression_tests": 156,
            "raw_datasets": self.raw
        }

        (self.root / "complete_project_contracts.json").write_text(
            json.dumps(config),
            encoding="utf-8"
        )

        (self.root / "validation_contracts.json").write_text(
            json.dumps(core),
            encoding="utf-8"
        )

        names = list(standalone) + [
            "data/processed/" + name
            for name in core["stage_outputs"]["test_stage"]
        ]

        artifacts = {}

        for name in names:

            path = self.root / name

            path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            path.write_text(
                "id,value\\n1,10\\n",
                encoding="utf-8"
            )

            artifacts[name] = {
                "size_bytes": path.stat().st_size,
                "sha256": sha256(path)
            }

        raw_hashes = {}

        for name in self.raw:

            path = self.root / name

            path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            path.write_text(
                "synthetic raw data",
                encoding="utf-8"
            )

            raw_hashes[name] = sha256(path)

        self.report = {
            "status": "SUCCESS",
            "validated_artifacts": 95,
            "tests_passed": 156,
            "raw_datasets_preserved": True,
            "artifacts": artifacts,
            "raw_dataset_sha256": raw_hashes,
            "stages": [
                {"status": "SUCCESS"}
                for _ in range(6)
            ],
            "test_suites": [
                {"status": "SUCCESS"}
                for _ in range(7)
            ]
        }

    def publish(self):

        self.latest.write_text(
            json.dumps(self.report),
            encoding="utf-8"
        )

    def test_01_missing_report(self):

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "NOT_RUN"
        )

    def test_02_active_lock(self):

        (self.history / "active.lock").write_text(
            "1234",
            encoding="utf-8"
        )

        result = read_status(self.root)

        self.assertEqual(
            result["status"],
            "ACTIVE_OR_INTERRUPTED"
        )

    def test_03_failed_execution(self):

        self.report["status"] = "FAILED"

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "FAILED"
        )

        self.assertEqual(
            result["integrity"], "UNVERIFIED"
        )

    def test_04_running_execution(self):

        self.report["status"] = "RUNNING"

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "RUNNING"
        )

    def test_05_malformed_json(self):

        self.latest.write_text(
            "{broken json",
            encoding="utf-8"
        )

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "INVALID_REPORT"
        )

    def test_06_legacy_report(self):

        self.report.pop("raw_dataset_sha256")

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["integrity"], "UNVERIFIED"
        )

    def test_07_successful_fingerprint_verification(self):

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "SUCCESS"
        )

        self.assertEqual(
            result["integrity"], "MATCH"
        )

        self.assertEqual(
            result["checked_artifacts"], 95
        )

        self.assertEqual(
            result["expected_artifacts"], 95
        )

        self.assertEqual(
            result["checked_raw_datasets"], 3
        )

    def test_08_changed_artifact(self):

        self.publish()

        name = next(iter(self.report["artifacts"]))

        (self.root / name).write_text(
            "changed output",
            encoding="utf-8"
        )

        result = read_status(self.root)

        self.assertEqual(
            result["integrity"], "CHANGED"
        )

        self.assertIn(
            name, result["changed_files"]
        )

    def test_09_missing_artifact(self):

        self.publish()

        name = next(iter(self.report["artifacts"]))

        (self.root / name).unlink()

        result = read_status(self.root)

        self.assertEqual(
            result["integrity"], "CHANGED"
        )

        self.assertIn(
            name, result["changed_files"]
        )

    def test_10_changed_raw_dataset(self):

        self.publish()

        name = self.raw[0]

        (self.root / name).write_text(
            "changed raw data",
            encoding="utf-8"
        )

        result = read_status(self.root)

        self.assertEqual(
            result["integrity"], "CHANGED"
        )

        self.assertIn(
            name, result["changed_files"]
        )

    def test_11_incomplete_manifest(self):

        name = next(iter(self.report["artifacts"]))

        self.report["artifacts"].pop(name)

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "INVALID_REPORT"
        )

    def test_12_invalid_execution_status(self):

        self.report["status"] = "UNKNOWN"

        self.publish()

        result = read_status(self.root)

        self.assertEqual(
            result["status"], "INVALID_REPORT"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
