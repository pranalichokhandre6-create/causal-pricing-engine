"""Validated product-level bootstrap inference for the PLR estimator."""

from pathlib import Path
from datetime import datetime, timezone

import json
import os
import sys
import tempfile
import traceback

import numpy as np
import pandas as pd

if __package__:
    from .dml_plr_core import (
        estimate_plr,
        OUTCOMES,
        RANDOM_SEED
    )
else:
    from dml_plr_core import (
        estimate_plr,
        OUTCOMES,
        RANDOM_SEED
    )


# --------------------------------------------------
# 1. PATHS AND SETTINGS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT_DIR / "data" / "processed"
    / "dml_product_level_data.csv"
)

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "dml_bootstrap_results.csv"

REPORT_FILE = OUTPUT_DIR / "dml_bootstrap_run_report.json"

N_BOOTSTRAPS = 300

RESULT_COLUMNS = [
    "outcome",
    "original_effect",
    "bootstrap_mean",
    "bootstrap_standard_error",
    "bootstrap_ci_lower",
    "bootstrap_ci_upper",
    "valid_bootstrap_runs",
    "failed_bootstrap_runs"
]


# --------------------------------------------------
# 2. SUPPORT FUNCTIONS
# --------------------------------------------------

def require(condition, message):

    if not condition:
        raise ValueError(message)


def utc_now():

    return datetime.now(timezone.utc).isoformat()


def atomic_write(path, writer):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    descriptor, temporary_name = tempfile.mkstemp(
        prefix=path.name + ".",
        suffix=".tmp",
        dir=path.parent
    )

    os.close(descriptor)

    temporary_path = Path(temporary_name)

    try:

        writer(temporary_path)

        os.replace(
            temporary_path,
            path
        )

    finally:

        if temporary_path.exists():
            temporary_path.unlink()


def write_report(path, report):

    content = json.dumps(
        report,
        indent=2,
        ensure_ascii=False,
        allow_nan=False
    )

    atomic_write(
        path,
        lambda temporary_path:
        temporary_path.write_text(
            content + "\n",
            encoding="utf-8"
        )
    )


# --------------------------------------------------
# 3. SHARED PLR ESTIMATOR
# --------------------------------------------------

def estimate_dml(data, outcome_name, seed):

    result, strategy = estimate_plr(
        data,
        outcome_name,
        seed=seed
    )

    return result["estimated_effect"]


def finite_effect(estimator, data, outcome, seed):

    effect = float(
        estimator(data, outcome, seed)
    )

    require(
        np.isfinite(effect),
        f"Non-finite estimate for {outcome}."
    )

    return effect


# --------------------------------------------------
# 4. INPUT VALIDATION
# --------------------------------------------------

def validate_input(data, n_bootstraps):

    require(
        isinstance(n_bootstraps, int)
        and not isinstance(n_bootstraps, bool)
        and n_bootstraps >= 2,
        "At least two bootstrap iterations are required."
    )

    required = {
        "product_id",
        "treatment",
        *OUTCOMES
    }

    missing = required - set(data.columns)

    require(
        not missing,
        f"Missing required columns: {sorted(missing)}"
    )

    require(
        not data.empty,
        "Bootstrap input is empty."
    )

    require(
        data["product_id"].notna().all(),
        "Missing product identifiers."
    )

    require(
        data["product_id"].is_unique,
        "Original bootstrap input requires unique products."
    )

    require(
        data["treatment"].isin([0, 1]).all(),
        "Treatment must be binary."
    )

    require(
        data["treatment"].nunique() == 2,
        "Both treatment groups are required."
    )

    for outcome in OUTCOMES:

        require(
            np.isfinite(
                data[outcome].to_numpy(dtype=float)
            ).all(),
            f"Non-finite outcome values: {outcome}"
        )


# --------------------------------------------------
# 5. RUN REPORT INITIALIZATION
# --------------------------------------------------

def create_report(n_bootstraps, seed):

    return {
        "started_at_utc": utc_now(),
        "finished_at_utc": None,
        "status": "RUNNING",
        "estimator": "shared_cross_fitted_plr",
        "random_seed": seed,
        "requested_iterations_per_outcome": n_bootstraps,
        "minimum_successful_iterations_per_outcome": n_bootstraps,
        "strict_completion_required": True,
        "result_published": False,
        "outcomes": {
            outcome: {
                "attempted": 0,
                "successful": 0,
                "failed": 0
            }
            for outcome in OUTCOMES
        },
        "failures": [],
        "fatal_error": None
    }


# --------------------------------------------------
# 6. ORIGINAL SAMPLE ESTIMATES
# --------------------------------------------------

def calculate_original_results(data, estimator, seed):

    print("\n========== ORIGINAL DML ESTIMATES ==========")

    original_results = {}

    for outcome in OUTCOMES:

        effect = finite_effect(
            estimator,
            data,
            outcome,
            seed
        )

        original_results[outcome] = effect

        print(outcome, ":", round(effect, 4))

    return original_results


# --------------------------------------------------
# 7. STRATIFIED PRODUCT-LEVEL BOOTSTRAP
# --------------------------------------------------

def run_bootstrap(
    data,
    report,
    estimator=estimate_dml,
    n_bootstraps=N_BOOTSTRAPS,
    seed=RANDOM_SEED
):

    validate_input(
        data,
        n_bootstraps
    )

    original_results = calculate_original_results(
        data,
        estimator,
        seed
    )

    print("\n========== BOOTSTRAP ANALYSIS ==========")

    rng = np.random.default_rng(seed)

    treated_products = data[
        data["treatment"] == 1
    ].copy()

    control_products = data[
        data["treatment"] == 0
    ].copy()

    bootstrap_results = {
        outcome: []
        for outcome in OUTCOMES
    }

    for iteration in range(n_bootstraps):

        sampled_treated = treated_products.iloc[
            rng.integers(
                0,
                len(treated_products),
                size=len(treated_products)
            )
        ]

        sampled_control = control_products.iloc[
            rng.integers(
                0,
                len(control_products),
                size=len(control_products)
            )
        ]

        bootstrap_sample = pd.concat(
            [sampled_treated, sampled_control],
            ignore_index=True
        )

        iteration_seed = seed + iteration + 1

        for outcome in OUTCOMES:

            counts = report["outcomes"][outcome]

            counts["attempted"] += 1

            try:

                effect = finite_effect(
                    estimator,
                    bootstrap_sample,
                    outcome,
                    iteration_seed
                )

                bootstrap_results[outcome].append(
                    effect
                )

                counts["successful"] += 1

            except Exception as error:

                counts["failed"] += 1

                failure = {
                    "iteration": iteration + 1,
                    "outcome": outcome,
                    "random_seed": iteration_seed,
                    "exception_type": type(error).__name__,
                    "error_message": str(error),
                    "traceback": traceback.format_exc()
                }

                report["failures"].append(failure)

                print(
                    f"BOOTSTRAP FAILURE: "
                    f"iteration={iteration + 1}, "
                    f"outcome={outcome}, "
                    f"seed={iteration_seed}, "
                    f"{type(error).__name__}: {error}",
                    file=sys.stderr,
                    flush=True
                )

                traceback.print_exc(
                    file=sys.stderr
                )

        if (
            (iteration + 1) % 25 == 0
            or iteration + 1 == n_bootstraps
        ):

            print(
                f"Completed {iteration + 1}/"
                f"{n_bootstraps} bootstrap samples.",
                flush=True
            )

    return summarize_results(
        original_results,
        bootstrap_results,
        report,
        n_bootstraps
    )


# --------------------------------------------------
# 8. STRICT COMPLETION VALIDATION
# --------------------------------------------------

def validate_completion(report, n_bootstraps):

    total_failed = 0

    incomplete = []

    for outcome in OUTCOMES:

        counts = report["outcomes"][outcome]

        attempted = counts["attempted"]

        successful = counts["successful"]

        failed = counts["failed"]

        require(
            attempted == n_bootstraps,
            f"Incomplete iteration coverage: {outcome}"
        )

        require(
            successful + failed == attempted,
            f"Inconsistent iteration counts: {outcome}"
        )

        total_failed += failed

        if successful != n_bootstraps or failed != 0:

            incomplete.append(
                f"{outcome}: "
                f"{successful}/{n_bootstraps} successful, "
                f"{failed} failed"
            )

    require(
        total_failed == len(report["failures"]),
        "Failure count does not match recorded exceptions."
    )

    if incomplete:

        raise RuntimeError(
            "Bootstrap validation failed. "
            + "; ".join(incomplete)
            + ". Validated results will not be published."
        )


# --------------------------------------------------
# 9. BOOTSTRAP CONFIDENCE INTERVALS
# --------------------------------------------------

def summarize_results(
    original_results,
    bootstrap_results,
    report,
    n_bootstraps
):

    validate_completion(
        report,
        n_bootstraps
    )

    final_results = []

    print("\n========== BOOTSTRAP RESULTS ==========")

    for outcome in OUTCOMES:

        estimates = np.asarray(
            bootstrap_results[outcome],
            dtype=float
        )

        require(
            len(estimates) == n_bootstraps,
            f"Unexpected estimate count: {outcome}"
        )

        require(
            np.isfinite(estimates).all(),
            f"Non-finite bootstrap estimates: {outcome}"
        )

        lower = np.percentile(
            estimates,
            2.5
        )

        upper = np.percentile(
            estimates,
            97.5
        )

        bootstrap_se = np.std(
            estimates,
            ddof=1
        )

        original_effect = original_results[outcome]

        final_results.append({
            "outcome": outcome,
            "original_effect": original_effect,
            "bootstrap_mean": np.mean(estimates),
            "bootstrap_standard_error": bootstrap_se,
            "bootstrap_ci_lower": lower,
            "bootstrap_ci_upper": upper,
            "valid_bootstrap_runs": len(estimates),
            "failed_bootstrap_runs":
                report["outcomes"][outcome]["failed"]
        })

        print("\nOutcome:", outcome)

        print(
            "Original effect:",
            round(original_effect, 4)
        )

        print(
            "Bootstrap mean:",
            round(np.mean(estimates), 4)
        )

        print(
            "Bootstrap standard error:",
            round(bootstrap_se, 4)
        )

        print(
            "95% bootstrap confidence interval:",
            round(lower, 4),
            "to",
            round(upper, 4)
        )

        print("Valid runs:", len(estimates))
        print("Failed runs:", 0)

    results = pd.DataFrame(
        final_results,
        columns=RESULT_COLUMNS
    )

    validate_results(
        results,
        n_bootstraps
    )

    return results


# --------------------------------------------------
# 10. OUTPUT VALIDATION
# --------------------------------------------------

def validate_results(results, n_bootstraps):

    require(
        results.columns.tolist() == RESULT_COLUMNS,
        "Unexpected bootstrap output schema."
    )

    require(
        len(results) == len(OUTCOMES),
        "Incomplete outcome results."
    )

    require(
        not results["outcome"].duplicated().any(),
        "Duplicate bootstrap outcome."
    )

    require(
        set(results["outcome"]) == set(OUTCOMES),
        "Unexpected bootstrap outcomes."
    )

    require(
        not results.isna().any().any(),
        "Missing bootstrap output values."
    )

    require(
        np.isfinite(
            results.select_dtypes(
                include="number"
            ).to_numpy()
        ).all(),
        "Non-finite bootstrap output values."
    )

    require(
        results["valid_bootstrap_runs"].eq(
            n_bootstraps
        ).all(),
        "Insufficient successful bootstrap iterations."
    )

    require(
        results["failed_bootstrap_runs"].eq(0).all(),
        "Failed bootstrap iterations detected."
    )

    require(
        results["bootstrap_standard_error"].ge(0).all(),
        "Negative bootstrap standard error."
    )

    require(
        results["bootstrap_ci_lower"].le(
            results["bootstrap_ci_upper"]
        ).all(),
        "Invalid confidence interval bounds."
    )


# --------------------------------------------------
# 11. EXECUTION AND SAFE OUTPUT PUBLICATION
# --------------------------------------------------

def execute(
    input_path=INPUT_FILE,
    output_path=OUTPUT_FILE,
    report_path=REPORT_FILE,
    estimator=estimate_dml,
    n_bootstraps=N_BOOTSTRAPS,
    seed=RANDOM_SEED
):

    input_path = Path(input_path)
    output_path = Path(output_path)
    report_path = Path(report_path)

    require(
        len({
            input_path.resolve(),
            output_path.resolve(),
            report_path.resolve()
        }) == 3,
        "Input, result and report paths must be distinct."
    )

    report = create_report(
        n_bootstraps,
        seed
    )

    report["previous_result_existed"] = (
        output_path.is_file()
    )

    # Mark the current execution before loading data.
    write_report(
        report_path,
        report
    )

    try:

        print("Loading product-level dataset...")

        data = pd.read_csv(
            input_path
        )

        print("Products:", len(data))

        results = run_bootstrap(
            data,
            report,
            estimator=estimator,
            n_bootstraps=n_bootstraps,
            seed=seed
        )

        # Only publish the validated, complete results.
        atomic_write(
            output_path,
            lambda temporary_path:
            results.to_csv(
                temporary_path,
                index=False
            )
        )

        report["result_published"] = True

        report["status"] = "SUCCESS"

        print("\n========== FINAL SUMMARY ==========")

        print(
            results.round(4).to_string(index=False)
        )

        print("\nResults saved:", output_path)

        return results

    except Exception as error:

        report["status"] = "FAILED"

        report["fatal_error"] = {
            "exception_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc()
        }

        print(
            f"\nBOOTSTRAP EXECUTION FAILED: {error}",
            file=sys.stderr
        )

        if not report["result_published"]:

            print(
                "No new results were published. "
                "Existing results, if present, belong "
                "to a previous execution.",
                file=sys.stderr
            )

        raise

    finally:

        report["finished_at_utc"] = utc_now()

        write_report(
            report_path,
            report
        )

        print("\nRun report saved:", report_path)


# --------------------------------------------------
# 12. MAIN
# --------------------------------------------------

if __name__ == "__main__":

    execute()
