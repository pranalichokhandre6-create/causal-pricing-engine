from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory

import json
import subprocess
import sys
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from pipeline_validation import (
    ValidationError,
    execute_validated_stage,
    load_contracts,
    validate_csv,
    validate_output_values,
    validate_pipeline_preflight,
    validate_raw_datasets,
    validate_stage_outputs
)


class PipelineValidationTests(unittest.TestCase):

    def setUp(self):

        self.temp = TemporaryDirectory()

        self.root = Path(self.temp.name)

        self.folder = self.root / "data/processed"

        self.folder.mkdir(parents=True)

        self.addCleanup(self.temp.cleanup)

        self.contract = {
            "columns": ["id", "value"],
            "types": {
                "id": "integer",
                "value": "number"
            },
            "unique_key": ["id"],
            "expected_rows": 2
        }

        self.path = self.folder / "test.csv"

        self.old = b"id,value\n1,10.0\n2,20.0\n"

        self.new = b"id,value\n1,30.0\n2,40.0\n"

        self.path.write_bytes(self.old)

        self.script = "test_stage.py"

        self.contracts = {
            "stage_outputs": {
                self.script: ["test.csv"]
            },
            "processed_csv": {
                "test.csv": self.contract
            }
        }

    def success_result(self):

        return SimpleNamespace(returncode=0)

    def execute(self, runner):

        return execute_validated_stage(
            self.root,
            self.script,
            self.contracts,
            sys.executable,
            runner=runner
        )

    def require_no_backups(self):

        self.assertEqual(
            list(self.folder.glob(".pipeline_backup_*")),
            []
        )

    def test_01_valid_csv(self):

        result = validate_csv(
            self.path,
            self.contract
        )

        self.assertEqual(result.shape, (2, 2))

    def test_02_missing_file(self):

        self.path.unlink()

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_03_missing_column(self):

        self.path.write_text(
            "id\n1\n2\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_04_unexpected_column(self):

        self.path.write_text(
            "id,value,extra\n1,10,1\n2,20,2\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_05_missing_value(self):

        self.path.write_text(
            "id,value\n1,10.0\n2,\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_06_non_finite_value(self):

        self.path.write_text(
            "id,value\n1,10.0\n2,inf\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_07_invalid_data_type(self):

        self.path.write_text(
            "id,value\n1,10.0\n2,invalid\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_08_duplicate_record_key(self):

        self.path.write_text(
            "id,value\n1,10.0\n1,20.0\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_09_invalid_observation_count(self):

        self.path.write_text(
            "id,value\n1,10.0\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, self.contract)

    def test_10_invalid_category_counts(self):

        contract = {
            "columns": ["id", "category"],
            "types": {
                "id": "integer",
                "category": "string"
            },
            "unique_key": ["id"],
            "expected_rows": 2,
            "category_counts": {
                "Electronics": 1,
                "Fashion": 1
            }
        }

        self.path.write_text(
            "id,category\n1,Fashion\n2,Fashion\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValidationError):

            validate_csv(self.path, contract)

    def test_11_invalid_probability(self):

        frame = pd.DataFrame({
            "propensity_score": [0.2, 1.2]
        })

        with self.assertRaises(ValidationError):

            validate_output_values(
                "dml_propensity_scores.csv",
                frame
            )

    def test_12_invalid_scm_weights(self):

        frame = pd.DataFrame({
            "category": ["Electronics", "Electronics"],
            "weight": [0.2, 0.3]
        })

        with self.assertRaises(ValidationError):

            validate_output_values(
                "scm_optimized_weights.csv",
                frame
            )

    def test_13_successful_stage_publication(self):

        def runner(*args, **kwargs):

            self.path.write_bytes(self.new)

            return self.success_result()

        validated = self.execute(runner)

        self.assertIn("test.csv", validated)

        self.assertEqual(
            self.path.read_bytes(),
            self.new
        )

        self.require_no_backups()

    def test_14_stale_output_rejected(self):

        def runner(*args, **kwargs):

            return self.success_result()

        with self.assertRaisesRegex(
            ValidationError,
            "not regenerated"
        ):

            self.execute(runner)

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.require_no_backups()

    def test_15_invalid_output_rollback(self):

        def runner(*args, **kwargs):

            self.path.write_text(
                "id,value\n1,invalid\n2,20\n",
                encoding="utf-8"
            )

            return self.success_result()

        with self.assertRaises(ValidationError):

            self.execute(runner)

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.require_no_backups()

    def test_16_missing_output_rollback(self):

        def runner(*args, **kwargs):

            self.path.unlink()

            return self.success_result()

        with self.assertRaises(ValidationError):

            self.execute(runner)

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.require_no_backups()

    def test_17_process_failure_rollback(self):

        def runner(*args, **kwargs):

            self.path.write_bytes(self.new)

            raise subprocess.CalledProcessError(
                1, ["test_stage.py"]
            )

        with self.assertRaises(
            subprocess.CalledProcessError
        ):

            self.execute(runner)

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.require_no_backups()

    def test_18_invalid_new_output_removed(self):

        self.path.unlink()

        def runner(*args, **kwargs):

            self.path.write_text(
                "invalid\n1\n",
                encoding="utf-8"
            )

            return self.success_result()

        with self.assertRaises(ValidationError):

            self.execute(runner)

        self.assertFalse(self.path.exists())

        self.require_no_backups()

    def test_19_multi_file_stage_rollback(self):

        second = self.folder / "second.csv"

        second.write_bytes(self.old)

        self.contracts["stage_outputs"][
            self.script
        ].append("second.csv")

        self.contracts["processed_csv"][
            "second.csv"
        ] = self.contract

        def runner(*args, **kwargs):

            self.path.write_bytes(self.new)

            second.write_text(
                "id,value\n1,invalid\n2,20\n",
                encoding="utf-8"
            )

            return self.success_result()

        with self.assertRaises(ValidationError):

            self.execute(runner)

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.assertEqual(
            second.read_bytes(),
            self.old
        )

        self.require_no_backups()

    def test_20_bootstrap_failure_report_preserved(self):

        script = "dml/dml_bootstrap_inference.py"

        report_name = "dml_bootstrap_run_report.json"

        report_path = self.folder / report_name

        report_path.write_text(
            json.dumps({"status": "SUCCESS"}),
            encoding="utf-8"
        )

        self.contracts["stage_outputs"] = {
            script: ["test.csv", report_name]
        }

        failure = {
            "status": "FAILED",
            "result_published": False,
            "fatal_error": "Controlled failure"
        }

        def runner(*args, **kwargs):

            self.path.write_bytes(self.new)

            report_path.write_text(
                json.dumps(failure),
                encoding="utf-8"
            )

            raise subprocess.CalledProcessError(
                1, [script]
            )

        with self.assertRaises(
            subprocess.CalledProcessError
        ):

            execute_validated_stage(
                self.root,
                script,
                self.contracts,
                sys.executable,
                runner=runner
            )

        self.assertEqual(
            self.path.read_bytes(),
            self.old
        )

        self.assertEqual(
            json.loads(
                report_path.read_text(
                    encoding="utf-8"
                )
            ),
            failure
        )

        self.require_no_backups()

    def test_21_valid_project_raw_datasets(self):

        contracts = load_contracts(ROOT)

        summary = validate_raw_datasets(
            ROOT,
            contracts
        )

        self.assertEqual(summary["products"], 100)

        self.assertEqual(
            summary["panel_observations"],
            146000
        )

        self.assertEqual(
            summary["direct_observations"],
            2520
        )

        self.assertEqual(
            summary["spillover_observations"],
            7560
        )

    def test_22_valid_project_stage_outputs(self):

        contracts = load_contracts(ROOT)

        count = 0

        for script in contracts["stage_outputs"]:

            count += len(
                validate_stage_outputs(
                    ROOT,
                    script,
                    contracts
                )
            )

        self.assertEqual(count, 30)

    def test_23_missing_preflight_script(self):

        contracts = {
            "stage_outputs": {
                "missing.py": []
            },
            "processed_csv": {},
            "additional_artifacts": {}
        }

        with self.assertRaisesRegex(
            ValidationError,
            "Missing analysis script"
        ):

            validate_pipeline_preflight(
                self.root,
                ["missing.py"],
                contracts
            )

    def test_24_incorrect_pipeline_order(self):

        contracts = {
            "stage_outputs": {
                "first.py": [],
                "second.py": []
            }
        }

        with self.assertRaisesRegex(
            ValidationError,
            "stage order"
        ):

            validate_pipeline_preflight(
                self.root,
                ["second.py", "first.py"],
                contracts
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
