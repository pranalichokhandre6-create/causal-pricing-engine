import json
import sys
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

import run_complete_project as runner


class CompleteProjectTests(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)

        self.output = self.root / "output.csv"

        self.output.write_text(
            "id,value\n1,10\n2,20\n",
            encoding="utf-8"
        )

        self.original = self.output.read_bytes()

        self.contract = {
            "type": "csv",
            "columns": ["id", "value"],
            "expected_rows": 2,
            "numeric_columns": ["id", "value"],
            "expected_missing_values": {
                "id": 0,
                "value": 0
            }
        }

        self.stage = {
            "id": "test_stage",
            "script": "dummy.py",
            "outputs": ["output.csv"]
        }

        self.log = self.root / "test.log"

    def validate(self):

        return runner.validate_standalone_artifact(
            self.root,
            "output.csv",
            self.contract
        )

    def execute(self, callback):

        return runner.run_standalone_stage(
            self.root,
            self.stage,
            {"output.csv": self.contract},
            self.log,
            self.root,
            runner=callback
        )

    def assert_restored(self):

        self.assertEqual(
            self.output.read_bytes(),
            self.original
        )

        self.assertEqual(
            list(self.root.glob("stage_backup_*")),
            []
        )

    def test_01_complete_contract_inventory(self):

        config = runner.load_complete_contracts(ROOT)

        self.assertEqual(len(config["stages"]), 12)

        self.assertEqual(
            len(config["standalone_artifacts"]),
            86
        )

        self.assertEqual(
            config["expected_total_artifacts"],
            116
        )

        self.assertEqual(
            len(config["test_suites"]), 14
        )

        self.assertEqual(
            config["expected_total_regression_tests"],
            285
        )

    def test_02_existing_artifacts_validation(self):

        config = runner.load_complete_contracts(ROOT)

        for name, contract in config[
            "standalone_artifacts"
        ].items():

            with self.subTest(artifact=name):

                self.assertTrue(
                    runner.validate_standalone_artifact(
                        ROOT, name, contract
                    )
                )

    def test_03_relative_path_escape_rejected(self):

        with self.assertRaises(ValueError):

            runner.safe_path(
                self.root,
                "../outside.csv"
            )

    def test_04_absolute_path_rejected(self):

        with self.assertRaises(ValueError):

            runner.safe_path(
                self.root,
                str(self.output.resolve())
            )

    def test_05_valid_csv(self):

        self.assertTrue(self.validate())

    def test_06_invalid_schema(self):

        self.output.write_text(
            "id,invalid\n1,10\n2,20\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.validate()

    def test_07_invalid_record_count(self):

        self.output.write_text(
            "id,value\n1,10\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.validate()

    def test_08_missing_value(self):

        self.output.write_text(
            "id,value\n1,\n2,20\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.validate()

    def test_09_invalid_numeric_value(self):

        self.output.write_text(
            "id,value\n1,invalid\n2,20\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.validate()

    def test_10_nonfinite_numeric_value(self):

        self.output.write_text(
            "id,value\n1,inf\n2,20\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            self.validate()

    def test_11_successful_regeneration(self):

        def callback(root, script, log):

            self.output.write_text(
                "id,value\n1,30\n2,40\n",
                encoding="utf-8"
            )

            return 0

        result = self.execute(callback)

        self.assertEqual(result, ["output.csv"])

        self.assertNotEqual(
            self.output.read_bytes(),
            self.original
        )

        self.assertEqual(
            list(self.root.glob("stage_backup_*")),
            []
        )

    def test_12_stale_output_rejected(self):

        def callback(root, script, log):
            return 0

        with self.assertRaisesRegex(
            ValueError, "Stale output"
        ):

            self.execute(callback)

        self.assert_restored()

    def test_13_invalid_output_rollback(self):

        def callback(root, script, log):

            self.output.write_text(
                "invalid,data\n1,20\n",
                encoding="utf-8"
            )

            return 0

        with self.assertRaises(ValueError):

            self.execute(callback)

        self.assert_restored()

    def test_14_missing_output_rollback(self):

        def callback(root, script, log):

            self.output.unlink()

            return 0

        with self.assertRaises(ValueError):

            self.execute(callback)

        self.assert_restored()

    def test_15_process_failure_rollback(self):

        def callback(root, script, log):

            self.output.write_text(
                "corrupted", encoding="utf-8"
            )

            return 7

        with self.assertRaises(ValueError):

            self.execute(callback)

        self.assert_restored()

    def test_16_new_invalid_output_removed(self):

        self.output.unlink()

        def callback(root, script, log):

            self.output.write_text(
                "invalid", encoding="utf-8"
            )

            return 0

        with self.assertRaises(ValueError):

            self.execute(callback)

        self.assertFalse(self.output.exists())

    def test_17_multiple_output_rollback(self):

        second = self.root / "second.csv"

        second.write_bytes(self.original)

        stage = dict(self.stage)

        stage["outputs"] = [
            "output.csv", "second.csv"
        ]

        contracts = {
            "output.csv": self.contract,
            "second.csv": self.contract
        }

        def callback(root, script, log):

            self.output.write_text(
                "id,value\n1,30\n2,40\n",
                encoding="utf-8"
            )

            second.write_text(
                "invalid", encoding="utf-8"
            )

            return 0

        with self.assertRaises(ValueError):

            runner.run_standalone_stage(
                self.root,
                stage,
                contracts,
                self.log,
                self.root,
                runner=callback
            )

        self.assert_restored()

        self.assertEqual(
            second.read_bytes(),
            self.original
        )

    def test_18_atomic_json_reporting(self):

        path = self.root / "status.json"

        runner.write_json_atomic(
            path, {"status": "RUNNING"}
        )

        runner.write_json_atomic(
            path, {"status": "SUCCESS"}
        )

        result = json.loads(
            path.read_text(encoding="utf-8")
        )

        self.assertEqual(
            result["status"], "SUCCESS"
        )

        self.assertEqual(
            list(self.root.glob("*.tmp")),
            []
        )

    def test_19_concurrent_run_lock(self):

        history = self.root / ".complete_project_runs"

        history.mkdir()

        lock = history / "active.lock"

        lock.write_text("existing", encoding="utf-8")

        result = runner.run_complete_project(self.root)

        self.assertEqual(result, 1)

        self.assertEqual(
            lock.read_text(encoding="utf-8"),
            "existing"
        )

    def test_20_preflight_failure_reporting(self):

        with patch.object(
            runner,
            "load_complete_contracts",
            side_effect=ValueError("Controlled preflight failure")
        ):

            result = runner.run_complete_project(self.root)

        self.assertEqual(result, 1)

        history = self.root / ".complete_project_runs"

        report = json.loads(
            (history / "latest.json").read_text(
                encoding="utf-8"
            )
        )

        self.assertEqual(report["status"], "FAILED")

        self.assertEqual(report["stages"], [])

        self.assertEqual(report["validated_artifacts"], 0)

        self.assertFalse(
            (history / "active.lock").exists()
        )

    def test_21_test_count_reconstruction(self):

        self.log.write_text(
            "Ran 5 tests in 0.1s\n\nOK\n",
            encoding="utf-8"
        )

        with patch.object(
            runner, "run_logged", return_value=0
        ):

            result = runner.run_test_suite(
                self.root,
                {
                    "script": "dummy.py",
                    "expected_tests": 5
                },
                self.log
            )

        self.assertEqual(result, 5)

    def test_22_incorrect_test_count_rejected(self):

        self.log.write_text(
            "Ran 4 tests in 0.1s\n\nOK\n",
            encoding="utf-8"
        )

        with patch.object(
            runner, "run_logged", return_value=0
        ):

            with self.assertRaises(ValueError):

                runner.run_test_suite(
                    self.root,
                    {
                        "script": "dummy.py",
                        "expected_tests": 5
                    },
                    self.log
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
