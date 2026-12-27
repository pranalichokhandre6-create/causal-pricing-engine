"""Central execution launcher for the Causal Pricing Engine."""

from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parent


def run_command(label, arguments):

    print("\n" + "=" * 65)
    print("STARTING:", label)
    print("=" * 65, flush=True)

    try:

        result = subprocess.run(
            [sys.executable, *arguments],
            cwd=PROJECT_ROOT,
            check=False
        )

    except KeyboardInterrupt:

        print("\nExecution interrupted by user.")
        return 130

    except OSError as error:

        print("\nUnable to start execution:", error)
        return 1

    if result.returncode == 0:

        print("\nExecution completed successfully.")

    else:

        print("\nExecution failed.")
        print("Exit code:", result.returncode)

    return result.returncode


def main():

    print("=" * 65)
    print("CAUSAL INFERENCE & SYNTHETIC CONTROL ENGINE")
    print("Algorithmic Pricing Impact Analysis")
    print("=" * 65)

    print("\nProject:", PROJECT_ROOT)
    print("Python:", sys.version.split()[0])

    while True:

        print("\n========== PROJECT EXECUTION MENU ==========")
        print("1. Run Core Analysis Pipeline")
        print("2. Run Complete Project Validation")
        print("3. Launch Streamlit Dashboard")
        print("4. Exit")

        try:

            choice = input("\nEnter your choice (1-4): ").strip()

        except (KeyboardInterrupt, EOFError):

            print("\nLauncher closed.")
            return 130

        if choice == "1":

            return run_command(
                "Core Analysis Pipeline",
                ["-u", "run_analysis_pipeline.py"]
            )

        elif choice == "2":

            return run_command(
                "Complete Project Validation",
                ["-u", "run_complete_project.py"]
            )

        elif choice == "3":

            return run_command(
                "Streamlit Dashboard",
                [
                    "-m",
                    "streamlit",
                    "run",
                    "dashboard/app.py",
                    "--server.address",
                    "localhost"
                ]
            )

        elif choice == "4":

            print("\nCausal Pricing Engine launcher closed.")
            return 0

        else:

            print("\nInvalid choice. Please select 1, 2, 3 or 4.")


if __name__ == "__main__":

    sys.exit(main())
