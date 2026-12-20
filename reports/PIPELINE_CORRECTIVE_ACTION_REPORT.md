# PIPELINE CORRECTIVE ACTION REPORT

## Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Project Team Leader

**Correction Date:** 19 December 2026

**Baseline Commit:** 157d841

**Review Type:** Internal Technical Corrective Action and Validation

**Status:** PASS - AUD-01, AUD-02 AND AUD-04 RESOLVED

---

## 1. Objective

The objective of this report is to document the corrective actions
implemented against the technical findings identified in the internal
pipeline validation report dated 18 December 2026.

This corrective action cycle addresses:

- AUD-01: Integration of three additional SCM analysis scripts.
- AUD-02: Incorrect process exit status during pipeline failure.

The original pipeline validation report is preserved without modification
as historical audit evidence.

No causal estimation methodology, raw dataset, treatment assignment,
or existing model configuration was modified during this correction cycle.

## 2. Baseline and Environment

| Parameter | Details |
|---|---|
| Project | Causal Pricing Engine |
| Baseline commit | 157d841 |
| Correction date | 19 December 2026 |
| Operating system | Windows |
| Terminal | Git Bash |
| Python version | 3.12.10 |
| Virtual environment | .venv |
| Dependency integrity check | Passed |
| Original automated scripts | 14 |
| Updated automated scripts | 17 |
| Original audit findings | 18 |

The project virtual environment was verified before testing.

The Python interpreter was confirmed to belong to the project virtual
environment, and the dependency integrity check reported no broken
requirements.

Testing was performed using controlled test cases and a separate Git
worktree to avoid unintended changes to the original repository datasets
and stored analysis outputs.

## 3. AUD-01: Additional SCM Integration

### 3.1 Original Issue

The original automated pipeline contained 14 analysis scripts.

Three additional SCM scripts were available in the repository but were
not included in the automated execution sequence.

Their manual execution introduced an additional procedural requirement
and increased the risk of incomplete or outdated analysis outputs.

### 3.2 Corrective Action

The following scripts were integrated into run_analysis_pipeline.py:

1. synthetic_control/expected_revenue_scm.py
2. evaluation/expected_scm_ground_truth_comparison.py
3. evaluation/compare_three_scm_models.py

These scripts were inserted after the existing SCM robustness analysis
and before the DML analysis section.

The execution order ensures that the independently optimized expected
SCM results are generated before the ground-truth evaluation and
three-model comparison are performed.

### 3.3 Updated Pipeline Execution Sequence

| Step | Script |
|---|---|
| 1 | evaluation/treatment_control_validation.py |
| 2 | evaluation/pre_treatment_trend_analysis.py |
| 3 | evaluation/scm_donor_screening.py |
| 4 | synthetic_control/scm_weight_optimization.py |
| 5 | evaluation/scm_placebo_in_time.py |
| 6 | evaluation/scm_ground_truth_comparison.py |
| 7 | evaluation/scm_placebo_in_space.py |
| 8 | evaluation/scm_statistical_significance.py |
| 9 | evaluation/scm_robustness_checks.py |
| 10 | synthetic_control/expected_revenue_scm.py |
| 11 | evaluation/expected_scm_ground_truth_comparison.py |
| 12 | evaluation/compare_three_scm_models.py |
| 13 | dml/dml_data_preparation.py |
| 14 | dml/dml_model.py |
| 15 | dml/dml_propensity_diagnostics.py |
| 16 | dml/dml_common_support_analysis.py |
| 17 | dml/dml_bootstrap_inference.py |

### 3.4 Configuration Validation

| Validation | Result |
|---|---|
| Total configured scripts | 17 |
| Unique configured scripts | 17 |
| Missing script files | 0 |
| Additional SCM execution order | Correct |
| Python syntax compilation | Passed |

**Corrective Action Status: RESOLVED AND VALIDATED**

## 4. AUD-02: Failure Exit-Status Handling

### 4.1 Original Issue

The original pipeline displayed failure messages when a script was
missing or a subprocess failed.

However, the main Python process did not explicitly return a non-zero
exit status.

External automation or continuous integration systems could therefore
incorrectly interpret an incomplete pipeline execution as successful.

### 4.2 Corrective Action

The run_pipeline function now returns:

- Exit code 0 when all configured scripts complete successfully.
- Exit code 1 when a script is missing or subprocess execution fails.

The main entry point now uses sys.exit(run_pipeline()) to propagate
the returned status to the operating system.

The existing fail-fast behavior is preserved.

### 4.3 Expected Behavior

| Execution condition | Expected exit code |
|---|---:|
| All scripts execute successfully | 0 |
| Configured script is missing | 1 |
| Subprocess returns a failure status | 1 |

The correction improves failure detection for external automation
without modifying the underlying analysis scripts.

**Corrective Action Status: RESOLVED AND VALIDATED**

## 5. Controlled Pipeline Testing

Controlled tests were performed before executing the complete
analysis pipeline.

Temporary test scripts were used to evaluate pipeline behavior
without modifying or executing the original analysis datasets.

### 5.1 Successful Execution Test

| Validation | Result |
|---|---|
| Expected exit code | 0 |
| Actual exit code | 0 |
| Successful script count | Correct |
| Failed script count | Correct |
| Execution sequence | Correct |
| Final status message | Correct |
| Test status | PASS |

### 5.2 Missing Script Test

| Validation | Result |
|---|---|
| Expected exit code | 1 |
| Actual exit code | 1 |
| Successful script count | Correct |
| Failed script count | Correct |
| Fail-fast execution behavior | Correct |
| Final status message | Correct |
| Test status | PASS |

### 5.3 Failed Subprocess Test

| Validation | Result |
|---|---|
| Expected exit code | 1 |
| Actual exit code | 1 |
| Successful script count | Correct |
| Failed script count | Correct |
| Fail-fast execution behavior | Correct |
| Final status message | Correct |
| Test status | PASS |

### 5.4 Controlled Testing Summary

- Total test cases: 3
- Passed test cases: 3
- Failed test cases: 0

All controlled pipeline tests passed.

These tests validate execution control and failure propagation.
They do not establish causal model accuracy or statistical validity.

## 6. Full Pipeline Execution

### 6.1 Isolated Execution Environment

A separate Git worktree was created from baseline commit 157d841.

The corrected pipeline runner was copied into the isolated worktree.

The existing project virtual environment was used to execute the
complete analysis pipeline.

The three raw datasets in the isolated worktree were verified against
the original repository datasets before execution.

### 6.2 Execution Results

| Metric | Result |
|---|---|
| Execution date | 19 December 2026 |
| Total configured scripts | 17 |
| Successful scripts | 17 |
| Failed scripts | 0 |
| Process exit code | 0 |
| Total execution time | 190.91 seconds |
| Completion time | 14:02:11 |
| Final execution status | PASS |

All 17 configured scripts completed successfully.

The three additional SCM analyses executed automatically as part
of the corrected pipeline.

No manual execution of these three scripts was required.

### 6.3 Execution Evidence

The full execution log was saved locally as:

pipeline_17_script_validation.log

This log was stored outside the project repository.

It is not included as a version-controlled artifact in this
correction cycle.

## 7. Output Validation and Reproducibility

### 7.1 Processed CSV Validation

All 25 existing processed CSV files were compared with the outputs
generated by the corrected pipeline in the isolated Git worktree.

Validation included:

- Matching file structure.
- Matching row and column counts.
- Matching column names.
- Matching non-numeric values.
- Numerical equivalence within defined tolerances.
- Missing-value checks.
- Duplicate-row checks.
- Non-finite numerical value checks.

### 7.2 Reproducibility Results

| Validation component | Result |
|---|---|
| CSV files compared | 25 |
| Byte-identical CSV files | 18 |
| Additional numerically equivalent CSV files | 7 |
| Files failing numerical comparison | 0 |
| Files passing validation | 25/25 |
| Missing values | 0 |
| Duplicate rows | 0 |
| Non-finite numeric values | 0 |

The seven CSV files that were not byte-identical were:

1. expected_scm_counterfactual_series.csv
2. expected_scm_ground_truth_daily_comparison.csv
3. expected_scm_ground_truth_summary.csv
4. expected_scm_model_summary.csv
5. expected_scm_optimized_weights.csv
6. three_model_scm_comparison.csv
7. three_model_scm_daily_comparison.csv

The numerical values remained equivalent under the applied
comparison tolerances.

### 7.3 Numerical Comparison Tolerances

- Relative tolerance: 1e-9
- Absolute tolerance: 1e-6

The maximum observed absolute numerical difference was approximately
0.0000514984.

Although this exceeds the standalone absolute tolerance, the
numerical comparison also incorporates a relative tolerance.

All seven files satisfied the applied combined numerical comparison
criteria.

Numerical equivalence does not imply exact byte-level reproducibility.

### 7.4 Raw Dataset Integrity

The following raw datasets were verified as unchanged:

| Dataset | Result |
|---|---|
| products.csv | Byte identical |
| daily_marketplace_panel.csv | Byte identical |
| ground_truth_effects.csv | Byte identical |

All three raw datasets remained unchanged.

### 7.5 Visualization Reproducibility

The DML propensity score overlap visualization was compared with
the original stored visualization.

| Visualization | Result |
|---|---|
| dml_propensity_overlap.png | Byte identical |

### 7.6 Worktree Cleanup

After execution and output comparison, regenerated files in the
isolated worktree were restored to their baseline versions.

The temporary worktree was removed.

The original repository raw datasets and stored analysis outputs
were preserved.

## 8. Audit Findings Status Tracker

The following table records the cumulative corrective action status of all
18 findings identified in the original pipeline validation report.

| Audit ID | Issue | Priority | Status |
|---|---|---|---|
| AUD-01 | Additional SCM scripts not integrated | High | RESOLVED |
| AUD-02 | Failure exit status not explicitly returned | Medium | RESOLVED |
| AUD-03 | Actual and placebo assignments not exchangeable | High | OPEN |
| AUD-04 | Day-250 training includes treated observations | High | RESOLVED |
| AUD-05 | DML estimator not explicitly ATT-specific | High | OPEN |
| AUD-06 | Expected SCM depends on generator information | High | OPEN |
| AUD-07 | Main DML and bootstrap cross-fitting differ | Medium | OPEN |
| AUD-08 | Bootstrap exceptions insufficiently logged and validated | High | OPEN |
| AUD-09 | Absolute difference column stores signed differences | Low | OPEN |
| AUD-10 | Noticeable placebo-in-time gaps | Medium | OPEN |
| AUD-11 | Expected ground truth differs from realized revenue | High | OPEN |
| AUD-12 | Input and output validation safeguards | Medium | OPEN |
| AUD-13 | Baseline treatment-control imbalance | High | OPEN |
| AUD-14 | Limited propensity score common support | Medium | OPEN |
| AUD-15 | Individual bootstrap estimates not exported | Medium | OPEN |
| AUD-16 | Hardcoded configuration and intervention parameters | Medium | OPEN |
| AUD-17 | Some generator outputs saved before validation | Medium | OPEN |
| AUD-18 | Separate spillover estimation and formal identification | High | OPEN |

### 8.1 Correction Summary

| Metric | Result |
|---|---:|
| Original audit findings | 18 |
| Technically resolved findings | 3 |
| Remaining open findings | 15 |
| Audit findings resolved | 16.67% |

This percentage represents the proportion of identified audit
findings resolved.

It does not represent overall project completion or causal
research readiness.

## 9. Remaining Limitations and Recommendations

The corrected execution pipeline remains subject to the original
methodological and causal identification limitations.

The following areas require further development:

1. Improve the validity of placebo-based inference.
2. Prevent post-treatment observations from entering SCM training.
3. Clarify the DML estimand and implement ATT-specific estimation
   where appropriate.
4. Improve consistency between main DML and bootstrap cross-fitting.
5. Strengthen bootstrap failure logging and validation.
6. Export individual bootstrap estimates for reproducibility.
7. Improve covariate balance and overlap diagnostics.
8. Strengthen input and output validation.
9. Centralize intervention and model configuration parameters.
10. Improve generator validation before saving datasets.
11. Develop separate spillover causal estimation.
12. Implement formal causal identification and refutation workflows.
13. Improve the distinction between expected and realized outcomes.
14. Complete independent technical and methodological review.

Future corrections should be implemented incrementally.

Each correction should be followed by targeted testing, full
pipeline execution, numerical output comparison where applicable,
documentation updates, and Git change inspection.

The historical baseline should remain available for comparison.

## 10. Final Conclusion

The first pipeline corrective action cycle successfully addressed
AUD-01 and AUD-02.

The automated analysis pipeline now integrates all 17 analysis
scripts and correctly returns a non-zero exit status when a
configured script is missing or subprocess execution fails.

All three controlled execution tests passed.

The complete analysis pipeline executed successfully with
17 successful scripts, zero failed scripts, and process exit
code 0.

All 25 processed CSV files passed the applied validation criteria.

The three raw datasets and the propensity overlap visualization
were preserved without content modification.

These results demonstrate successful technical correction and
numerical reproducibility under the tested environment.

They do not independently establish causal identification,
statistical validity, or real-world deployment readiness.

Sixteen audit findings remain open and require further review,
corrective implementation, or methodological qualification.

**AUD-01 Status:** RESOLVED AND VALIDATED

**AUD-02 Status:** RESOLVED AND VALIDATED

**Technical Validation Status:** PASS

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

**Review Classification:** Internal Team Leader Corrective Action Review

---

## 11. Second Corrective Action Cycle: AUD-04

**Correction Date:** 19 December 2026

**Baseline Commit:** 2dd9f31

**Status:** RESOLVED AND VALIDATED

### 11.1 Original Issue

The original robustness analysis varied the intervention date
between Days 230, 240 and 250.

The Day-250 specification incorrectly included ten actual treated
days in the SCM training period. The Day-230 specification included
ten untreated days in the post-treatment evaluation period.

### 11.2 Corrective Implementation

The actual intervention remains fixed at Day 240.

The training cutoff is the minimum of the tested specification
day and the original intervention day.

The evaluation start is the maximum of the tested specification
day and the original intervention day.

Runtime safeguards prevent post-treatment training contamination,
untreated days in post-treatment evaluation, and overlap between
training and evaluation windows.

| Specification | Training window | Evaluation window | Pre days | Post days |
|---|---|---|---:|---:|
| Early training cutoff (230) | 1-229 | 240-365 | 229 | 126 |
| Original intervention (240) | 1-239 | 240-365 | 239 | 126 |
| Delayed post evaluation (250) | 1-239 | 250-365 | 239 | 116 |

The SCM weight optimization algorithm was not modified.

The corrected robustness CSV preserves all 14 original columns
and adds five explicit specification and evaluation-window columns.

### 11.3 Targeted Numerical Validation

| Validation | Result |
|---|---|
| Targeted execution time | 2.98 seconds |
| Targeted process exit code | 0 |
| Original output shape | 30 x 14 |
| Corrected output shape | 30 x 19 |
| Configuration keys preserved | 30/30 |
| Missing values | 0 |
| Duplicate configurations | 0 |
| Non-finite numeric values | 0 |
| Training contamination | 0 |
| Untreated evaluation days | 0 |
| Training-evaluation overlap | 0 |
| Day-240 baseline configurations preserved | 10/10 |
| Maximum Day-240 numerical difference | 0 |
| Day-230 training diagnostics | Unchanged |
| Day-250 training diagnostics | Match Day-240 |
| Total gap calculations | PASS |
| RMSPE ratio calculations | PASS |

Individual donor weights are not exported by the robustness script.
Matching training diagnostics therefore do not constitute an
independent comparison of every optimized donor weight.

### 11.4 Full Pipeline Integration and Reproducibility

The corrected analysis was executed in an isolated Git worktree.

| Validation | Result |
|---|---|
| Total pipeline scripts | 17 |
| Successful scripts | 17 |
| Failed scripts | 0 |
| Process exit code | 0 |
| Execution time | 268.69 seconds |
| Targeted and full pipeline robustness results | Equivalent |
| Total CSV files validated | 25/25 |
| Byte-identical CSV files | 17 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| Raw datasets unchanged | 3/3 |
| Propensity overlap plot | Byte identical |
| Unexpected output differences under applied checks | 0 |

Numerical equivalence was evaluated using relative tolerance
1e-9 and absolute tolerance 1e-6.

The validated robustness CSV was transferred to the main repository
without changing the remaining stored analysis outputs.

The temporary worktree was restored and removed.

### 11.5 Dashboard Compatibility

The robustness dashboard was updated to distinguish sensitivity
specifications from actual intervention dates.

The previous line chart was replaced with a categorical scatter chart.

Training and evaluation window details are included in chart hover data.

| Dashboard validation | Result |
|---|---|
| Python syntax compilation | PASS |
| Initial Streamlit execution | PASS |
| Robustness section navigation | PASS |
| Runtime exceptions | 0 |
| Streamlit error messages | 0 |
| Plotly charts generated | 4 |
| Dataframes generated | 4 |
| Corrected sensitivity chart visually rendered | PASS |
| Dashboard CSV export records | 30 |
| Dashboard CSV export unique configurations | 30 |

The exported data confirmed all three corrected windows.
Interactive tooltip appearance was not independently verified.

Existing Streamlit parameter deprecation warnings remain a
maintenance consideration and did not cause test failures.

### 11.6 Interpretation and Remaining Limitations

The corrected early-cutoff specification evaluates the actual
post-treatment period using a shorter untreated training window.

The delayed-evaluation specification excludes the first ten treated
days from evaluation while retaining the clean baseline training window.

These specifications do not represent changes to the actual
intervention date or identical evaluation horizons.

Positive SCM gaps and numerical stability do not independently
establish causal identification or statistical validity.

### 11.7 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Resolved findings | AUD-01, AUD-02, AUD-04 |
| Total resolved | 3 |
| Remaining open | 15 |
| Proportion of audit findings resolved | 16.67% |

The preceding first-cycle conclusion is retained as historical evidence.
The cumulative audit tracker and this second-cycle section represent
the updated corrective action status.

**AUD-04 Status:** RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---

**End of Report**
