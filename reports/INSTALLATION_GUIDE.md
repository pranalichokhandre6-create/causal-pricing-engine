# Installation and Setup Guide

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing
**Prepared by:** Dileep
**Reference platform:** Windows 11 with Git Bash
**Reference Python version:** Python 3.12

**Documentation update:** 23 December 2026

**Current implementation reference:** f02727e

**Updated by:** Project Team Leader
**Repository:** https://github.com/pranalichokhandre6-create/causal-pricing-engine

> **Verification note:** Section 12 records the checks actually performed in the Windows/Git Bash environment used for this contribution. The full analysis pipeline and separate SCM scripts were not executed. The operating-system build, Git version and repository commit hash were not captured.

## 1. Objective

This guide helps a new team member obtain the project, create an isolated Python environment, install the project's listed libraries, verify the supplied datasets and launch the existing Streamlit dashboard. It is intended for a beginner using Windows and Git Bash.

This is an installation and documentation task. It does not require changing analysis code, training models, generating new data, repairing pipeline findings or redesigning the dashboard. Run commands from the repository root unless a step says otherwise.

## 2. Project Overview

The project uses a synthetic marketplace panel to study a simulated pricing intervention. The README describes 146,000 daily observations covering 100 products, four simulated marketplaces, five categories and 365 days in 2025. Twenty products are treated and 80 are controls. The README specifies a 10% selling-price reduction for treated products on Flipkart from 28 August 2025, and a simulated 5% expected-demand reduction for those products on the other three marketplaces. The analysis includes Synthetic Control Method (SCM), Double Machine Learning (DML), placebo analysis and robustness analysis. Marketplace names are simulated; the data are not actual transaction records from those companies.

Important project paths:

| Path | Purpose |
|---|---|
| `data/raw/` | Supplied synthetic product, marketplace-panel and ground-truth data |
| `data/processed/` | Existing analysis outputs and plots |
| `data_generation/` | Existing data-generation scripts; do not run for installation testing |
| `synthetic_control/` | Synthetic-control analysis scripts |
| `dml/` | Double Machine Learning scripts |
| `evaluation/` | Evaluation and comparison scripts |
| `reports/` | Project reports and documentation |
| `run_analysis_pipeline.py` | Validated 18-stage core pipeline |
| `run_complete_project.py` | Consolidated project execution |
| `complete_project_contracts.json` | Analytical artifact contracts |
| `project_run_status.py` | Execution status verification |
| `dashboard/app.py` | Integrated Streamlit research dashboard |
| `requirements.txt` | Project Python dependencies |

The current dashboard includes integrated analytical outputs and local execution-status monitoring. Successful installation does not establish that every analysis workflow is implemented or that causal assumptions are valid.

## 3. System and Software Requirements

Use Windows 11 with Git for Windows and Git Bash. Python 3.12 is the reference version. Visual Studio Code is recommended for editing Markdown, but any plain-text editor can be used.

Check the installed tools in Git Bash:

```bash
git --version
python --version
py -3.12 --version
```

A successful version check prints a version number. If `git` is not recognized, install Git for Windows from [git-scm.com](https://git-scm.com/), reopen Git Bash and repeat the check. If Python 3.12 is unavailable, install it from [python.org](https://www.python.org/downloads/) or ask the team leader which compatible interpreter to use.

Visual Studio Code is optional and is available from [code.visualstudio.com](https://code.visualstudio.com/). Never put passwords, access tokens or private credentials in this guide.

## 4. Cloning the Repository

Choose a workspace folder, open Git Bash there and clone the team repository:

```bash
git clone https://github.com/pranalichokhandre6-create/causal-pricing-engine.git
cd causal-pricing-engine
```

GitHub may request authentication. Complete the normal sign-in or credential prompt. Do not paste credentials into a report or commit.

If the repository has already been cloned, do not clone it again; open the existing repository folder in Git Bash.

Check the branch and working tree:

```bash
git branch --show-current
git status --short
```

A blank `git status --short` result means there are no uncommitted changes. If it lists changes you do not recognize, stop and ask the team leader. Do not delete another contributor's work.

Update the approved main branch:

```bash
git switch main
git pull --ff-only origin main
```

The `--ff-only` option avoids creating an unintended merge commit. If Git reports a conflict or refuses the update, stop and ask the team leader.

## 5. Virtual Environment Setup

A virtual environment keeps this project's Python packages separate from other projects.

Before creating one, confirm that Git ignores `.venv/`:

```bash
git check-ignore .venv/
```

Proceed only if the command confirms `.venv/` is ignored. If it is not ignored, stop and ask the team leader. If a working Python 3.12 environment already exists, reuse it rather than overwriting it.

Create the environment using the Python 3.12 launcher:

```bash
py -3.12 -m venv .venv
```

If `py` is unavailable but `python --version` confirms Python 3.12, use this alternative instead (do not run both creation commands):

```bash
python -m venv .venv
```

Activate it from the repository root in Git Bash:

```bash
source .venv/Scripts/activate
```

The prompt normally displays `(.venv)`. Verify the interpreter and pip paths:

```bash
python -c "import sys; print(sys.executable)"
python --version
python -m pip --version
```

The Python executable and pip location should point inside the repository's `.venv` directory. If they point to a global installation, activation has not worked. Check your current directory and confirm `.venv/Scripts/activate` exists.

## 6. Installing Dependencies

Install only the dependencies specified by the existing `requirements.txt`. Do not edit that file, change package versions or add unrelated libraries for this task.

Inspect the dependency file:

```bash
cat requirements.txt
```

Install the listed packages into the activated environment:

```bash
python -m pip install -r requirements.txt
```

Wait for completion. A successful installation normally ends without an error and reports that packages were installed or are already satisfied. If installation fails, retain the complete error output and ask the team leader. Do not randomly downgrade packages or modify the dependency file.

Use `python -m pip` after activating the environment so packages are installed for the same interpreter that runs the project.

## 7. Installation Verification

### 7.1 Dependency consistency

```bash
python -m pip check
```

Expected successful response:

```text
No broken requirements found.
```

If pip reports a dependency conflict, record the exact message. Do not make unapproved package changes.

### 7.2 Core analysis imports

```bash
python -c "import numpy, pandas, scipy, sklearn, statsmodels; print('Analysis imports OK')"
```

If all imports succeed, the command prints `Analysis imports OK`. A `ModuleNotFoundError` identifies a package unavailable in the active environment. Confirm the environment is active and check whether the missing package is listed in `requirements.txt`. Do not silently add it.

### 7.3 Visualization imports

```bash
python -c "import matplotlib, seaborn, streamlit, plotly; print('Visualization imports OK')"
```

A successful check prints `Visualization imports OK`. If it fails, record the missing module and error.

### 7.4 Optional causal-library imports

```bash
python -c "import dowhy, econml; print('Optional causal libraries import OK')"
```

Record the result accurately. DoWhy and EconML being installed does not prove that a DoWhy identification/refutation workflow or a particular EconML workflow has been implemented. If either import fails, check the project dependency list and report the discrepancy rather than changing requirements.

### 7.5 Software versions

```bash
python --version
python -m pip show pandas numpy scipy scikit-learn streamlit
```

Record the versions printed. Do not copy versions from an earlier audit and present them as results from the current computer.

## 8. Dataset and Output Availability

The project supplies synthetic data. Installation verification must not regenerate or replace it. Do not use the old Amazon Sales Dataset or download unrelated marketplace data.

Check the three key raw files:

```bash
ls -lh data/raw/products.csv data/raw/daily_marketplace_panel.csv data/raw/ground_truth_effects.csv
```

Inspect the panel without modifying it:

```bash
python -c "import pandas as pd; d=pd.read_csv('data/raw/daily_marketplace_panel.csv'); print('Shape:', d.shape); print('Missing values:', d.isna().sum().sum())"
```

The documented baseline is shape `(146000, 24)` and zero missing values. If the current main branch produces a different result, record the actual output and confirm it with the team leader. Do not edit the dataset to force a match.

Check the existing processed outputs:

```bash
ls data/processed/
ls data/processed/scm_model_summary.csv data/processed/dml_results.csv
```

If an expected file is absent, record it as an issue. Do not run data-generation scripts or recreate processed outputs for this task.

## 9. Running the Analysis Pipeline

The core pipeline contains 18 validated analytical stages
and manages 30 output artifacts.

Run the core analysis pipeline:

    python run_analysis_pipeline.py

The pipeline performs preflight and stage-output validation
and returns a non-zero exit code on failure.

The additional expected-revenue SCM scripts are integrated
into the current core pipeline.

### 9.1 Complete Project Execution

The recommended complete execution command is:

    python run_complete_project.py

For Windows Git Bash:

    ./.venv/Scripts/python.exe run_complete_project.py

| Execution group | Artifacts |
|---|---:|
| Exploratory data analysis | 49 |
| Core analytical pipeline | 30 |
| SCM methodology diagnostics | 4 |
| DML balance diagnostics | 5 |
| Spillover analysis | 5 |
| DoWhy identification | 2 |
| Cross-fitted ATE and CATE | 4 |
| Direct DoWhy identification | 4 |
| Counterfactual pricing scenario simulation | 2 |
| Total | 105 |

The complete runner executes ten regression test suites
containing 210 automated tests.

Expected successful execution results:

    Status: SUCCESS
    Artifacts: 105
    Tests passed: 210
    Raw datasets preserved: True

The successful process exit code is 0.

Raw dataset regeneration is disabled during complete execution.

Local execution logs and reports are stored in:

    .complete_project_runs/

These runtime files are excluded from Git.

Use a separate clone for complete execution testing because
tracked analytical outputs may be regenerated.

These expected results are based on the project leader's
validated complete execution and fresh-installation tests,
not on Dileep's original installation test.

See the Complete Project Execution Report for technical
validation evidence.

## 10. Running the Dashboard

The dashboard entry point is `dashboard/app.py`. From the repository root, with the virtual environment activated, run:

```bash
python -m streamlit run dashboard/app.py
```

Streamlit prints a local address, commonly `http://localhost:8501`. Open it in a browser. If Streamlit asks for an email address in the terminal, it is optional; press Enter to skip.

Check whether the page loads and record which sections actually appear. Record any blank page, missing output, traceback or other error. Do not claim features work unless you have opened and checked them. The current dashboard includes six research sections
and System Execution Status in Project Overview.

Before local complete execution, the status may be NOT_RUN.
After successful execution, the expected file integrity
status is MATCH.

CHANGED indicates that current files differ from recorded
fingerprints. Failed or unverified runs must not be
interpreted as successful current results.

To stop the server, return to Git Bash and press `Ctrl+C`. Check that the test did not change tracked project files:

```bash
git status --short
```

If the dashboard does not start, capture the complete error and report it. Do not redesign the dashboard as part of this task.

### Using the What-If Pricing Simulator

Select What-If Pricing Simulator in the dashboard navigation.

Adjust the price reduction, assumed elasticity and competitor
demand reduction, then select a category and marketplace.

The simulator displays expected revenue and units-sold changes,
spillover comparisons, inventory constraints and downloadable
scenario results.

Interactive scenarios use the existing synthetic datasets and
do not regenerate data or overwrite default scenario artifacts.

## 11. Troubleshooting

| Problem | Recommended action |
|---|---|
| `git` or `python` is not recognized | Confirm installation, reopen Git Bash and repeat the version check. |
| Wrong Python or pip is used | Activate `.venv`, inspect `sys.executable` and use `python -m pip`. |
| Virtual environment does not activate | Run from the repository root and check `.venv/Scripts/activate` exists. |
| `ModuleNotFoundError` appears | Confirm the active interpreter and inspect `requirements.txt`. Report missing dependencies not listed there. |
| Dependency conflict appears | Save the full pip error and ask the team leader. Do not downgrade packages arbitrarily. |
| Dataset or output is not found | Confirm the repository root and exact path. Do not download unrelated data or regenerate supplied data. |
| Streamlit command is not found | Activate `.venv` and use `python -m streamlit run dashboard/app.py`. |
| Dashboard port is busy | Stop your own previous server or, if available, use `python -m streamlit run dashboard/app.py --server.port 8502`. Do not stop another user's process. |
| Git push is rejected | Check the branch and exact error, then contact the team leader. Never force-push or push directly to `main`. |
| Git reports a conflict | Stop and ask the team leader. Do not discard unfamiliar changes. |

Distinguish errors actually encountered during testing from general troubleshooting advice. Do not state that a problem occurred unless it did.

## 12. Actual Setup Test Results

The following results were observed in the Windows/Git Bash session used to prepare this guide. Details not captured during the session remain explicitly unrecorded.

| Check | Actual result |
|---|---|
| Operating system | Windows environment; exact Windows edition/build not recorded |
| Shell | Git Bash (UCRT64) |
| Git version | Not recorded |
| Repository branch during checks | `main` (the task branch is to be created for the documentation contribution) |
| Repository commit | Not recorded; capture with `git rev-parse --short HEAD` before submission |
| Python version in virtual environment | Python 3.12.10 |
| Virtual environment | `.venv` created and activated successfully; pip ran from the repository `.venv` directory |
| Dependency installation | Successful; pip displayed `Successfully installed` |
| `pip check` | Passed: `No broken requirements found.` |
| Required library imports | Passed: NumPy, pandas, SciPy, scikit-learn, statsmodels, matplotlib, seaborn, DoWhy, EconML, Streamlit, Plotly and tabulate imported successfully |
| `.venv` ignore check | `.venv` was reported as ignored by Git |
| Git working tree | `git status --short` returned no output (clean at that check) |
| Raw dataset files | `daily_marketplace_panel.csv`, `ground_truth_effects.csv` and `products.csv` were present under `data/raw/` |
| Raw panel shape and missingness | `daily_marketplace_panel.csv`: 146,000 rows × 24 columns; 0 missing values |
| Processed output files | Multiple DML, SCM, comparison, diagnostic and robustness outputs were present under `data/processed/` |
| Dashboard smoke test | Passed: `python -m streamlit run dashboard/app.py` launched; the dashboard rendered in Chrome at `http://localhost:8501` |
| Dashboard warning | Streamlit displayed a deprecation warning recommending `width` instead of `use_container_width`; the page still rendered. No source code was changed. |
| Full analysis pipeline | Not run; intentionally not required for this documentation task |
| Additional SCM scripts | Not run; intentionally not required for this documentation task |

The dashboard was stopped with `Ctrl+C` after visual verification. The full pipeline command is `python run_analysis_pipeline.py`; inspection of its source showed 18 configured scripts and preflight validation, but execution was not tested. Do not describe the pipeline as passed.

## 13. Limitations and Conclusion

This guide documents the installation and execution
procedures for the synthetic marketplace research project.

Dileep's original installation checks are preserved in
Section 12. The precise tested commit, Git version and
operating-system build were not captured.

Dileep did not execute the full analysis pipeline during
the original installation test.

The project leader separately validated 95 analytical
artifacts and 156 regression tests in the complete
execution and fresh-installation workflow.

Independent cross-machine reproducibility remains
recommended.

Successful installation does not establish causal validity.

## 14. Related Documentation

- [Complete Project Execution Report](COMPLETE_PROJECT_EXECUTION_REPORT.md)
- [System Architecture](system_architecture.md)
- [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
- [README](../README.md)

## Current Complete-Project Validation (Batch 8)

Run the complete synthetic research workflow:

    python run_complete_project.py

Expected current inventory:

- Execution groups: 11.
- Managed analytical artifacts: 112.
- Automated regression tests: 260.
- Core pipeline stages: 18.

Launch the local interactive dashboard:

    python -m streamlit run dashboard/app.py

The eight navigation sections include marketplace SCM and
extended DML sensitivity diagnostics.

For optional authorized external ingestion, consult the
[External Data Ingestion Guide](EXTERNAL_DATA_INGESTION_GUIDE.md).

External data processing is not required for running the
validated synthetic workflow.

Earlier installation results remain historical validation evidence.

## Dashboard-Only Deployment Environment

For dashboard hosting, install the dependencies listed in
`dashboard/requirements.txt`.

The root requirements file remains necessary for running all
research analysis stages.

See the [Deployment Guide](DEPLOYMENT_GUIDE.md) for hosting
configuration, preparation evidence and live acceptance checks.

## Central Project Launcher

`main.py` provides the central interactive project launcher.

```bash
python main.py
```

The launcher provides four options:

1. Run Core Analysis Pipeline.
2. Run Complete Project Validation.
3. Launch Streamlit Dashboard on localhost.
4. Exit.

Existing direct execution entry points remain available.

## Accessing the Public Dashboard

Live dashboard: https://causal-pricing-engine-iznmiy955bb55zgskj37js.streamlit.app/

Verified on 28 December 2026.

The hosted dashboard can be accessed without cloning the
repository or installing Python dependencies.

For complete local analytical execution, run `python main.py`
and select option 2.

The hosted application displays committed analytical outputs
and calculates interactive pricing scenarios. It does not
automatically rerun the complete analytical pipeline.

All displayed results are based on synthetic data.
