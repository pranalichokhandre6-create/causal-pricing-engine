
import subprocess
import sys
from pathlib import Path
from datetime import datetime


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent

PYTHON = sys.executable

SCRIPTS = [
    # SCM validation and analysis
    "evaluation/treatment_control_validation.py",
    "evaluation/pre_treatment_trend_analysis.py",
    "evaluation/scm_donor_screening.py",
    "synthetic_control/scm_weight_optimization.py",
    "evaluation/scm_placebo_in_time.py",
    "evaluation/scm_ground_truth_comparison.py",
    "evaluation/scm_placebo_in_space.py",
    "evaluation/scm_statistical_significance.py",
    "evaluation/scm_robustness_checks.py",

    # Additional SCM analysis
    "synthetic_control/expected_revenue_scm.py",
    "evaluation/expected_scm_ground_truth_comparison.py",
    "evaluation/compare_three_scm_models.py",

    # DML analysis
    "dml/dml_data_preparation.py",
    "dml/dml_model.py",
    "dml/dml_att_model.py",
    "dml/dml_propensity_diagnostics.py",
    "dml/dml_common_support_analysis.py",
    "dml/dml_bootstrap_inference.py"
]


# --------------------------------------------------
# 2. PIPELINE EXECUTION
# --------------------------------------------------

def run_pipeline():

    print("=" * 65)
    print("CAUSAL PRICING ENGINE - ANALYSIS PIPELINE")
    print("=" * 65)

    print("Started:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    print("Python:", PYTHON)

    print("Project:", ROOT_DIR)

    print("\nTotal scripts:", len(SCRIPTS))

    successful = []
    failed = []

    for index, script in enumerate(SCRIPTS, start=1):

        script_path = ROOT_DIR / script

        print("\n" + "=" * 65)
        print(f"STEP {index}/{len(SCRIPTS)}")
        print("Running:", script)
        print("=" * 65)

        if not script_path.exists():

            print("ERROR: Script file not found!")

            failed.append(script)

            print("\nPipeline stopped.")

            break

        try:

            result = subprocess.run(
                [PYTHON, str(script_path)],
                cwd=ROOT_DIR,
                check=True,
                text=True
            )

            successful.append(script)

            print("\nSUCCESS:", script)

        except subprocess.CalledProcessError as error:

            failed.append(script)

            print("\nFAILED:", script)

            print("Exit code:", error.returncode)

            print("\nPipeline stopped due to an error.")

            break

    # --------------------------------------------------
    # 3. FINAL SUMMARY
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 65)

    print("Total scripts:", len(SCRIPTS))

    print("Successful:", len(successful))

    print("Failed:", len(failed))

    print("\nSuccessful scripts:")

    for script in successful:
        print("  [OK]", script)

    if failed:

        print("\nFailed scripts:")

        for script in failed:
            print("  [FAILED]", script)

        print("\nPIPELINE STATUS: INCOMPLETE")

    else:

        print("\nPIPELINE STATUS: ALL SCRIPTS EXECUTED SUCCESSFULLY")

    print(
        "\nFinished:",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    # Return a non-zero exit status if the pipeline fails.
    return 1 if failed else 0


# --------------------------------------------------
# 4. MAIN
# --------------------------------------------------

if __name__ == "__main__":
    sys.exit(run_pipeline())
