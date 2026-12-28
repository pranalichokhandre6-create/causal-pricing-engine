import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline_validation import (
    load_contracts,
    validate_pipeline_preflight,
    validate_stage_outputs,
    validate_png,
    file_signature
)

from run_analysis_pipeline import SCRIPTS

ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def safe_path(root, relative):
    root = Path(root).resolve()
    relative = Path(relative)

    require(
        not relative.is_absolute()
        and ".." not in relative.parts,
        f"Invalid relative path: {relative}"
    )

    path = (root / relative).resolve()

    require(
        path.is_relative_to(root),
        f"Path escapes project root: {relative}"
    )

    return path


def load_complete_contracts(root):

    path = Path(root) / "complete_project_contracts.json"

    config = json.loads(path.read_text(encoding="utf-8"))

    require(
        config["schema_version"] == 1,
        "Invalid contract version."
    )

    require(
        config["raw_data_generation_enabled"] is False,
        "Raw data generation is disabled."
    )

    order = [
        "eda",
        "core_pipeline",
        "scm_diagnostics",
        "dml_diagnostics",
        "spillover",
        "dowhy",
        "ate_cate",
        "direct_dowhy",
        "pricing_scenario",
        "market_scm",
        "extended_dml",
        "assignment_diagnostics",
    ]

    require(
        [s["id"] for s in config["stages"]] == order,
        "Invalid execution order."
    )

    require(
        len(config["stages"])
        == config["expected_execution_groups"],
        "Invalid execution group count."
    )

    require(
        config["expected_total_artifacts"]
        == config["expected_core_artifacts"]
        + config["expected_standalone_artifacts"],
        "Inconsistent complete artifact inventory."
    )

    names = []

    for stage in config["stages"]:

        require(
            safe_path(root, stage["script"]).is_file(),
            "Missing stage script."
        )

        if stage["id"] == "core_pipeline":

            require(
                stage["script"] == "run_analysis_pipeline.py"
                and stage["validation"] == "core_pipeline",
                "Invalid core pipeline stage."
            )

        else:

            require(
                stage["validation"] == "standalone",
                "Invalid standalone stage."
            )

            names.extend(stage["outputs"])

    require(
        len(names) == len(set(names))
        == config["expected_standalone_artifacts"],
        "Invalid standalone artifact inventory."
    )

    require(
        set(names) == set(config["standalone_artifacts"]),
        "Missing standalone artifact contracts."
    )

    for name in names:
        safe_path(root, name)

    require(
        sum(t["expected_tests"] for t in config["test_suites"])
        == config["expected_total_regression_tests"],
        "Invalid regression test inventory."
    )

    for suite in config["test_suites"]:

        require(
            safe_path(root, suite["script"]).is_file(),
            "Missing regression test script."
        )

    return config


def write_json_atomic(path, data):

    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_name(
        path.name + "." + uuid.uuid4().hex + ".tmp"
    )

    try:

        temporary.write_text(
            json.dumps(data, indent=2, allow_nan=False),
            encoding="utf-8"
        )

        os.replace(temporary, path)

    finally:

        if temporary.exists():
            temporary.unlink()


def validate_standalone_artifact(root, relative, contract):

    path = safe_path(root, relative)

    require(
        path.is_file() and path.stat().st_size > 0,
        f"Missing or empty artifact: {relative}"
    )

    kind = contract["type"]

    if kind == "csv":

        frame = pd.read_csv(path)

        require(
            frame.columns.tolist() == contract["columns"],
            f"Unexpected CSV schema: {relative}"
        )

        require(
            len(frame) == contract["expected_rows"],
            f"Unexpected record count: {relative}"
        )

        missing = {
            str(k): int(v)
            for k, v in frame.isna().sum().items()
        }

        require(
            missing == contract["expected_missing_values"],
            f"Unexpected missing values: {relative}"
        )

        if "unique_keys" in contract:

            keys = contract["unique_keys"]

            require(
                bool(keys)
                and set(keys).issubset(frame.columns),
                f"Invalid unique-key contract: {relative}"
            )

            require(
                not frame[keys].isna().any().any()
                and not frame.duplicated(keys).any(),
                f"Invalid or duplicate artifact keys: {relative}"
            )

        for column in contract["numeric_columns"]:

            values = pd.to_numeric(
                frame[column], errors="raise"
            ).dropna()

            require(
                np.isfinite(values.to_numpy(dtype=float)).all(),
                f"Non-finite numeric values: {relative}"
            )

    elif kind == "png":

        validate_png(path)

    elif kind == "markdown":

        text = path.read_text(encoding="utf-8")

        for image in contract["required_image_references"]:

            require(
                f"(eda_figures/{image})" in text,
                f"Missing report image: {image}"
            )

    elif kind == "dot":

        text = path.read_text(encoding="utf-8")

        for term in contract["required_terms"]:

            require(
                term in text,
                f"Missing DAG term: {term}"
            )

    else:
        raise ValueError(f"Unsupported artifact: {kind}")

    return True


def run_logged(root, script, log_path):

    with Path(log_path).open("w", encoding="utf-8") as log:

        result = subprocess.run(
            [sys.executable, str(safe_path(root, script))],
            cwd=root,
            stdout=log,
            stderr=subprocess.STDOUT
        )

    require(
        result.returncode == 0,
        f"{script} failed: {result.returncode}. Log: {log_path}"
    )

    return result.returncode


def run_standalone_stage(
    root, stage, artifacts,
    log_path, backup_parent, runner=None
):

    runner = runner or run_logged

    backup = Path(tempfile.mkdtemp(
        prefix="stage_backup_",
        dir=backup_parent
    ))

    names = stage["outputs"]
    signatures = {}

    try:

        for name in names:

            path = safe_path(root, name)

            signatures[name] = file_signature(path)

            if signatures[name] is not None:

                destination = backup / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, destination)

    except BaseException:

        shutil.rmtree(backup, ignore_errors=True)
        raise

    try:

        require(
            runner(root, stage["script"], log_path) == 0,
            "Standalone stage execution failed."
        )

        for name in names:

            path = safe_path(root, name)

            require(
                path.is_file(),
                f"Missing generated output: {name}"
            )

            require(
                file_signature(path) != signatures[name],
                f"Stale output rejected: {name}"
            )

            validate_standalone_artifact(
                root, name, artifacts[name]
            )

    except BaseException as original:

        errors = []

        for name in names:

            path = safe_path(root, name)

            try:

                if signatures[name] is None:

                    if path.exists():
                        path.unlink()

                else:

                    path.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(backup / name, path)

            except Exception as error:

                errors.append(str(error))

        if errors:

            raise RuntimeError(
                f"Rollback incomplete: {errors}. Backup: {backup}"
            ) from original

        shutil.rmtree(backup)

        print("Failed standalone stage outputs restored.")

        raise

    shutil.rmtree(backup)

    return names


def run_core_stage(root, contracts, log_path):

    names = [
        "data/processed/" + name
        for outputs in contracts["stage_outputs"].values()
        for name in outputs
    ]

    require(
        len(names) == len(set(names)) == 30,
        "Invalid core artifact inventory."
    )

    before = {
        name: file_signature(safe_path(root, name))
        for name in names
    }

    run_logged(root, "run_analysis_pipeline.py", log_path)

    for script in SCRIPTS:
        validate_stage_outputs(root, script, contracts)

    for name in names:

        signature = file_signature(safe_path(root, name))

        require(
            signature is not None
            and signature != before[name],
            f"Core output not regenerated: {name}"
        )

    return names


def raw_fingerprints(root, contracts):

    result = {}

    for name in contracts["raw_datasets"]:

        signature = file_signature(safe_path(root, name))

        require(signature is not None, f"Missing raw data: {name}")

        result[name] = signature[-1]

    return result


def run_test_suite(root, suite, log_path):

    run_logged(root, suite["script"], log_path)

    text = Path(log_path).read_text(
        encoding="utf-8", errors="replace"
    )

    match = re.search(r"Ran (\d+) tests?", text)

    require(match is not None, "Missing test summary.")

    count = int(match.group(1))

    require(
        count == suite["expected_tests"],
        "Unexpected regression test count."
    )

    require(
        re.search(r"^OK\s*$", text, re.MULTILINE) is not None,
        "Regression suite did not report OK."
    )

    return count


def run_complete_project(root=ROOT):

    root = Path(root).resolve()

    history = root / ".complete_project_runs"

    history.mkdir(exist_ok=True)

    lock = history / "active.lock"

    try:

        descriptor = os.open(
            lock,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY
        )

    except FileExistsError:

        print("Active or interrupted complete run detected.")

        return 1

    try:

        with os.fdopen(descriptor, "w") as handle:
            handle.write(str(os.getpid()))

        run_id = (
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            + "_" + uuid.uuid4().hex[:8]
        )

        run_dir = history / run_id

        run_dir.mkdir()

        report = {
            "run_id": run_id,
            "status": "RUNNING",
            "started_at_utc": utc_now(),
            "finished_at_utc": None,
            "python_version": sys.version.split()[0],
            "raw_data_regeneration": False,
            "raw_datasets_preserved": None,
            "raw_dataset_sha256": {},
            "validated_artifacts": 0,
            "tests_passed": 0,
            "stages": [],
            "test_suites": [],
            "artifacts": {},
            "error": None
        }

        def publish():

            write_json_atomic(run_dir / "run_report.json", report)

            write_json_atomic(history / "latest.json", report)

        publish()

        started = time.perf_counter()

        active = None

        before = None

        try:

            config = load_complete_contracts(root)

            core = load_contracts(root)

            validate_pipeline_preflight(root, SCRIPTS, core)

            before = raw_fingerprints(root, config)

            report["raw_dataset_sha256"] = before

            print("COMPLETE PROJECT PREFLIGHT: PASS")

            names = []

            for stage in config["stages"]:

                log = run_dir / (stage["id"] + ".log")

                active = {
                    "id": stage["id"],
                    "status": "RUNNING",
                    "log": log.relative_to(root).as_posix()
                }

                report["stages"].append(active)

                publish()

                stage_started = time.perf_counter()

                print("RUNNING:", stage["name"], flush=True)

                if stage["validation"] == "core_pipeline":

                    outputs = run_core_stage(root, core, log)

                else:

                    outputs = run_standalone_stage(
                        root, stage,
                        config["standalone_artifacts"],
                        log, run_dir
                    )

                require(
                    raw_fingerprints(root, config) == before,
                    "Raw dataset integrity changed."
                )

                names.extend(outputs)

                active.update({
                    "status": "SUCCESS",
                    "validated_artifacts": len(outputs),
                    "duration_seconds": round(
                        time.perf_counter() - stage_started, 3
                    )
                })

                publish()

                print(stage["name"], ": PASS", flush=True)

                active = None

            require(
                len(names) == len(set(names))
                == config["expected_total_artifacts"],
                "Unexpected complete artifact inventory."
            )

            fingerprints = {
                name: file_signature(safe_path(root, name))[-1]
                for name in names
            }

            for suite in config["test_suites"]:

                active = {
                    "script": suite["script"],
                    "status": "RUNNING"
                }

                report["test_suites"].append(active)

                publish()

                log = run_dir / (Path(suite["script"]).stem + ".log")

                count = run_test_suite(root, suite, log)

                report["tests_passed"] += count

                active.update({
                    "status": "SUCCESS",
                    "tests_passed": count,
                    "log": log.relative_to(root).as_posix()
                })

                publish()

                print(suite["script"], ":", count, "PASS", flush=True)

                active = None

            require(
                report["tests_passed"]
                == config["expected_total_regression_tests"],
                "Complete regression test coverage mismatch."
            )

            require(
                raw_fingerprints(root, config) == before,
                "Raw dataset integrity changed after tests."
            )

            for name in names:

                signature = file_signature(safe_path(root, name))

                require(
                    signature is not None
                    and signature[-1] == fingerprints[name],
                    f"Artifact changed after validation: {name}"
                )

                report["artifacts"][name] = {
                    "size_bytes": signature[0],
                    "sha256": signature[-1]
                }

            report["validated_artifacts"] = len(names)

            report["raw_datasets_preserved"] = True

            report["status"] = "SUCCESS"

            result = 0

        except BaseException as error:

            if active is not None:

                active["status"] = "FAILED"

                active["error"] = str(error)

            report["status"] = "FAILED"

            report["error"] = str(error)

            if before is not None:

                try:

                    report["raw_datasets_preserved"] = (
                        raw_fingerprints(root, config) == before
                    )

                except Exception:

                    report["raw_datasets_preserved"] = False

            result = 130 if isinstance(error, KeyboardInterrupt) else 1

            print("COMPLETE PROJECT EXECUTION FAILED:", error)

        report["finished_at_utc"] = utc_now()

        report["duration_seconds"] = round(
            time.perf_counter() - started, 3
        )

        publish()

        print("=" * 65)
        print("COMPLETE PROJECT EXECUTION SUMMARY")
        print("=" * 65)
        print("Status:", report["status"])
        print("Artifacts:", report["validated_artifacts"])
        print("Tests passed:", report["tests_passed"])
        print("Raw datasets preserved:", report["raw_datasets_preserved"])
        print("Execution time:", report["duration_seconds"])
        print("Run report:", run_dir / "run_report.json")

        return result

    finally:

        if lock.exists():
            lock.unlink()


if __name__ == "__main__":

    sys.exit(run_complete_project())
