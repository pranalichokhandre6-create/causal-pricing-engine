import json
import hashlib

from pathlib import Path


def sha256(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


def read_status(root):

    root = Path(root).resolve()

    history = root / ".complete_project_runs"

    latest = history / "latest.json"

    result = {
        "status": "NOT_RUN",
        "integrity": "UNVERIFIED",
        "report": None,
        "checked_artifacts": 0,
        "expected_artifacts": None,
        "checked_raw_datasets": 0,
        "changed_files": [],
        "message": ""
    }

    # Display the expected contract inventory even when
    # no successful local run is currently available.
    try:

        inventory = json.loads(
            (root / "complete_project_contracts.json")
            .read_text(encoding="utf-8")
        )

        count = inventory["expected_total_artifacts"]

        if type(count) is int and count > 0:

            result["expected_artifacts"] = count

    except (OSError, ValueError, TypeError, KeyError):

        pass

    if (history / "active.lock").exists():

        result["status"] = "ACTIVE_OR_INTERRUPTED"

        result["message"] = (
            "A complete execution may be active "
            "or an interrupted run requires recovery."
        )

        return result

    if not latest.is_file():

        result["message"] = (
            "No local complete project execution report is available."
        )

        return result

    try:

        report = json.loads(
            latest.read_text(encoding="utf-8")
        )

        result["report"] = report

        status = report["status"]

        if status not in {"SUCCESS", "FAILED", "RUNNING"}:

            raise ValueError("Unknown execution status.")

        result["status"] = status

        if status != "SUCCESS":

            result["message"] = (
                "The latest recorded execution is not successful."
            )

            return result

        config = json.loads(
            (root / "complete_project_contracts.json")
            .read_text(encoding="utf-8")
        )

        core = json.loads(
            (root / "validation_contracts.json")
            .read_text(encoding="utf-8")
        )

        expected = set(config["standalone_artifacts"])

        expected.update(
            "data/processed/" + name
            for names in core["stage_outputs"].values()
            for name in names
        )

        recorded = report["artifacts"]

        if (
            len(expected)
            != config["expected_total_artifacts"]
            or set(recorded) != expected
            or report["validated_artifacts"]
            != config["expected_total_artifacts"]
            or report["tests_passed"]
            != config["expected_total_regression_tests"]
        ):

            raise ValueError("Incomplete execution report coverage.")

        stages = report["stages"]

        suites = report["test_suites"]

        if (
            len(stages)
            != config["expected_execution_groups"]
            or len(config["stages"])
            != config["expected_execution_groups"]
            or len(suites) != len(config["test_suites"])
            or not all(s["status"] == "SUCCESS" for s in stages)
            or not all(s["status"] == "SUCCESS" for s in suites)
            or report["raw_datasets_preserved"] is not True
        ):

            raise ValueError("Inconsistent execution report.")

        raw_hashes = report.get("raw_dataset_sha256")

        if not isinstance(raw_hashes, dict):

            result["message"] = (
                "The report predates raw dataset fingerprint recording. "
                "Run the updated complete project runner."
            )

            return result

        if set(raw_hashes) != set(config["raw_datasets"]):

            raise ValueError("Incomplete raw dataset fingerprint coverage.")

        for relative, metadata in recorded.items():

            path = (root / relative).resolve()

            if not path.is_relative_to(root):

                raise ValueError("Invalid artifact path.")

            result["checked_artifacts"] += 1

            if not path.is_file():

                result["changed_files"].append(relative)

            elif (
                path.stat().st_size != metadata["size_bytes"]
                or sha256(path) != metadata["sha256"]
            ):

                result["changed_files"].append(relative)

        for relative, expected_hash in raw_hashes.items():

            path = (root / relative).resolve()

            if not path.is_relative_to(root):

                raise ValueError("Invalid raw dataset path.")

            result["checked_raw_datasets"] += 1

            if (
                not path.is_file()
                or sha256(path) != expected_hash
            ):

                result["changed_files"].append(relative)

        if result["changed_files"]:

            result["integrity"] = "CHANGED"

            result["message"] = (
                "Current files differ from the latest "
                "successful complete execution."
            )

        else:

            result["integrity"] = "MATCH"

            result["message"] = (
                "Recorded analytical outputs and raw datasets "
                "match the latest successful complete execution."
            )

    except Exception as error:

        result["status"] = "INVALID_REPORT"

        result["integrity"] = "UNVERIFIED"

        result["message"] = str(error)

    return result
