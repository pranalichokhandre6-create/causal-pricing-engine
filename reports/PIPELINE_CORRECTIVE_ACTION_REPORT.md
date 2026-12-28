# PIPELINE CORRECTIVE ACTION REPORT

## Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Project Team Leader

**Initial Correction Date:** 19 December 2026

**Latest Correction Date:** 22 December 2026

**Latest Documentation Update:** 22 December 2026

**Baseline Commit:** 157d841

**Review Type:** Internal Technical Corrective Action and Validation

**Status:** PASS - AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-09, AUD-12, AUD-15, AUD-16 AND AUD-17 TECHNICALLY RESOLVED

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
| AUD-03 | Actual and placebo assignments not exchangeable | High | RESOLVED |
| AUD-04 | Day-250 training includes treated observations | High | RESOLVED |
| AUD-05 | DML estimator not explicitly ATT-specific | High | RESOLVED |
| AUD-06 | Expected SCM depends on generator information | High | OPEN - ASSESSED WITH MITIGATION |
| AUD-07 | Main DML and bootstrap cross-fitting differ | Medium | RESOLVED |
| AUD-08 | Bootstrap exceptions insufficiently logged and validated | High | RESOLVED |
| AUD-09 | Absolute difference column stores signed differences | Low | RESOLVED |
| AUD-10 | Noticeable placebo-in-time gaps | Medium | OPEN - ASSESSED WITH MITIGATION |
| AUD-11 | Expected ground truth differs from realized revenue | High | OPEN - ASSESSED WITH MITIGATION |
| AUD-12 | Input and output validation safeguards | Medium | RESOLVED |
| AUD-13 | Baseline treatment-control imbalance | High | OPEN - ASSESSED WITH MITIGATION |
| AUD-14 | Limited propensity score common support | Medium | OPEN - ASSESSED WITH MITIGATION |
| AUD-15 | Individual bootstrap estimates not exported | Medium | RESOLVED |
| AUD-16 | Hardcoded configuration and intervention parameters | Medium | RESOLVED |
| AUD-17 | Some generator outputs saved before validation | Medium | RESOLVED |
| AUD-18 | Separate spillover estimation and formal identification | High | OPEN - ASSESSED WITH MITIGATION |

### 8.1 Correction Summary

| Metric | Result |
|---|---:|
| Original audit findings | 18 |
| Technically resolved findings | 12 |
| Remaining open findings | 6 |
| Additional open findings assessed | 6 |
| Pending initial assessment | 0 |
| Correction or assessment coverage | 100.00% |
| Audit findings resolved | 66.67% |

This percentage represents the proportion of identified audit
findings resolved.

It does not represent overall project completion or causal
research readiness.

## 9. Remaining Limitations and Recommendations

The corrected execution pipeline remains subject to the original
methodological and causal identification limitations.

The following areas require further development:

1. Continue assessing the assumptions underlying the corrected weighted randomization inference.
2. Preserve the corrected SCM training and evaluation safeguards.
3. Preserve the distinction between PLR and ATT estimands and
   strengthen ATT-specific inference and sensitivity analysis.
4. Preserve the shared PLR estimation framework and
   product-level leakage safeguards during future
   bootstrap and inference improvements.
5. Preserve the validated bootstrap exception logging,
   strict completion checks and safe result publication.
   Improve execution-history retention and dashboard
   communication of unsuccessful runs.
6. Preserve the validated individual bootstrap estimate export
   and independent summary reconstruction. Improve execution
   history retention and run-level provenance where necessary.
7. Improve covariate balance and overlap diagnostics. Preserve the corrected distinction between absolute and signed percentage differences.
8. Preserve centralized input and output validation, stage-level result restoration and regression tests. Strengthen concurrency protection and validation coverage as the project develops.
9. Preserve centralized intervention and model configuration within the validated analysis and generator scope. Review validation contracts before changing the research design.
10. Preserve generator validation before dataset publication and strengthen cross-file transaction and recovery safeguards.
11. Preserve separate spillover estimation and strengthen interference-aware inference.
12. Extend the implemented DoWhy identification and refutation workflows.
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
This second-cycle section records the corrective action status
at the completion of AUD-04. The cumulative tracker reflects
subsequent corrective action cycles.

**AUD-04 Status:** RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---


## 12. Third Corrective Action Cycle: AUD-03

**Correction Date:** 20 December 2026

**Baseline Commit:** 2bed7f8

**Priority:** High

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 12.1 Original Audit Finding

The original placebo-in-space procedure did not reproduce the
actual treatment assignment mechanism.

Actual treatment assignment used category-stratified,
covariate-dependent weighted sampling without replacement.

Four products were selected from each category containing
20 eligible products.

The previous placebo procedure selected four pseudo-treated
products uniformly from the 16 original control products.

The remaining 12 control products formed the placebo donor pool.

Consequently, the actual and placebo procedures differed in
their assignment mechanisms and donor-pool sizes.

These differences limited the interpretation of the original
empirical placebo p-values.

### 12.2 Corrective Implementation

The following scripts were revised:

- evaluation/scm_placebo_in_space.py
- evaluation/scm_statistical_significance.py

The corrected implementation reuses the original weighted
sampling function and SCM weight optimization function.

For each category, the updated procedure:

1. Includes all 20 eligible products.
2. Uses the stored product selection weights.
3. Selects four pseudo-treated products using weighted sampling
   without replacement within each assignment.
4. Uses the remaining 16 products as the complementary donor pool.
5. Optimizes SCM weights using untreated training observations.
6. Calculates the post/pre-treatment RMSPE ratio.
7. Repeats the procedure for 500 Monte Carlo draws.

Repeated assignments across draws are retained.

Assignment statistics may be cached to avoid unnecessary
optimization without excluding repeated draws from inference.

The observed assignment is eligible for inclusion in the
Monte Carlo reference distribution.

| Configuration | Value |
|---|---|
| Categories | 5 |
| Eligible products per category | 20 |
| Pseudo-treated products per draw | 4 |
| Complementary donors | 16 |
| Monte Carlo draws per category | 500 |
| Total Monte Carlo draws | 2500 |
| Monte Carlo random seed | 314159 |
| Actual intervention day | 240 |
| Training period | Day 1-239 |
| Evaluation period | Day 240-365 |

The actual treatment allocation and original synthetic datasets
were not modified.

### 12.3 Corrected Statistical Inference

The observed and reassigned SCM statistics use consistent
training periods, evaluation periods and optimization procedures.

The Monte Carlo p-value is calculated as:

p = (extreme_count + 1) / (number_of_draws + 1)

A draw is classified as extreme when its RMSPE ratio is
greater than or equal to the observed RMSPE ratio.

The corrected significance script requires all 500 valid
draws per category.

Invalid or missing simulations are not silently removed.

Holm adjustment is applied across the five category-level tests.

The RMSPE statistic measures post-treatment divergence
relative to pre-treatment fit.

It does not independently establish effect direction,
causal effect magnitude or commercial effectiveness.

### 12.4 Corrected Statistical Results

| Category | Observed RMSPE Ratio | Extreme Draws | Monte Carlo p-value | Holm p-value | Holm Significant |
|---|---:|---:|---:|---:|---|
| Beauty & Personal Care | 1.194510 | 5 | 0.011976 | 0.039920 | Yes |
| Electronics | 1.207235 | 4 | 0.009980 | 0.039920 | Yes |
| Fashion | 1.262818 | 5 | 0.011976 | 0.039920 | Yes |
| Grocery & Daily Essentials | 1.098936 | 38 | 0.077844 | 0.077844 | No |
| Home & Kitchen | 1.263078 | 3 | 0.007984 | 0.039920 | Yes |

Four of the five categories satisfy the implemented
5 percent Holm-adjusted significance threshold.

The previous placebo analysis reported five significant categories.

The corrected assignment procedure produces four significant
categories under the implemented reference distribution.

Grocery & Daily Essentials does not satisfy the significance
threshold.

Failure to reject the null hypothesis does not demonstrate
that its treatment effect is zero.

### 12.5 Independent Numerical Validation

The weighted assignment sequence was independently reconstructed
using the stored selection weights and random seed.

| Category | Draws Verified | Unique Assignments | Observed Assignment Draws |
|---|---:|---:|---:|
| Beauty & Personal Care | 500 | 339 | 5 |
| Electronics | 500 | 337 | 1 |
| Fashion | 500 | 283 | 5 |
| Grocery & Daily Essentials | 500 | 192 | 1 |
| Home & Kitchen | 500 | 402 | 0 |
| Total | 2500 | 1553 | 12 |

The unique assignment total represents the sum of category-level
unique assignment counts.

Repeated assignments are expected within the Monte Carlo design
and remain part of the inference procedure.

| Numerical Validation | Result |
|---|---|
| Weighted assignment replay | 2500/2500 passed |
| Observed SCM statistics | 5/5 verified |
| Monte Carlo p-values | 5/5 verified |
| Holm-adjusted p-values | 5/5 verified |
| RMSPE ratio calculations | PASS |
| Total gap calculations | PASS |
| Missing values | 0 |
| Duplicate category-run identifiers | 0 |
| Non-finite numeric values | 0 |

These checks demonstrate numerical correctness and reproducibility
of the implemented procedure.

They do not independently establish all causal assumptions.

### 12.6 Corrected Output Files

Three processed output files were intentionally modified.

| Output File | Previous Shape | Corrected Shape |
|---|---|---|
| scm_placebo_in_space.csv | 2500 x 9 | 2500 x 15 |
| scm_placebo_in_space_summary.csv | 5 x 7 | 5 x 9 |
| scm_statistical_significance.csv | 5 x 10 | 5 x 14 |

The additional output diagnostics include:

- Placebo pre-treatment MSPE.
- Reassigned RMSPE ratios.
- Observed RMSPE ratios.
- Observed assignment indicators.
- Assignment mechanism.
- Monte Carlo random seed.
- Unique assignment counts.
- Observed assignment draw counts.
- Inference reference assumptions.

Existing empirical p-value and Holm-adjusted p-value
columns were retained for compatibility.

### 12.7 Full Pipeline Integration and Reproducibility

The corrected implementation was executed in an isolated
Git worktree based on commit 2bed7f8.

| Validation Component | Result |
|---|---|
| Total pipeline scripts | 17 |
| Successful scripts | 17 |
| Failed scripts | 0 |
| Process exit code | 0 |
| Execution time | 109.36 seconds |
| Targeted and full pipeline corrected outputs | 3/3 matched |
| Processed CSV files validated | 25/25 |
| Byte-identical CSV files | 15 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 3 |
| Unchanged or equivalent CSV files | 22 |
| Raw datasets unchanged | 3/3 |
| Propensity overlap visualization | Byte identical |
| Observed SCM RMSPE ratios preserved | 5/5 |
| Unexpected output differences under applied checks | 0 |

Numerical equivalence was evaluated using a relative tolerance
of 1e-9 and an absolute tolerance of 1e-6.

The previously corrected AUD-04 robustness output remained
byte identical.

Only the three validated corrected output files were
transferred to the original repository.

The two corrected analysis scripts and three corrected
output files were subsequently verified as byte identical
between the original repository and review worktree.

The temporary worktree was restored and safely removed.

### 12.8 Dashboard Integration and Validation

The Streamlit dashboard was updated to reflect the
corrected randomization methodology.

The previous placebo-in-space section was replaced by
a Weighted Randomization Analysis section.

The statistical inference section was updated to display:

- Monte Carlo Randomization Inference.
- Number of categories tested.
- Total Monte Carlo draws.
- Number of Holm-significant categories.
- Monte Carlo and Holm-adjusted p-value comparisons.
- A 5 percent reference threshold.
- Explicit inference assumptions and limitations.

| Dashboard Validation Component | Result |
|---|---|
| Python syntax compilation | PASS |
| Initial dashboard execution | PASS |
| Robustness section navigation | PASS |
| Runtime exceptions | 0 |
| Streamlit error messages | 0 |
| Expected analysis headings | 4/4 passed |
| Categories tested metric | 5 |
| Monte Carlo draws metric | 2500 |
| Holm significant metric | 4/5 |
| Plotly charts generated | 4 |
| Dataframes generated | 4 |
| Monte Carlo metrics and p-value chart visual check | PASS |

The existing Streamlit parameter deprecation warnings did
not cause any dashboard execution failures.

These warnings remain a maintenance consideration.

Visual verification covered the displayed Monte Carlo metrics
and grouped p-value chart.

Comprehensive interactive dashboard testing remains separate
from this corrective action validation.

### 12.9 Methodological Interpretation and Limitations

The corrected reference distribution reproduces the implemented
weighted assignment mechanism using consistent pseudo-treated
group and donor-pool sizes.

The statistical interpretation remains conditional on an
assumed sharp no-effect null and a valid assignment mechanism.

The procedure uses Monte Carlo sampling rather than
exhaustive enumeration of possible assignments.

Category-specific inference and Holm adjustment require
appropriate assumptions concerning valid category-level
null hypotheses and interference.

The synthetic generator includes cross-marketplace spillovers.

The assignment-dependent simulation process and shared random
number generation require further methodological consideration.

The correction does not independently establish formal
causal identification or validate every interference assumption.

Statistical rejection does not demonstrate the magnitude
of a causal effect, eliminate estimation bias or establish
real-world marketplace effectiveness.

AUD-03 is technically resolved with respect to the documented
assignment-mechanism and donor-pool mismatch.

Broader causal identification and separate spillover estimation
remain open research tasks.

### 12.10 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04 |
| Technically resolved findings | 4 |
| Remaining open findings | 14 |
| Proportion of audit findings resolved | 22.22% |

This percentage represents corrective action progress against
the original audit findings.

It is not an overall project completion percentage.

The original pipeline validation report, causal research review
and previous corrective action cycle results are retained
as historical evidence.

This third corrective action cycle records the audit status
at the completion of AUD-03. The cumulative tracker reflects
subsequent corrective action cycles.

**AUD-03 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---


## 13. Fourth Corrective Action Cycle: AUD-05

**Implementation and Validation Date:** 20 December 2026

**Documentation Update:** 21 December 2026

**Baseline Commit:** d9327ac

**Priority:** High

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 13.1 Original Audit Finding

The original DML implementation used partially linear
residualization with cross-fitted outcome and propensity
regression models.

The original coefficient was not explicitly constructed
to estimate the Average Treatment Effect on the Treated
(ATT).

Under heterogeneous treatment effects, the partially
linear coefficient and ATT need not identify the same
causal parameter.

The original implementation therefore required an
explicit ATT-specific extension.

### 13.2 Corrective Implementation

A separate ATT-specific estimation script was implemented:

- dml/dml_att_model.py

The original partially linear regression (PLR) implementation
was preserved without changing its results.

The new estimator uses a cross-fitted doubly robust ATT
score applied to product-level changes in average daily
realized revenue and units sold.

The target population consists of the treated Flipkart
products.

The outcome change is defined as the average post-treatment
outcome minus the average pre-treatment outcome.

The estimator uses the following components:

- Treatment indicator T.
- Product-level outcome change Delta Y.
- Estimated propensity score e(X).
- Estimated untreated outcome change g0(X).

For each product, define:

    residual_i = Delta_Y_i - g0(X_i)

    control_weight_i = (1 - T_i) * e(X_i) / (1 - e(X_i))

The ATT estimator is:

    ATT = sum[(T_i - control_weight_i) * residual_i]
          / sum[T_i]

The denominator is the observed treated product count.

The control weights are not independently normalized in
the estimation equation.

Normalized control weights are used only for separate
covariate balance diagnostics.

The implementation follows an ATT-specific orthogonal
score framework.

The use of outcome changes supports a difference-in-differences
interpretation under appropriate identification assumptions,
including conditional parallel trends.

### 13.3 Data and Model Configuration

| Configuration | Value |
|---|---|
| Marketplace | Flipkart |
| Total products | 100 |
| Treated products | 20 |
| Control products | 80 |
| Categories | 5 |
| Treated products per category | 4 |
| Control products per category | 16 |
| Pre-treatment period | Day 1-239 |
| Post-treatment period | Day 240-365 |
| Outcome model | Ridge regression |
| Ridge alpha | 10.0 |
| Propensity model | Logistic regression |
| Logistic regression C | 0.1 |
| Cross-fitting strategy | StratifiedKFold |
| Cross-fitting folds | 5 |
| Random seed | 42 |
| Propensity clipping bounds | 0.01-0.99 |

The nuisance models use the following pre-treatment and
baseline covariates:

- Base price.
- Base demand.
- Pre-treatment average selling price.
- Pre-treatment average units sold.
- Pre-treatment average revenue.
- Product category.

For each cross-fitting fold, the propensity model is trained
on the training sample, while the untreated outcome model
is trained exclusively on training control products.

Preprocessing is fitted separately within each nuisance
model and training sample.

The held-out products receive out-of-fold predictions.

### 13.4 Controlled Mathematical Validation

Ten controlled mathematical and input-validation tests
were executed before actual dataset estimation.

| Test | Result |
|---|---|
| Constant treatment effect | PASS |
| Heterogeneous treatment effects | PASS |
| Exact untreated outcome model | PASS |
| Balanced propensity adjustment | PASS |
| Non-uniform propensity weighting | PASS |
| Propensity clipping | PASS |
| No treated observations | PASS |
| Non-finite outcome values | PASS |
| Invalid propensity probabilities | PASS |
| Mismatched vector lengths | PASS |

All 10 controlled tests passed.

The weighted score reconstruction test independently
verified the ATT estimate, control weights, influence
scores and exploratory standard error.

These controlled examples establish mathematical
consistency for the specified test cases. They do not
establish general finite-sample statistical validity.

### 13.5 ATT Estimation Results

The corrected estimator was executed using the original
validated product-level dataset.

| Outcome | Estimated ATT | Standard Error | Exploratory 95% Lower | Exploratory 95% Upper |
|---|---:|---:|---:|---:|
| Revenue change | 32208.218131 | 4636.224333 | 23121.218439 | 41295.217823 |
| Units sold change | 24.951879 | 1.392445 | 22.222687 | 27.681071 |

Revenue estimates are expressed in rupees per treated
product per day.

Units-sold estimates are expressed in units per treated
product per day.

Both estimated effects are positive within the implemented
synthetic analysis framework.

The standard errors and intervals are based on an
exploratory influence-score normal approximation.

They are not ATT-specific bootstrap intervals.

The approximation does not fully account for the fixed
category treatment counts, assignment dependence, small
treated sample or nuisance-model uncertainty.

### 13.6 Original PLR and ATT Comparison

| Outcome | Original PLR | New ATT | ATT Minus PLR | Difference Relative to PLR |
|---|---:|---:|---:|---:|
| Revenue change | 33289.635950 | 32208.218131 | -1081.417819 | -3.248512% |
| Units sold change | 24.322370 | 24.951879 | 0.629509 | 2.588191% |

Both estimators produce positive estimates, but their
target parameters need not be identical.

The numerical differences are descriptive comparisons
and must not be interpreted as estimation errors.

The existing PLR common-support analysis, propensity
diagnostics and bootstrap inference remain available
as historical baseline analyses.

Their results are not relabeled as ATT-specific inference.

### 13.7 Independent Numerical Reconstruction

The ATT calculations were independently reconstructed
from the exported product-level diagnostics.

| Validation | Result |
|---|---|
| ATT result records | 2 |
| Product-outcome diagnostic records | 200 |
| Duplicate product-outcome keys | 0 |
| Missing values | 0 |
| Non-finite numeric values | 0 |
| ATT estimates reconstructed | 2/2 |
| Exploratory standard errors reconstructed | 2/2 |
| Confidence interval calculations | PASS |
| Propensity clipping calculations | PASS |
| Control weight calculations | PASS |
| ATT contribution calculations | PASS |
| Influence-score calculations | PASS |
| Effective sample-size calculations | PASS |

Each observation received exactly one out-of-fold
prediction for each outcome.

The exported ATT contributions sum to the corresponding
estimated ATT.

### 13.8 Independent Nuisance Model Replay

The nuisance models were reconstructed independently
using the original dataset and documented model settings.

| Validation | Result |
|---|---|
| Cross-fitting folds | 5/5 |
| Training observations per fold | 80 |
| Control-only outcome training observations per fold | 64 |
| Held-out observations per fold | 20 |
| Held-out treated products per fold | 4 |
| Product fold assignments verified | 100/100 |
| Unique propensity predictions verified | 100/100 |
| Untreated outcome predictions verified | 200/200 |
| Maximum propensity prediction difference | 0 |
| Maximum untreated outcome prediction difference | 0 |
| Control-only outcome training | PASS |

The independent replay reproduced the stored
out-of-fold predictions exactly.

This establishes reproducibility of the implemented
cross-fitting procedure.

It does not independently demonstrate correct
specification of the nuisance models.

### 13.9 Propensity Overlap and Weight Diagnostics

| Diagnostic | Result |
|---|---:|
| Minimum estimated propensity | 0.032162 |
| Maximum estimated propensity | 0.531510 |
| Mean estimated propensity | 0.198823 |
| Clipped propensity scores | 0 |
| Control weight sum | 18.667987 |
| Maximum control weight | 0.941404 |
| Effective control sample size | 46.379087 |

The empirical common-support interval was approximately
0.099019 to 0.484909.

| Treatment Group | Within Support | Outside Support | Total |
|---|---:|---:|---:|
| Treated products | 16 | 4 | 20 |
| Control products | 57 | 23 | 80 |
| Total | 73 | 27 | 100 |

The full-sample ATT estimate retains all 100 products.

Four treated products fall outside the empirical
common-support interval.

The resulting estimate therefore remains subject to
extrapolation and overlap limitations.

Restricting the treated sample would change the target
population and is retained as a separate sensitivity
analysis task.

### 13.10 Weighted Covariate Balance

The weighted balance assessment used normalized control
weights solely for diagnostic calculations.

A fixed original pooled standard deviation was used
for the unweighted and weighted standardized mean
differences.

| Feature | Unweighted SMD | Weighted SMD | Balance Improved |
|---|---:|---:|---|
| Base price | -0.7518 | -0.3014 | Yes |
| Base demand | 0.9440 | 0.3135 | Yes |
| Pre-treatment average price | -0.7526 | -0.3021 | Yes |
| Pre-treatment average units sold | 0.9485 | 0.3225 | Yes |
| Pre-treatment average revenue | -0.1392 | -0.1177 | Yes |

All five numerical covariates show improved balance.

However, none of the five covariates satisfy the
absolute SMD threshold of 0.1.

Category proportions remain approximately balanced
after weighting.

The results demonstrate partial improvement rather
than complete covariate balance.

AUD-13 and AUD-14 therefore remain open.

### 13.11 Pipeline Integration and Output Validation

The ATT estimation script was integrated immediately
after the original PLR model in the automated pipeline.

The pipeline now contains 18 analysis scripts.

Two additional processed CSV files were introduced:

| Output File | Validated Shape |
|---|---|
| dml_att_results.csv | 2 x 21 |
| dml_att_diagnostics.csv | 200 x 13 |

The complete analysis pipeline was executed in an
isolated Git worktree.

| Validation | Result |
|---|---|
| Targeted ATT execution time | 3.06 seconds |
| Full pipeline execution time | 186.76 seconds |
| Total pipeline scripts | 18 |
| Successful scripts | 18 |
| Failed scripts | 0 |
| Process exit code | 0 |
| Targeted and full ATT outputs | 2/2 matched |
| Existing processed CSV files | 25 |
| Byte-identical existing CSV files | 18 |
| Numerically equivalent existing CSV files | 7 |
| New ATT outputs validated | 2 |
| Total processed CSV validation | 27/27 |
| Raw datasets unchanged | 3/3 |
| Existing propensity overlap plot | Byte identical |
| Unexpected output differences under applied checks | 0 |

Numerical equivalence was assessed using relative
tolerance 1e-9 and absolute tolerance 1e-6.

The previously corrected AUD-03 and AUD-04 output
files remained byte identical.

Only the two validated new ATT CSV files were
transferred to the original repository.

The corrected pipeline, new model script and two
new CSV files were verified before temporary
worktree cleanup.

### 13.12 Dashboard Integration and Testing

The Project Overview dashboard now includes the
estimated daily revenue ATT.

The DML Analysis section was expanded to display:

- ATT-specific revenue and units-sold estimates.
- Exploratory ATT intervals.
- Separate PLR and ATT comparison charts.
- Out-of-fold ATT propensity overlap.
- Empirical common-support counts.
- Effective control sample size.
- Explicit ATT inference limitations.
- Separately labeled legacy PLR results and diagnostics.

| Dashboard Validation | Result |
|---|---|
| Python syntax compilation | PASS |
| Project Overview ATT metrics | PASS |
| DML section navigation | PASS |
| Expected DML headings | 8/8 |
| ATT metrics | PASS |
| ATT overlap diagnostics | PASS |
| PLR and ATT separation | PASS |
| Exploratory inference warning | PASS |
| Common-support warning | PASS |
| Runtime exceptions | 0 |
| Streamlit error messages | 0 |
| Plotly charts | 6 |
| Dataframes | 5 |
| Project Overview visual check | PASS |
| ATT estimate visual check | PASS |
| PLR versus ATT chart visual check | PASS |
| ATT overlap chart visual check | PASS |

Existing Streamlit parameter deprecation warnings
remain a maintenance consideration.

Visual verification covered the supplied screenshots.
It does not constitute comprehensive interactive testing
of every dashboard component.

### 13.13 Methodological Limitations

The ATT-specific estimator addresses the original
estimand implementation finding.

Its causal interpretation remains conditional on
appropriate assumptions, including:

- Conditional parallel trends for untreated outcome changes.
- No anticipation of the simulated price intervention.
- Adequate overlap for the target treated population.
- Valid treatment and outcome definitions.
- Appropriate assumptions concerning interference.
- Sufficient nuisance-model specification and estimation quality.

The treatment assignment mechanism is category-stratified
and covariate-dependent.

The exploratory uncertainty calculation is not a formal
design-based inference procedure for that mechanism.

The sample contains only 20 treated products.

Limited empirical overlap and residual baseline imbalance
remain important limitations.

Expected-revenue ground truth generated by the simulation
is not an exactly matched realized-revenue counterfactual.

The current ATT estimates therefore cannot be treated
as independently verified realized causal ground truth.

The correction does not establish real-world marketplace
effects or resolve all causal identification questions.

AUD-05 is technically resolved with respect to the
implementation of an explicit ATT-specific estimator.

Separate inference, overlap, balance and identification
findings remain open.

### 13.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05 |
| Technically resolved findings | 5 |
| Remaining open findings | 13 |
| Proportion of audit findings resolved | 27.78% |

This percentage measures corrective action progress
against the original audit findings.

It is not an overall project completion percentage
or a measure of causal research validity.

The previous corrective action cycles and original
audit reports remain available as historical evidence.

**AUD-05 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS


## 14. Fifth Corrective Action Cycle: AUD-07

**Correction Date:** 21 December 2026

**Baseline Commit:** b5ea81f

**Finding:** Main DML and bootstrap cross-fitting differ.

**Priority:** Medium

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 14.1 Objective

The objective of this corrective action was to reconcile
the original partially linear regression (PLR) estimator
with the original-sample estimation procedure used by
the PLR bootstrap analysis.

The correction was required to preserve the original
main PLR estimates, existing bootstrap resampling
configuration and repeated-product leakage safeguards.

The separately implemented ATT-specific estimator
was excluded from the scope of this correction.

### 14.2 Root Cause

The original main DML implementation used StratifiedKFold
for five-fold cross-fitting.

The original bootstrap implementation used
StratifiedGroupKFold for both the original sample and
bootstrap resamples.

Although the two implementations used equivalent
nuisance model configurations, the different fold
assignments produced different out-of-fold predictions
and original-sample treatment-effect estimates.

Repeated-product grouping was necessary for bootstrap
resamples but was not necessary for the original dataset,
which contained one record per product.

| Component | Main PLR before correction | Bootstrap PLR before correction |
|---|---|---|
| Cross-fitting | StratifiedKFold | StratifiedGroupKFold |
| Folds | 5 | 5 |
| Baseline seed | 42 | 42 |
| Outcome model | Ridge regression | Ridge regression |
| Ridge alpha | 10 | 10 |
| Propensity model | Logistic regression | Logistic regression |
| Logistic regression C | 0.1 | 0.1 |
| Propensity clipping | 0.01-0.99 | 0.01-0.99 |

### 14.3 Corrective Implementation

A shared PLR estimator module was implemented:

- `dml/dml_plr_core.py`

The main PLR and bootstrap scripts were updated to import
and use the shared implementation:

- `dml/dml_model.py`
- `dml/dml_bootstrap_inference.py`

The shared module centralizes:

1. Covariate selection.
2. Preprocessing.
3. Nuisance model configuration.
4. Cross-fitting strategy selection.
5. Out-of-fold predictions.
6. Propensity clipping.
7. Residualized PLR effect estimation.
8. Exploratory residual-based standard errors.
9. Input and prediction validation.

Cross-fitting strategy is selected according to product
identifier uniqueness.

| Sample structure | Selected cross-fitting strategy |
|---|---|
| All product identifiers unique | StratifiedKFold |
| Repeated product identifiers | StratifiedGroupKFold |

The original-sample estimation path now uses identical
shared logic in both main PLR and bootstrap analyses.

Grouped cross-fitting remains in use for bootstrap
samples containing repeated products.

The shared implementation checks that training and
testing folds do not contain overlapping product IDs.

The implementation also checks complete out-of-fold
prediction coverage and adequate treatment variation.

### 14.4 Controlled Estimator Testing

Twelve controlled tests were executed before integrating
the shared estimator into the analysis scripts.

| Test | Description | Result |
|---:|---|---|
| 1 | Original revenue PLR numerical results | PASS |
| 2 | Original units-sold PLR numerical results | PASS |
| 3 | Original unique-product fold assignments | PASS |
| 4 | Grouped bootstrap product leakage safeguards | PASS |
| 5 | Legacy grouped bootstrap fold compatibility | PASS |
| 6 | Finite bootstrap estimates for both outcomes | PASS |
| 7 | Deterministic estimator replay | PASS |
| 8 | Missing required feature rejection | PASS |
| 9 | Non-finite outcome rejection | PASS |
| 10 | Invalid treatment value rejection | PASS |
| 11 | Single treatment group rejection | PASS |
| 12 | Missing product identifier rejection | PASS |

All twelve controlled tests passed.

Original unique-product fold assignments matched
the reference StratifiedKFold implementation.

The tested repeated-product bootstrap sample matched
the legacy StratifiedGroupKFold fold assignments.

No product leakage was observed in the tested folds.

### 14.5 Targeted Integration Testing

The corrected main and bootstrap scripts were executed
in an isolated Git worktree based on commit b5ea81f.

| Validation component | Result |
|---|---|
| Shared script integrity | PASS |
| DML input integrity | PASS |
| Main PLR execution exit code | 0 |
| Main PLR execution time | 4.11 seconds |
| Bootstrap execution exit code | 0 |
| Bootstrap execution time | 116.26 seconds |
| Main PLR results | Byte identical |
| Main and bootstrap baseline consistency | 2/2 exact matches |
| Valid bootstrap iterations per outcome | 300/300 |
| Failed bootstrap iterations per outcome | 0 |
| Existing bootstrap summary preservation | PASS |

### 14.6 Corrected Bootstrap Baseline Results

| Outcome | Previous bootstrap baseline | Corrected bootstrap baseline | Difference |
|---|---:|---:|---:|
| Daily revenue change (INR) | 33,829.390269 | 33,289.635950 | -539.754319 |
| Daily units sold change | 24.494666 | 24.322370 | -0.172296 |

The corrected bootstrap baseline estimates now match
the original main PLR estimates.

| Outcome | Main PLR | Corrected bootstrap baseline | Difference |
|---|---:|---:|---:|
| Revenue change | 33,289.635950 | 33,289.635950 | 0 |
| Units sold change | 24.322370 | 24.322370 | 0 |

The correction changes the reported original-sample
bootstrap baseline, not the previously validated
main PLR point estimates.

### 14.7 Bootstrap Distribution Summary Preservation

The bootstrap sampling procedure, iteration count and
per-iteration seed configuration were preserved.

Grouped cross-fitting for repeated-product samples
was retained.

| Outcome | Bootstrap mean | Standard error | Lower 95% bound | Upper 95% bound |
|---|---:|---:|---:|---:|
| Revenue change | 34,316.867104 | 5,701.584302 | 23,381.028733 | 45,838.074357 |
| Units sold change | 24.840212 | 1.596911 | 21.515330 | 27.764400 |

The previous and corrected bootstrap CSV files contain
exactly matching values for all data fields except
the two original_effect entries.

The numerical preservation of aggregate bootstrap
statistics does not independently verify every
individual bootstrap estimate.

Individual bootstrap estimates are not currently
exported, and AUD-15 remains open.

Bootstrap failure reporting and validation also remain
separate corrective action requirements under AUD-08.

### 14.8 Full Pipeline Integration

The complete analysis pipeline was executed in the
isolated corrective action worktree.

| Validation component | Result |
|---|---|
| Configured analysis scripts | 18 |
| Successful scripts | 18 |
| Failed scripts | 0 |
| Pipeline exit code | 0 |
| Full pipeline execution time | 129.50 seconds |
| Targeted and full pipeline DML output comparison | 2/2 matched |
| Full pipeline integration | PASS |

The shared estimator is an importable module rather
than an additional independent pipeline execution
stage.

The automated pipeline therefore continues to contain
18 analysis scripts.

### 14.9 Complete Output Reproducibility Validation

All 27 processed CSV files were compared with the
previous validated repository outputs.

| Validation component | Result |
|---|---|
| Total processed CSV files validated | 27/27 |
| Byte-identical CSV files | 19 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| Unchanged or numerically equivalent files | 26/27 |
| Main PLR output | Byte identical |
| ATT output files | 2/2 byte identical |
| Raw datasets | 3/3 byte identical |
| Propensity overlap visualization | Byte identical |
| Unexpected differences under applied checks | 0 |

Numerical comparisons used a relative tolerance of
1e-9 and an absolute tolerance of 1e-6.

The only intentionally corrected CSV file was:

`data/processed/dml_bootstrap_results.csv`

The seven numerically equivalent outputs were related
to expected-revenue SCM and three-model SCM comparisons.

These seven regenerated outputs were not transferred
to the original repository.

### 14.10 ATT Estimator Preservation

The ATT-specific estimator and its outputs were not
modified during this corrective action.

| Outcome | Preserved ATT estimate |
|---|---:|
| Daily revenue per treated product (INR) | 32,208.22 |
| Daily units sold per treated product | 24.95 |

Both ATT output files remained byte identical.

The existing ATT-specific exploratory normal-approximation
intervals and overlap diagnostics were preserved.

The corrected PLR bootstrap confidence intervals must
not be interpreted as ATT-specific bootstrap inference.

### 14.11 Dashboard Compatibility

The existing Streamlit dashboard was tested using
the corrected bootstrap output.

| Validation component | Result |
|---|---|
| Input CSV baseline consistency | PASS |
| Initial dashboard execution | PASS |
| DML section navigation | PASS |
| Required DML section headings | 6/6 passed |
| ATT metric preservation | 5/5 passed |
| Corrected bootstrap table verification | PASS |
| Plotly charts generated | 6 |
| Dataframes generated | 5 |
| Runtime exceptions | 0 |
| Streamlit error messages | 0 |

The corrected bootstrap values were verified directly
from the displayed dashboard dataframe.

No dashboard source-code modifications were required.

Existing Streamlit deprecation warnings remain a
maintenance consideration.

This smoke test verifies the tested dashboard sections
and displayed values. It does not represent comprehensive
visual or interactive dashboard testing.

### 14.12 Validated File Transfer and Cleanup

The following four corrected implementation and output
files were verified between the main repository and
temporary review worktree:

- `dml/dml_plr_core.py`
- `dml/dml_model.py`
- `dml/dml_bootstrap_inference.py`
- `data/processed/dml_bootstrap_results.csv`

All four file comparisons were byte identical.

Only the corrected bootstrap CSV was transferred
from the generated analysis outputs.

The original raw datasets and unrelated baseline
analysis outputs were preserved.

The temporary review worktree was restored and
successfully removed after final file verification.

### 14.13 Interpretation and Remaining Limitations

AUD-07 is technically resolved with respect to the
documented inconsistency between main PLR estimation
and bootstrap original-sample estimation.

The shared implementation preserves appropriate
grouped cross-fitting when repeated product records
are present in bootstrap samples.

The correction does not establish that the existing
bootstrap design captures every relevant source
of uncertainty or treatment-assignment dependence.

The original PLR and ATT estimators remain distinct
analytical approaches.

The separate common-support sensitivity analysis
retains its existing implementation.

Further corrective actions remain necessary for
bootstrap exception reporting, individual estimate
export, covariate balance, limited overlap and formal
causal identification.

### 14.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07 |
| Technically resolved findings | 6 |
| Remaining open findings | 12 |
| Proportion of audit findings resolved | 33.33% |

This percentage represents progress against the
original identified audit findings.

It does not represent overall project completion
or independently established causal research validity.

Previous corrective action cycles and original audit
reports are retained as historical evidence.

**AUD-07 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS


## 15. Sixth Corrective Action Cycle: AUD-08

**Correction Date:** 21 December 2026

**Baseline Commit:** d99d291

**Finding:** Bootstrap exceptions insufficiently logged
and validated.

**Priority:** High

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 15.1 Objective

The objective of this corrective action was to improve
bootstrap exception reporting, completion validation
and safe publication of numerical results.

The existing bootstrap statistical estimation procedure,
shared PLR estimator and validated numerical results
were to remain unchanged.

### 15.2 Root Cause

The previous bootstrap implementation counted
exceptions without preserving their detailed error
messages or tracebacks.

The previous minimum successful iteration check
allowed an outcome to be skipped when fewer than
200 successful estimates were available.

Consequently, incomplete outcome results could
potentially be saved without explicitly returning
a failed process exit status.

The previous script also wrote output files directly,
without an atomic replacement mechanism.

### 15.3 Corrective Implementation

The following implementation was revised:

`dml/dml_bootstrap_inference.py`

The corrected implementation introduces:

1. Import-safe execution functions.
2. Original-sample input validation.
3. Non-finite estimate rejection.
4. Per-outcome attempted, successful and failed counts.
5. Structured failed-iteration exception records.
6. Strict bootstrap completion validation.
7. Result schema and numerical validity checks.
8. Atomic result-file replacement.
9. Failed-run non-zero process exit status.
10. Structured JSON execution reporting.

The existing shared PLR estimation logic,
stratified product-level resampling, random seed
configuration and percentile confidence interval
calculations were preserved.

### 15.4 Strict Bootstrap Completion Policy

For the current reference pipeline, all 300 requested
bootstrap iterations must succeed for each outcome
before new numerical results are published.

| Completion requirement | Value |
|---|---:|
| Bootstrap samples | 300 |
| Estimated outcomes | 2 |
| Expected bootstrap estimation calls | 600 |
| Minimum successful iterations per outcome | 300 |
| Permitted failed iterations for publication | 0 |

This strict-completion rule is a conservative project
quality-control policy rather than a universal
statistical requirement.

It prevents publication of partial estimates when
the implemented resampling procedure has encountered
estimation failures.

The two original-sample baseline estimation calls
are separate from the 600 bootstrap estimation calls.

### 15.5 Structured Execution Reporting

The following new execution report is generated:

`data/processed/dml_bootstrap_run_report.json`

The report contains:

- Execution start and finish timestamps in UTC.
- Execution status.
- Estimator identification.
- Random seed.
- Requested and minimum successful iteration counts.
- Attempted, successful and failed counts by outcome.
- Failed iteration number.
- Outcome associated with an estimation failure.
- Iteration random seed.
- Exception type and error message.
- Exception traceback.
- Fatal execution error details.
- Result publication status.
- Previous result availability.

Successful executions record an empty failure list
and a null fatal_error field.

Failed executions record available error details and
raise an exception rather than reporting successful
completion.

The JSON file represents the latest execution snapshot,
not an immutable history of every previous execution.

### 15.6 Safe Result Publication

Numerical results are validated before publication.

The implementation uses a temporary file in the
destination directory followed by atomic replacement.

If a bootstrap estimation or validation failure
occurs before result publication, the existing
validated result CSV is preserved.

If no previous result exists, an incomplete result
CSV is not created.

The process returns a non-zero exit status on an
unhandled execution exception.

A preserved result CSV may therefore belong to a
previous successful run. Users must inspect the
latest execution report and process exit status
before interpreting it as current output.

### 15.7 Controlled Failure-Injection Testing

Thirteen controlled tests were executed in temporary
directories.

| Test | Description | Result |
|---:|---|---|
| 1 | Complete successful execution and summary reconstruction | PASS |
| 2 | Single bootstrap iteration exception | PASS |
| 3 | Non-finite bootstrap estimate rejection | PASS |
| 4 | All bootstrap estimation calls fail | PASS |
| 5 | Original-sample estimation failure | PASS |
| 6 | Duplicate original product identifier rejection | PASS |
| 7 | Invalid treatment value rejection | PASS |
| 8 | Missing required input column | PASS |
| 9 | Missing input file | PASS |
| 10 | Failed execution without previous output | PASS |
| 11 | Inconsistent iteration accounting | PASS |
| 12 | Atomic write failure and previous-file preservation | PASS |
| 13 | Non-zero child process exit status | PASS |

All thirteen tests passed.

Injected bootstrap exceptions were recorded with
iteration, outcome, random seed, exception type,
message and traceback details.

The tests verified that incomplete numerical results
were not published under the tested failure conditions.

The previous validated result file was preserved
when a controlled failure occurred before publication.

Temporary testing files were removed.

### 15.8 Actual Bootstrap Execution Validation

The corrected bootstrap script was executed in
an isolated Git worktree based on commit d99d291.

| Validation component | Result |
|---|---|
| Actual bootstrap samples | 300 |
| Successful bootstrap estimation calls | 600/600 |
| Failed bootstrap estimation calls | 0 |
| Process exit code | 0 |
| Targeted execution time | 72.17 seconds |
| Previous bootstrap CSV | Byte identical |
| Main PLR baseline consistency | 2/2 exact matches |
| JSON execution report validation | PASS |
| Related analysis outputs preserved | 6/6 |

A source-file byte comparison initially detected
Windows LF and CRLF representation differences.

Normalized source-content comparison confirmed
that the shared PLR estimator code was identical.

Raw input and existing result datasets retained
strict byte-level integrity comparisons.

### 15.9 Preserved Bootstrap Numerical Results

| Outcome | Original effect | Bootstrap mean | Standard error | Lower 95% bound | Upper 95% bound |
|---|---:|---:|---:|---:|---:|
| Revenue change | 33,289.635950 | 34,316.867104 | 5,701.584302 | 23,381.028733 | 45,838.074357 |
| Units sold change | 24.322370 | 24.840212 | 1.596911 | 21.515330 | 27.764400 |

Both outcomes retained 300 valid bootstrap iterations
and zero failed iterations.

The existing bootstrap CSV remained byte identical
to the validated AUD-07 baseline.

The original main PLR and ATT estimates were unchanged.

### 15.10 Full Pipeline Integration

The complete automated analysis pipeline was
executed with the corrected bootstrap implementation.

| Validation component | Result |
|---|---|
| Configured analysis scripts | 18 |
| Successful scripts | 18 |
| Failed scripts | 0 |
| Pipeline exit code | 0 |
| Full pipeline execution time | 103.85 seconds |
| Targeted and full pipeline bootstrap CSV comparison | Byte identical |
| JSON stable field reproducibility | PASS |
| Execution timestamp update validation | PASS |
| Successful bootstrap estimation calls | 600/600 |
| Failed bootstrap estimation calls | 0 |

JSON execution timestamps change between runs.

All remaining JSON report fields matched between
the targeted and full pipeline executions.

The pipeline continues to contain 18 analysis scripts.

### 15.11 Complete Output Reproducibility

| Validation component | Result |
|---|---|
| Existing processed CSV files validated | 27/27 |
| Byte-identical CSV files | 20 |
| Numerically equivalent CSV files | 7 |
| Intentionally changed numerical CSV files | 0 |
| New JSON execution report validated | 1/1 |
| Original bootstrap CSV | Byte identical |
| Main PLR output | Byte identical |
| ATT outputs | 2/2 byte identical |
| Raw datasets | 3/3 byte identical |
| Propensity overlap visualization | Byte identical |
| Unexpected differences under applied checks | 0 |

Numerical equivalence comparisons used relative
tolerance 1e-9 and absolute tolerance 1e-6.

The JSON report schema, timestamps and iteration
count consistency with the bootstrap CSV were
independently checked by the validation commands.

Only the new JSON execution report was transferred
from the regenerated analysis outputs.

No existing CSV output required replacement.

### 15.12 Dashboard Compatibility

| Dashboard validation | Result |
|---|---|
| JSON-to-CSV consistency | PASS |
| Initial dashboard execution | PASS |
| DML section navigation | PASS |
| Required DML section headings | 6/6 passed |
| ATT metric preservation | 5/5 passed |
| Bootstrap display fields | All matched |
| Plotly charts generated | 6 |
| Dataframes generated | 5 |
| Runtime exceptions | 0 |
| Streamlit error messages | 0 |

The existing dashboard remained compatible with
the preserved numerical result files.

No dashboard source changes were required.

The dashboard does not currently display the new
JSON execution status directly.

After a failed bootstrap run, it may therefore
continue to display results from an earlier
validated execution.

Displaying failed-run or stale-result warnings
is a separate dashboard enhancement.

Existing Streamlit deprecation warnings remain
a maintenance consideration.

### 15.13 File Verification and Remaining Limitations

The following corrected implementation and output
files were verified before cleanup:

- `dml/dml_bootstrap_inference.py`
- `data/processed/dml_bootstrap_run_report.json`

The corrected Python source matched after line-ending
normalization, and the JSON report was byte identical.

The temporary review worktree was successfully
restored and removed.

AUD-08 is technically resolved with respect to
the documented bootstrap exception reporting
and incomplete-result validation problems.

The strict completion policy does not independently
establish statistical validity of the bootstrap design.

Individual successful bootstrap estimates remain
unexported. AUD-15 therefore remains open.

The execution report is a latest-run snapshot and
does not preserve a complete historical run archive.

Abrupt process termination, operating-system failures
and simultaneous executions were not comprehensively
tested. Atomic file replacement does not provide a
multi-file transactional guarantee.

The dashboard does not yet communicate failed-run
or stale-result status.

Failure reports may contain local traceback paths
or error messages and should be inspected before
being committed to a shared repository.

The controlled failure tests verify tested failure
scenarios and do not constitute exhaustive fault
tolerance validation.

### 15.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08 |
| Technically resolved findings | 7 |
| Remaining open findings | 11 |
| Proportion of audit findings resolved | 38.89% |

This percentage represents corrective action progress
against the original audit findings.

It does not represent overall project completion
or independently established causal research validity.

Previous corrective action cycles and original audit
reports remain preserved as historical evidence.

**AUD-08 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---

## 16. Seventh Corrective Action Cycle: AUD-15

### 16.1 Correction Overview

| Parameter | Details |
|---|---|
| Audit finding | AUD-15 |
| Priority | Medium |
| Original issue | Individual bootstrap estimates not exported |
| Correction date | 22 December 2026 |
| Pre-correction commit | ddfb71f |
| Validation environment | Windows, Python project virtual environment |
| Review method | Isolated Git worktree |
| Technical status | RESOLVED |

### 16.2 Original Limitation

The previous bootstrap implementation retained individual
estimates internally while publishing only aggregate
bootstrap statistics.

Although the aggregate results were reproducible,
the absence of an exported iteration-level dataset
prevented independent reconstruction of the published
bootstrap distribution directly from saved estimates.

AUD-15 addresses this output reproducibility limitation.

### 16.3 Corrective Implementation

The existing bootstrap inference script was extended:

`dml/dml_bootstrap_inference.py`

The principal changes include:

1. Collection of individual successful bootstrap estimates.
2. Explicit iteration and outcome identifiers.
3. Recording of the cross-fitting random seed.
4. Validation of individual record coverage and uniqueness.
5. Independent reconstruction of aggregate statistics.
6. Validation of serialized CSV outputs before publication.
7. Staged publication of both bootstrap CSV outputs.
8. Rollback attempts following output publication failure.
9. Extension of the structured JSON execution report.
10. Removal of deprecated Pandas float_precision arguments.

The original PLR estimation framework, bootstrap sampling
mechanism, number of iterations and random-seed strategy
were not intentionally changed.

### 16.4 Individual Estimate Output

New output:

`data/processed/dml_bootstrap_individual_estimates.csv`

| Column | Description |
|---|---|
| iteration | Bootstrap iteration number |
| outcome | Outcome under estimation |
| random_seed | Iteration-specific cross-fitting seed |
| estimated_effect | Individual PLR effect estimate |
| status | Successful estimation status |

| Output characteristic | Result |
|---|---:|
| Rows | 600 |
| Columns | 5 |
| Revenue change estimates | 300 |
| Units sold change estimates | 300 |
| Iteration range | 1-300 |
| Cross-fitting seed range | 43-342 |
| Missing values | 0 |
| Duplicate iteration-outcome records | 0 |
| Non-finite estimates | 0 |
| Failed estimation calls | 0 |

The initial bootstrap sampling generator seed remains 42.

The recorded iteration seed refers to cross-fitting.
Replaying sampling also requires the original input order,
sampling algorithm, initial seed and suitable software
environment.

Only a complete successful run is eligible for individual
estimate CSV publication. Failed estimation details remain
available through the JSON execution report.

### 16.5 Independent Summary Reconstruction

The validation procedure reconstructs the bootstrap mean,
sample standard deviation and percentile confidence
interval bounds from the individual exported effects.

The standard deviation uses ddof=1.

The percentile bounds use the 2.5th and 97.5th percentiles.

| Outcome | Statistic | Reconstructed result |
|---|---|---:|
| Revenue change | Bootstrap mean | 34,316.867104 |
| Revenue change | Bootstrap standard error | 5,701.584302 |
| Revenue change | Lower 95% bound | 23,381.028733 |
| Revenue change | Upper 95% bound | 45,838.074357 |
| Units sold change | Bootstrap mean | 24.840212 |
| Units sold change | Bootstrap standard error | 1.596911 |
| Units sold change | Lower 95% bound | 21.515330 |
| Units sold change | Upper 95% bound | 27.764400 |

All eight reconstructed summary statistics matched the
published bootstrap results under the applied numerical
tolerance of rtol=1e-12 and atol=1e-9.

### 16.6 Structured Execution Report

The existing execution report remains:

`data/processed/dml_bootstrap_run_report.json`

Four additional fields were introduced.

| Field | Validated full-pipeline value |
|---|---|
| individual_results_published | true |
| individual_estimates_count | 600 |
| publication_rollback_failed | false |
| previous_individual_result_existed | true |

The existing strict completion requirement remains active.
The successful full pipeline run recorded 300 successful
iterations per outcome, with zero failed iterations.

Execution timestamps reflect the actual run and are not
expected to be byte-identical between executions.

The previous individual result existence flag depends on
whether an exported individual CSV already exists.

### 16.7 Controlled Validation

Fifteen controlled tests passed before the subsequent
minor Pandas compatibility correction.

| Test | Result |
|---|---|
| Successful individual and summary publication | PASS |
| Schema, iteration, seed and outcome coverage | PASS |
| Independent resampling and estimation replay | PASS |
| Independent summary reconstruction | PASS |
| Missing iteration rejection | PASS |
| Duplicate record rejection | PASS |
| Incorrect random seed rejection | PASS |
| Non-finite estimate rejection | PASS |
| Invalid status rejection | PASS |
| Incorrect summary rejection | PASS |
| Repeated execution reproducibility | PASS |
| Strict completion and failure preservation | PASS |
| Publication failure rollback | PASS |
| Default individual export path | PASS |
| Temporary file cleanup | PASS |

Existing project analysis outputs remained unchanged
during these controlled tests.

The tested publication failure restored the previous
summary CSV and preserved the previous individual CSV.

### 16.8 Targeted Integration Testing

The actual product-level dataset contained 100 products,
including 20 treated and 80 control products.

| Validation component | Result |
|---|---|
| Targeted execution time | 115.06 seconds |
| Process exit code | 0 |
| Revenue bootstrap estimates | 300/300 |
| Units sold bootstrap estimates | 300/300 |
| Total individual records | 600/600 |
| Failed estimation calls | 0 |
| Original bootstrap summary | Byte identical |
| PLR baseline consistency | 2/2 |
| Summary reconstruction | 8/8 |
| Related outputs unchanged | 7/7 |
| JSON report validation | PASS |

The targeted run revealed deprecation warnings associated
with the Pandas float_precision argument.

The two deprecated arguments were removed without changing
the estimator, sampling algorithm or statistical formulas.

The subsequent full pipeline run validated the final
implementation using the default CSV reading precision.

### 16.9 Full Pipeline Execution

| Validation component | Result |
|---|---|
| Total analysis scripts | 18 |
| Successful analysis scripts | 18 |
| Failed analysis scripts | 0 |
| Pipeline exit code | 0 |
| Execution time | 161.45 seconds |
| Individual estimates reproduced | 600/600 |
| Targeted vs full pipeline bootstrap CSVs | 2/2 byte identical |
| Summary reconstruction | 8/8 |
| Stable JSON report fields | Matched |
| Pandas compatibility correction | PASS |

The full pipeline produced byte-identical individual
bootstrap estimates and aggregate bootstrap results
relative to the targeted execution.

### 16.10 Complete Output Reproducibility

| Validation component | Result |
|---|---:|
| Previously existing processed CSV files | 27 |
| Byte-identical existing CSV files | 20 |
| Numerically equivalent existing CSV files | 7 |
| New validated individual estimates CSV | 1 |
| Total processed CSV files validated | 28/28 |
| New individual estimation records | 600/600 |
| Raw datasets unchanged | 3/3 |
| ATT outputs unchanged | 2/2 |
| Unexpected numerical differences under applied checks | 0 |

Existing processed CSV comparisons used rtol=1e-9
and atol=1e-6 where numerical equivalence was required.

The original PLR bootstrap summary and propensity overlap
visualization remained byte-identical.

No regenerated SCM outputs were transferred to the
main repository.

### 16.11 Dashboard Compatibility Testing

| Validation | Result |
|---|---|
| Project Overview | PASS |
| DML section navigation | PASS |
| ATT metric preservation | PASS |
| Existing PLR bootstrap display fields | Matched |
| Plotly charts | 6 |
| Dataframes | 5 |
| Runtime exceptions | 0 |
| Streamlit errors | 0 |

The dashboard implementation was not modified.

Existing Streamlit deprecation warnings remain a separate
maintenance issue.

### 16.12 Validated File Transfer

The following three validated files were transferred
from the isolated review worktree:

- dml/dml_bootstrap_inference.py
- data/processed/dml_bootstrap_individual_estimates.csv
- data/processed/dml_bootstrap_run_report.json

All three transferred files were verified as byte-identical
to their validated review counterparts.

The temporary review worktree was subsequently restored
and removed.

### 16.13 Remaining Limitations

The export preserves individual PLR bootstrap estimates,
not ATT-specific bootstrap distributions.

The exported records do not contain complete sampled
product identifiers or trained nuisance-model artifacts.

The JSON report represents the latest execution rather
than an immutable execution history.

The staged output publication mechanism attempts rollback
following handled publication failures.

Atomic file replacement and best-effort rollback do not
create a multi-file transactional guarantee against abrupt
process termination, power loss or rollback failure.

The dashboard does not yet display execution freshness
or distinguish stale outputs after failed runs.

These corrections improve technical reproducibility.
They do not resolve incomplete propensity overlap,
residual covariate imbalance, unobserved confounding,
interference or broader causal identification concerns.

AUD-15 is technically resolved with respect to individual
PLR bootstrap estimate export and validated summary
reconstruction.

### 16.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-15 |
| Technically resolved findings | 8 |
| Remaining open findings | 10 |
| Proportion of audit findings resolved | 44.44% |

This percentage measures corrective action progress
against the original audit findings.

It does not represent overall project completion
or independently established causal research validity.

Previous corrective action cycles and original audit
reports remain preserved as historical evidence.

**AUD-15 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---

## 17. Eighth Corrective Action Cycle: AUD-09

**Correction and validation date:** 22 December 2026

**Pre-correction baseline commit:** 38896ef

**Audit priority:** Low

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 17.1 Original Audit Finding

The PLR common-support sensitivity analysis stored
signed effect differences in the column named
absolute_difference.

This produced a negative absolute difference for
the units sold outcome.

### 17.2 Corrective Implementation

The correction was implemented in
`dml/dml_common_support_analysis.py`.

The revised calculations are:

- Signed difference = common-support effect minus full-sample effect.
- Absolute difference = absolute value of signed difference.
- Percentage difference = signed difference divided by the absolute
  full-sample effect, multiplied by 100.

The existing denominator threshold of 1e-10 is preserved.
Zero and near-zero denominators produce an undefined
percentage represented by NaN.

Both signed and absolute differences are printed
in the script console output.

### 17.3 Preserved Estimation Framework

The correction does not change nuisance models,
propensity scores, cross-fitting, treatment assignment,
common-support selection, PLR estimates, ATT estimates
or bootstrap inference.

The seven-column output schema is preserved.

### 17.4 Controlled Validation

| Test scenario | Result |
|---|---|
| Positive difference | PASS |
| Negative difference | PASS |
| Zero difference | PASS |
| Negative baseline | PASS |
| Zero baseline | PASS |
| Near-zero baseline | PASS |

Controlled tests passed: 6/6.

The tests executed calculation statements extracted
from the corrected source without modifying analysis outputs.

### 17.5 Targeted Integration Validation

| Validation component | Result |
|---|---|
| Input integrity | PASS |
| Process exit code | 0 |
| Execution time | 3.61 seconds |
| Output shape | 2 rows, 7 columns |
| Missing values | 0 |
| Duplicate outcomes | 0 |
| Absolute difference validation | 2/2 |
| Signed percentage validation | PASS |
| Main PLR baseline consistency | 2/2 |
| Related outputs preserved | 8/8 |
| Intentionally corrected cells | 1 |

### 17.6 Corrected Common-Support Results

| Outcome | Full-sample PLR | Common-support PLR | Absolute difference | Signed percentage difference |
|---|---:|---:|---:|---:|
| Revenue change | 33289.635950 | 33334.948934 | 45.312984 | +0.136117% |
| Units sold change | 24.322370 | 24.124986 | 0.197384 | -0.811533% |

The full sample contains 100 products.
The common-support sample contains 68 products,
including 16 treated and 52 control products.

### 17.7 Numerical Correction Scope

| Outcome | Previous absolute difference | Corrected absolute difference |
|---|---:|---:|
| Revenue change | 45.312984 | 45.312984 |
| Units sold change | -0.197384 | 0.197384 |

Exactly one numerical cell was corrected.
The remaining six columns were preserved.

### 17.8 Full Pipeline Integration

| Validation component | Result |
|---|---:|
| Total scripts | 18 |
| Successful scripts | 18 |
| Failed scripts | 0 |
| Exit code | 0 |
| Execution time in seconds | 170.98 |

Targeted and full pipeline common-support outputs
were byte identical.

### 17.9 Complete Output Reproducibility

| Validation component | Result |
|---|---|
| Total processed CSV files validated | 28/28 |
| Byte-identical CSV files | 20 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| Intentionally corrected cells | 1 |
| Bootstrap individual estimates preserved | 600/600 |
| Bootstrap JSON stable fields | PASS |
| ATT outputs preserved | 2/2 |
| Raw datasets unchanged | 3/3 |
| Propensity overlap visualization | Byte identical |
| Unexpected differences under applied checks | 0 |

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

Bootstrap execution timestamps changed as expected,
while stable JSON fields were preserved.

### 17.10 Dashboard Compatibility

| Validation component | Result |
|---|---|
| Initial execution | PASS |
| DML navigation | PASS |
| Required DML sections | 6/6 |
| ATT metrics preserved | 5/5 |
| Corrected common-support table | PASS |
| Signed percentage display | PASS |
| Plotly charts | 6 |
| Dataframes | 5 |
| Runtime exceptions | 0 |
| Streamlit errors | 0 |

The corrected absolute difference and preserved
signed percentage were verified directly in the
dashboard table using Streamlit application testing.

Existing deprecation warnings remain outside
the scope of this correction.

No dashboard source-code changes were required.

### 17.11 Validated File Transfer

Only the following files were transferred
from the isolated review worktree:

- `dml/dml_common_support_analysis.py`
- `data/processed/dml_common_support_results.csv`

Both transfers were verified as byte identical.

Regenerated SCM outputs and bootstrap execution
metadata were not transferred.

The temporary review worktree was removed successfully.

### 17.12 Interpretation

Absolute difference measures the magnitude of the
change between full-sample and common-support PLR estimates.

Signed percentage difference preserves the direction
and relative magnitude of that change.

These are descriptive sensitivity comparisons,
not independent measures of estimation error
or ATT-specific sensitivity estimates.

### 17.13 Remaining Methodological Limitations

This correction addresses numerical reporting only.

Residual covariate imbalance, limited propensity overlap,
unobserved confounding, interference and formal causal
identification remain separate methodological concerns.

AUD-13, AUD-14 and broader identification findings remain open.

### 17.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-09, AUD-15 |
| Technically resolved findings | 9 |
| Remaining open findings | 9 |
| Proportion of audit findings resolved | 50.00% |

This percentage measures corrective action progress
against the original findings, not overall project
completion or independently established causal validity.

Historical corrective action cycles remain preserved.

**AUD-09 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---

## 18. Ninth Corrective Action Cycle: AUD-12

**Correction and validation date:** 22 December 2026

**Pre-correction baseline commit:** ab45cea

**Audit priority:** Medium

**Related research review finding:** CRR-23

**Status:** TECHNICALLY RESOLVED AND VALIDATED

### 18.1 Original Audit Finding

AUD-12 identified insufficient input and output
validation safeguards across the analysis pipeline.

The original pipeline runner primarily relied
on analysis-script process exit codes.

Validation coverage was inconsistent between
individual analysis scripts.

The original audit recommended improved schema
validation and enforcement of expected category
and observation counts.

### 18.2 Corrective Architecture

The following files implement the correction:

| File | Purpose |
|---|---|
| pipeline_validation.py | Centralized validation and failed-stage output protection |
| validation_contracts.json | Dataset schemas and analysis-stage output contracts |
| run_analysis_pipeline.py | Preflight and stage-level validation integration |
| tests/test_pipeline_validation.py | Reusable controlled regression tests |

The original 18 analysis scripts and their
execution order were preserved.

### 18.3 Input Dataset Validation

The raw dataset validator checks:

- Required input files and exact CSV schemas.
- Expected data types and finite numerical values.
- Missing values and duplicate record keys.
- Product, category and marketplace counts.
- Expected observation counts and panel completeness.
- Date and day-number consistency.
- Product-panel referential integrity.
- Treatment assignment and exposure indicators.
- Inventory and revenue calculation identities.
- Panel and ground-truth key consistency.
- Ground-truth effect classifications.

Existing generation configuration values are
reused for raw dataset validation.

### 18.4 Output Validation Contracts

| Contract component | Result |
|---|---:|
| Raw CSV contracts | 3 |
| Processed CSV contracts | 28 |
| Analysis-stage contracts | 18 |
| PNG artifact contracts | 1 |
| JSON artifact contracts | 1 |
| Total managed output artifacts | 30 |

The versioned validation contracts describe the
current validated simulation design.

Processed output contracts are not automatically
relearned from newly generated results.

Configuration changes affecting expected output
dimensions require explicit contract review.

### 18.5 Numerical Output Safeguards

Output-specific checks include SCM weight sums,
non-negative magnitude constraints, probability
bounds, interval ordering, revenue gap calculations,
DML outcome changes and treatment indicators.

Common-support results are checked against the
main PLR baseline and propensity-score sample counts.

Bootstrap validation checks iteration coverage,
random seeds, completion status, publication status
and reconstruction of summary statistics from
individual estimates.

The propensity visualization is verified as a
readable PNG file.

### 18.6 Pipeline Integration and Output Protection

The pipeline performs input preflight validation
before executing analysis stages.

Each analysis stage is accepted only after its
process succeeds and its declared output files
pass regeneration and content validation.

Output regeneration checks use file metadata
and SHA-256 content signatures.

Previous declared stage outputs are backed up
before execution.

On a stage failure, previous outputs are restored
and newly created invalid outputs are removed.

The pipeline stops and returns a non-zero exit code.

A newly generated bootstrap failure report meeting
the preservation condition is retained so that
failure diagnostics remain available.

### 18.7 Controlled Regression Testing

| Test component | Passed |
|---|---:|
| CSV schema and data integrity | 10/10 |
| Numerical safeguards | 2/2 |
| Stage execution and rollback | 8/8 |
| Existing project data and outputs | 2/2 |
| Pipeline preflight | 2/2 |
| Total controlled tests | 24/24 |

The regression tests include missing files,
invalid schemas, missing and non-finite values,
duplicate keys, inconsistent category counts,
stale outputs, process failures and rollback behavior.

The controlled test suite is retained in the repository
for future regression testing.

### 18.8 Failure Integration Testing

Seven failure scenarios were tested through the
actual pipeline runner inside a temporary test
environment using controlled stage scripts.

| Failure scenario | Result |
|---|---|
| Invalid product treatment flag | PASS |
| Invalid direct treatment assignment | PASS |
| Invalid ground-truth classification | PASS |
| Missing raw input | PASS |
| Exit-zero stage with stale output | PASS |
| Exit-zero stage with invalid CSV output | PASS |
| Non-zero stage failure after output modification | PASS |

All seven scenarios produced pipeline exit code 1.

All four preflight input failure cases prevented
analysis-stage execution.

All three stage failure cases restored the previous
output and prevented subsequent stage execution.

Temporary test environments and stage backups
were removed after successful recovery.

Total controlled and failure integration tests:
31/31 passed.

### 18.9 Full Pipeline Integration

| Validation component | Result |
|---|---|
| Raw dataset preflight | PASS |
| Original analysis scripts preserved | 18/18 |
| Successfully validated stages | 18/18 |
| Failed stages | 0 |
| Pipeline exit code | 0 |
| Full execution time | 122.37 seconds |
| Managed output artifacts validated | 30/30 |
| Output regeneration validation | PASS |
| Temporary stage backups remaining | 0 |

The complete pipeline was executed in an isolated
Git review worktree.

### 18.10 Complete Output Reproducibility

| Validation component | Result |
|---|---|
| Total processed CSV files validated | 28/28 |
| Byte-identical CSV files | 21 |
| Numerically equivalent CSV files | 7 |
| Intentionally changed numerical CSV files | 0 |
| Individual bootstrap estimates preserved | 600/600 |
| Bootstrap JSON stable fields preserved | PASS |
| ATT outputs unchanged | 2/2 |
| Raw datasets unchanged | 3/3 |
| Previous AUD-09 correction preserved | PASS |
| Propensity visualization unchanged | Byte identical |
| EDA CSV tables preserved | 26/26 |
| EDA PNG figures preserved | 22/22 |
| EDA report preserved | Byte identical |
| Unexpected differences under applied checks | 0 |

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

Bootstrap execution timestamps changed as expected.
Stable execution-report fields were preserved.

### 18.11 Dashboard Compatibility

| Dashboard validation | Result |
|---|---|
| Dashboard source preservation | PASS |
| Validated analysis artifacts | 30/30 |
| Required DML sections | 6/6 |
| ATT metrics preserved | 5/5 |
| Numerical tables verified | 3/3 |
| Dashboard compatibility | PASS |

No dashboard source changes were required.

### 18.12 Validated Implementation Transfer

Only the following four implementation files were
transferred from the validated review worktree:

- pipeline_validation.py
- validation_contracts.json
- run_analysis_pipeline.py
- tests/test_pipeline_validation.py

Regenerated numerical analysis outputs and bootstrap
execution metadata were not transferred.

The regression tests were rerun successfully in the
main repository after implementation transfer.

### 18.13 Scope and Remaining Limitations

The correction improves technical input and output
validation rather than causal estimation methodology.

Stage restoration covers declared outputs of the
failed stage, not all outputs from an entire pipeline run.

File signatures detect untouched outputs but do not
independently prove algorithmic or causal correctness.

Concurrent execution, abrupt process termination
and whole-pipeline transactional publication guarantees
remain outside the validated scope.

A restored bootstrap report may describe an earlier
execution if a new failure report cannot be preserved.
Pipeline exit status and execution logs must therefore
also be inspected.

Standalone analysis scripts retain their existing
validation behavior; centralized enforcement occurs
through the automated pipeline runner.

The contracts describe the existing simulation design.
Configuration centralization remains open under AUD-16.

Generator validation before dataset publication
remains a separate finding under AUD-17.

### 18.14 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Resolved findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-09, AUD-12, AUD-15 |
| Technically resolved findings | 10 |
| Remaining open findings | 8 |
| Proportion of audit findings resolved | 55.56% |

This percentage measures corrective action progress
against the original audit findings.

It does not measure overall project completion
or independently established causal research validity.

Historical corrective action evidence remains preserved.

**AUD-12 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND METHODOLOGICAL LIMITATIONS

---
## 19. Tenth Corrective Action Cycle: AUD-16 and AUD-17

**Correction date:** 22 December 2026

**Baseline commit:** 6d22053

**Corrective action scope:** Centralized research configuration
and generator validation before dataset publication.

### 19.1 Original Audit Findings

AUD-16 identified hardcoded intervention and model configuration
parameters distributed across analysis scripts.

AUD-17 identified generator outputs being published before final
dataset validation.

The two findings were addressed together while preserving the
existing research design and numerical results.

### 19.2 Centralized Configuration Implementation

The existing data_generation/generation_config.json was extended
with analysis and simulation configuration parameters.

The new project_config.py module provides shared configuration
loading, validation and derived research-design values.

The automated analysis scripts and data generators use the shared
configuration for the migrated parameters.

The current default research configuration is preserved.

### 19.3 Preserved Research Design

| Parameter | Value |
|---|---|
| Products | 100 |
| Marketplaces | 4 |
| Simulation days | 365 |
| Treated products | 20 |
| Control products | 80 |
| Treatment marketplace | Flipkart |
| Actual intervention day | 240 |
| Pre-treatment days | 239 |
| Post-treatment days | 126 |
| DML random seed | 42 |
| DML cross-fitting folds | 5 |
| Bootstrap iterations | 300 |
| Placebo-in-space iterations | 500 per category |
| Placebo-in-time intervention day | 180 |
| Placebo evaluation window | 60 days |
| Robustness intervention days | 230, 240, 250 |

### 19.4 Configuration and Contract Consistency

The centralized configuration is validated against the existing
pipeline validation contracts.

Incompatible research-design settings are rejected rather than
silently producing outputs inconsistent with the declared contracts.

Changes to the research design may require corresponding updates
to the versioned validation contracts.

### 19.5 Generator Publication Safeguards

The new generator_validation.py module provides validation and
publication safeguards for generated datasets.

Generated data is checked before publication.

Serialized dataset validation is performed using staged outputs.

The daily marketplace panel and ground-truth files are published
with backup and rollback safeguards.

Previously validated outputs are protected in the tested failure
scenarios.

The products dataset is published separately from the panel and
ground-truth pair.

### 19.6 Controlled Regression Testing

| Test suite | Result |
|---|---|
| Existing pipeline validation tests | 24/24 PASS |
| Configuration and generator tests | 17/17 PASS |
| Total automated regression tests | 41/41 PASS |
| Additional placebo-window tests | 3/3 PASS |
| Invalid configuration rejection | PASS |
| Invalid generated data rejection | PASS |
| Multi-file publication rollback test | PASS |

The placebo evaluation window is connected to the centralized
configuration and excludes observations from the actual
intervention period.

### 19.7 Clean Dataset Regeneration

All three raw datasets were regenerated in an isolated
temporary environment.

| Dataset | Observations | Validation |
|---|---:|---|
| products.csv | 100 | BYTE IDENTICAL |
| daily_marketplace_panel.csv | 146000 | BYTE IDENTICAL |
| ground_truth_effects.csv | 146000 | BYTE IDENTICAL |

Dataset regeneration time: 12.99 seconds.

The original raw datasets were preserved.

### 19.8 Full Pipeline Integration

| Validation component | Result |
|---|---|
| Raw dataset preflight | PASS |
| Analysis stages | 18/18 successful |
| Failed analysis stages | 0 |
| Validated output artifacts | 30/30 |
| Pipeline exit code | 0 |
| Pipeline execution time | 116.04 seconds |

The existing automated analysis stage order was preserved.

### 19.9 Numerical Output Reproducibility

| Validation component | Result |
|---|---|
| Processed CSV files validated | 28/28 |
| Byte-identical CSV files | 21 |
| Numerically equivalent CSV files | 7 |
| Intentionally changed numerical results | 0 |
| Individual bootstrap estimates | 600/600 preserved |
| Bootstrap JSON stable fields | PASS |
| Propensity overlap visualization | BYTE IDENTICAL |
| EDA tables preserved | 26/26 |
| EDA figures preserved | 22/22 |
| EDA report preserved | PASS |

Numerical equivalence was assessed using relative tolerance 1e-9
and absolute tolerance 1e-6.

Execution timestamps were excluded from the stable bootstrap
JSON field comparison.

### 19.10 Dashboard Compatibility and File Transfer

| Validation component | Result |
|---|---|
| Dashboard smoke test | PASS |
| Required DML sections | 6/6 |
| ATT metrics preserved | 5/5 |
| Dashboard runtime exceptions | 0 |
| Existing modified implementation files | 21/21 |
| New implementation files | 3/3 |
| Validated file transfer | 24/24 |
| Post-transfer regression tests | 41/41 PASS |
| Unexpected changes | 0 |

Regenerated processed artifacts were not transferred to the
main repository because the existing numerical results were
preserved.

### 19.11 Remaining Technical Limitations

Configuration centralization covers the migrated parameters
within the automated analysis pipeline and data generators.

EDA and dashboard configuration migration is outside this
corrective cycle. Some internal algorithm settings remain
implementation-specific.

Arbitrary configuration changes are not guaranteed to be
compatible with the existing research design and validation
contracts.

Generator publication safeguards do not establish a complete
three-file transactional guarantee across the products,
panel and ground-truth datasets.

Concurrent execution, abrupt process termination and all
possible rollback failures have not been comprehensively
validated.

### 19.12 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Technically resolved findings | 12 |
| Remaining open findings | 6 |
| Proportion of audit findings resolved | 66.67% |

Resolved findings:

AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08,
AUD-09, AUD-12, AUD-15, AUD-16 and AUD-17.

Remaining findings:

AUD-06, AUD-10, AUD-11, AUD-13, AUD-14 and AUD-18.

The audit correction percentage measures progress against the
original audit findings. It does not establish overall project
completion or causal identification validity.

**AUD-16 Status:** TECHNICALLY RESOLVED WITHIN DOCUMENTED SCOPE

**AUD-17 Status:** TECHNICALLY RESOLVED AND VALIDATED

**Overall Audit Status:** PASS WITH REMAINING TECHNICAL AND
METHODOLOGICAL LIMITATIONS

---

## 20. Eleventh Corrective Action Cycle: SCM Methodology Assessment

**Assessment Date:** 22 December 2026

**Baseline Commit:** ceb5801

**Findings:** AUD-06, AUD-10 and AUD-11

### 20.1 SCM Model Classification

The observed-revenue SCM is distinguished from the two
generator-assisted expected-revenue SCM variants.

Lower error against expected ground truth does not establish
superior real-world causal estimation performance.

### 20.2 Multiple Placebo Windows

Three fake intervention days, 120, 150 and 180, were evaluated
using 60-day windows across five categories.

All 15 evaluations exclude the actual intervention period.

The original day-180 placebo results were reproduced.
Non-zero placebo gaps remain a methodological limitation.

Overlapping placebo windows are descriptive sensitivity checks,
not independent statistical tests.

### 20.3 Inventory-Constrained Benchmark

An analytical benchmark based on inventory-constrained Poisson
demand was implemented.

Daily replenishment consistency was validated across 146000
panel records. Unsupported replenishment configurations are
rejected.

| Metric | Result |
|---|---:|
| Category-day observations | 630 |
| Mean realized SCM gap | 28088.2050 |
| Unconstrained expected gap | 27332.8805 |
| Conditional inventory gap | 27332.8770 |
| Mean benchmark difference | -0.0036 |
| MAE against original benchmark | 29491.5043 |
| MAE against conditional benchmark | 29491.4986 |
| Observed stock limitation rate | 0.00% |

The conditional benchmark uses stored, rounded demand and price
values under verified daily inventory replenishment.

It does not reconstruct individual realized counterfactuals
or independently evolving inventory paths.

### 20.4 Technical Validation

| Validation component | Result |
|---|---|
| Existing pipeline tests | 24/24 PASS |
| Configuration and generator tests | 17/17 PASS |
| SCM methodology tests | 27/27 PASS |
| Total regression tests | 68/68 PASS |
| Existing pipeline stages | 18/18 PASS |
| Existing validated artifacts | 30/30 |
| New diagnostic artifacts | 4/4 byte identical |
| Processed CSV validation | 28/28 |
| Raw datasets preserved | 3/3 |
| Bootstrap estimates preserved | 600/600 |
| EDA artifacts preserved | PASS |
| Dashboard methodology integration | PASS |
| Existing ATT metrics preserved | 5/5 |
| Dashboard runtime exceptions | 0 |

### 20.5 New Deliverables

The methodology script and its regression tests are available
in evaluation/ and tests/.

The four new diagnostic CSV files are stored in
reports/scm_diagnostics/.

The diagnostics execute separately from the existing validated
18-stage pipeline and are not covered by its publication
rollback contracts.

### 20.6 Final Audit Status

| Audit | Status |
|---|---|
| AUD-06 | OPEN - ASSESSED WITH MITIGATION |
| AUD-10 | OPEN - ASSESSED WITH MITIGATION |
| AUD-11 | OPEN - ASSESSED WITH MITIGATION |

The methodological limitations remain explicitly documented.

### 20.7 Cumulative Progress

| Metric | Result |
|---|---|
| Original findings | 18 |
| Technically resolved | 12 |
| Additional open findings assessed | 3 |
| Pending new assessment | 3 |
| Total formally open findings | 6 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 83.33% |

These percentages do not represent overall project completion
or independently established causal validity.

**Batch 2 Status:** TECHNICALLY VALIDATED WITH RETAINED
METHODOLOGICAL LIMITATIONS

---

## 21. Twelfth Corrective Action Cycle: DML Balance and Overlap

**Assessment Date:** 22 December 2026

**Baseline Commit:** 56f5d93

**Findings:** AUD-13 and AUD-14

### 21.1 Original Balance and Overlap

The existing ATT propensity weighting procedure improved the
five measured continuous covariates, but none achieved the
absolute SMD threshold of 0.1.

The original effective control sample size was 46.379087.

ATT common support retained 16 treated and 57 control products.

### 21.2 Alternative Weighting Methods

Four methods were evaluated within the full sample and the
ATT empirical common-support sample.

- Unweighted comparison
- Existing ATT propensity odds
- Capped ATT odds at the 95th percentile
- Minimum-dispersion balancing weights

The optimization uses measured baseline covariates and category
membership without using post-treatment outcomes.

A fixed full-sample standard deviation denominator is retained
for comparable standardized mean differences across designs.

### 21.3 Full-Sample Balance Results

| Method | Maximum absolute SMD | Balanced covariates | Control ESS |
|---|---:|---:|---:|
| Unweighted | 0.948469 | 0/5 | 80.000000 |
| ATT propensity odds | 0.322454 | 0/5 | 46.379087 |
| Capped ATT odds | 0.338200 | 0/5 | 48.401675 |
| Minimum dispersion | 0.100000 | 5/5 | 33.596293 |

Minimum-dispersion balancing achieves the specified continuous
balance threshold and category balance within numerical tolerance.

The improvement is accompanied by reduced effective control
sample size and concentration on fewer control products.

### 21.4 Common-Support Balance Results

| Method | Maximum absolute SMD | Balanced covariates | Control ESS |
|---|---:|---:|---:|
| Unweighted | 0.404670 | 1/5 | 57.000000 |
| ATT propensity odds | 0.097844 | 5/5 | 39.668473 |
| Capped ATT odds | 0.086581 | 5/5 | 41.112159 |
| Minimum dispersion | 0.100000 | 5/5 | 44.086907 |

Restricted-sample balancing improves measured balance, but
excludes four treated products and 23 control products.

The restricted target population differs from the full ATT
target population.

### 21.5 Exploratory Outcome Sensitivity

| Method | Revenue change contrast | Units sold change contrast |
|---|---:|---:|
| Full-sample minimum dispersion | 35459.625931 | 24.625735 |
| Common-support minimum dispersion | 34005.469541 | 23.135318 |

These are exploratory weighted outcome-change contrasts, not
cross-fitted doubly robust ATT estimates.

Existing ATT estimates of 32208.218131 for revenue and
24.951879 for units sold are preserved.

### 21.6 Technical Validation

| Validation component | Result |
|---|---|
| Pipeline regression tests | 24/24 |
| Configuration and generator tests | 17/17 |
| SCM methodology tests | 27/27 |
| Balance and overlap tests | 21/21 |
| Total automated regression tests | 89/89 |
| Full pipeline stages | 18/18 |
| Existing validated artifacts | 30/30 |
| Processed CSV preservation | 28/28 |
| Byte-identical processed CSVs | 21 |
| Numerically equivalent processed CSVs | 7 |
| Standalone diagnostic artifacts | 9/9 |
| Post-regeneration diagnostic tests | 48/48 |
| Raw datasets preserved | 3/3 |
| Bootstrap estimates preserved | 600/600 |
| EDA artifacts preserved | PASS |

### 21.7 Environment and Reproducibility Correction

An initial full pipeline run selected global Python 3.14 instead
of the project Python 3.12 virtual environment and stopped at
the DML stage because scikit-learn was unavailable.

The failed-stage output restoration worked as designed.

Temporary regenerated outputs were restored and the pipeline
was successfully rerun using the project virtual environment.

The SCM reproducibility regression test retains byte-identical
comparison as its first check and permits strict numerical
equivalence using rtol=1e-12 and atol=1e-8.

No existing SCM implementation or validated numerical result
was replaced by this test portability adjustment.

### 21.8 Dashboard Integration

| Validation component | Result |
|---|---|
| Balance diagnostic sections | 4/4 |
| Full and common-support selection | 2/2 |
| Existing ATT metrics | 5/5 |
| SCM navigation | PASS |
| Robustness navigation | PASS |
| Runtime exceptions | 0 |
| Streamlit errors | 0 |

### 21.9 Diagnostic Deliverables

The new module is dml/dml_balance_overlap_diagnostics.py.

Its automated regression tests are in
tests/test_dml_balance_overlap.py.

Five diagnostic CSV files are available under
reports/dml_balance_diagnostics/.

The new diagnostics execute separately from the existing
18-stage validated pipeline and are not covered by its
stage-level publication rollback contracts.

### 21.10 Formal Methodological Assessment

| Audit finding | Status |
|---|---|
| AUD-13 | OPEN - ASSESSED WITH VALIDATED BALANCING MITIGATION |
| AUD-14 | OPEN - ASSESSED WITH VALIDATED SUPPORT DIAGNOSTICS |

Alternative balancing achieves the target for the selected
measured covariates, but does not eliminate the original
treatment assignment imbalance or unobserved confounding.

Limited empirical overlap remains a research limitation.

### 21.11 Cumulative Progress

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Technically resolved findings | 12 |
| Additional open findings assessed | 5 |
| Pending initial assessment | 1 |
| Total formally open findings | 6 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 94.44% |

AUD-18 remains pending further corrective assessment.

These metrics measure audit correction and assessment coverage,
not overall project completion or causal research validity.

**Batch 3 Status:** TECHNICALLY VALIDATED WITH RETAINED
METHODOLOGICAL LIMITATIONS

---

## 22. Thirteenth Corrective Action Cycle: Spillover and Formal Identification

**Assessment date:** 22 December 2026

**Audit finding:** AUD-18

**Status:** OPEN - ASSESSED WITH IMPLEMENTED MITIGATION

### 22.1 Original Finding

Separate spillover estimation and formal causal identification
were missing from the original analysis framework.

Both workflows have now been implemented and technically
validated.

### 22.2 Exposure Validation

| Component | Result |
|---|---:|
| Products | 100 |
| Treated products | 20 |
| Controls | 80 |
| Raw panel observations | 146000 |
| Direct treatment observations | 2520 |
| Amazon India spillover observations | 2520 |
| Meesho spillover observations | 2520 |
| Myntra spillover observations | 2520 |
| Total spillover observations | 7560 |

The competing marketplace exposures share the original
Flipkart product assignment.

### 22.3 Spillover Estimation

Product-level pre/post changes are estimated for demand,
units sold and revenue.

Adjusted regressions include baseline price, baseline demand,
pre-intervention outcome means and category indicators.

Nine estimates and 900 product-level outcome records
are generated.

HC3 uncertainty intervals are exploratory.

| Marketplace | Adjusted demand contrast | Adjusted revenue contrast (INR) |
|---|---:|---:|
| Amazon India | -6.407641 | -26448.70 |
| Meesho | -7.194360 | -27477.94 |
| Myntra | -5.298580 | -24446.93 |

Units-sold estimates equal demand estimates in the current
synthetic realization.

### 22.4 Synthetic Benchmark Assessment

| Marketplace | Expected demand effect | Expected revenue benchmark (INR) |
|---|---:|---:|
| Amazon India | -6.615025 | -23506.63 |
| Meesho | -7.681230 | -23858.67 |
| Myntra | -5.537501 | -20601.13 |

Expected sales and revenue benchmarks are conditional on
the validated inventory design.

They are not independently simulated realized counterfactuals.

Pre-intervention placebo contrasts are descriptive
falsification diagnostics, not proof of parallel trends.

### 22.5 Formal DoWhy Identification

Nine formal causal models use explicit assumed DAGs,
backdoor identification and additive linear regression.

ATT is requested as the target units.

All nine estimates match independent regression reconstruction.

Different adjustment specifications explain differences
between the baseline-adjusted and DoWhy estimates.

### 22.6 Refutation and Latent Confounding

Thirty random common-cause simulations per model produce
270 refutation simulations.

The alternative graph with an unobserved common cause
does not permit backdoor identification.

Random covariate stability cannot rule out actual
unobserved confounding.

### 22.7 Technical Validation

| Validation component | Result |
|---|---|
| Pipeline validation tests | 24/24 |
| Configuration and generator tests | 17/17 |
| SCM methodology tests | 27/27 |
| DML balance and overlap tests | 21/21 |
| Spillover regression tests | 33/33 |
| Total regression tests | 122/122 |
| Pipeline execution | 18/18 |
| Managed artifacts | 30/30 |
| Processed CSV validation | 28/28 |
| Byte-identical processed CSV files | 21 |
| Numerically equivalent processed CSV files | 7 |
| Previous diagnostic artifacts | 9/9 |
| New spillover artifacts | 7/7 |
| Individual bootstrap estimates | 600/600 |
| Raw datasets preserved | 3/3 |
| EDA tables preserved | 26/26 |
| EDA figures preserved | 22/22 |
| Pipeline exit code | 0 |

The complete pipeline executed in 163.33 seconds.

Numerical comparisons used rtol=1e-9 and atol=1e-6.

The confidence interval regression test uses the exact
normal critical value rather than the rounded value 1.96.

No estimator or confidence interval was changed.

### 22.8 Dashboard Integration

| Component | Result |
|---|---|
| Required section headings | 11/11 |
| Spillover metrics | 6/6 |
| Outcome selection | 3/3 |
| Existing ATT metrics | 5/5 |
| Existing SCM section | PASS |
| Runtime exceptions | 0 |
| Streamlit errors | 0 |

The dashboard includes exposure validation, adjusted
contrasts, exploratory intervals, benchmark comparisons,
placebo diagnostics, DoWhy results and the assumed DAG.

### 22.9 Deliverables and File Protection

Two new analytical modules, one test suite, seven diagnostic
artifacts and the updated dashboard were transferred.

All eleven transferred files matched the validated
review worktree.

Existing raw datasets and processed outputs were preserved.

The new modules execute separately from the original
18-stage pipeline and its stage-level validation contracts.

### 22.10 Remaining Methodological Limitations

Dependent assignment, interference, shared products,
unobserved confounding and assumption-dependent identification
remain unresolved methodological concerns.

The specified DAG is assumed, not empirically established.

The requested ATT and exploratory intervals do not
establish a general interference-aware causal effect.

AUD-18 remains formally open with implemented mitigation.

### 22.11 Updated Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Technically resolved findings | 12 |
| Additional open findings assessed | 6 |
| Pending initial assessment | 0 |
| Total formally open findings | 6 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 100.00% |

The formally open findings are AUD-06, AUD-10, AUD-11,
AUD-13, AUD-14 and AUD-18.

Assessment coverage is not overall project completion
or independently established causal validity.

**Batch 4 Status:** TECHNICALLY VALIDATED WITH RETAINED
METHODOLOGICAL LIMITATIONS

---

## 23. Complete System Integration and Execution Validation

**Validation date:** 22 December 2026

The previously corrected and assessed modules have been
integrated through a consolidated execution workflow.

This integration is supplementary technical work and
does not change the original audit finding count or
formal methodological resolution status.

### 23.1 Integration Framework

The complete runner coordinates six execution groups
while preserving the original 18-stage pipeline.

Standalone output contracts, regeneration checks,
controlled rollback, execution logging and fingerprint
verification are implemented.

Automatic raw dataset regeneration is disabled.

### 23.2 Final Integration Validation

| Validation component | Result |
|---|---|
| Complete execution stages | 6/6 |
| Core analysis stages | 18/18 |
| Analytical artifacts | 95/95 |
| Regression suites | 7/7 |
| Automated regression tests | 156/156 |
| Byte-identical analytical artifacts | 86 |
| Numerically equivalent artifacts | 8 |
| Execution metadata updates | 1 |
| Artifact fingerprints | 95/95 |
| Raw dataset fingerprints | 3/3 |
| Execution exit code | 0 |
| Execution time | 231.624 seconds |
| Dashboard execution metrics | 6/6 |
| Failed execution handling | PASS |
| Missing report handling | PASS |
| Changed artifact detection | PASS |
| Runtime exceptions | 0 |

### 23.3 Dashboard Execution Status

The dashboard now distinguishes local execution status
from stored-output file integrity.

Successful fingerprints verify recorded artifact and
raw dataset consistency.

Missing, failed or changed-output conditions receive
explicit status reporting.

Runtime reports are excluded from Git and are generated
locally during complete execution.

### 23.4 Remaining Limitations

The consolidated workflow is not an atomic transaction.

Hard process termination and concurrent standalone
script execution are not fully protected.

File fingerprints do not establish source-code
provenance or independent causal validity.

### 23.5 Cumulative Audit Status

| Metric | Result |
|---|---|
| Original audit findings | 18 |
| Technically resolved findings | 12 |
| Open findings assessed | 6 |
| Pending initial assessments | 0 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 100.00% |

The six formally open methodological findings remain
AUD-06, AUD-10, AUD-11, AUD-13, AUD-14 and AUD-18.

**Complete System Integration Status:** TECHNICALLY VALIDATED

Refer to reports/COMPLETE_PROJECT_EXECUTION_REPORT.md
for consolidated execution and operational details.

---

## 24. Internship Requirement Alignment: ATE, CATE and Direct DoWhy

### 24.1 Implementation

Explicit cross-fitted ATE and category-conditioned CATE estimation
were added on 23 December 2026.

Direct-effect DoWhy identification, visual DAG generation,
independent OLS reconstruction and refutation were also implemented.

### 24.2 Technical Validation

| Validation component | Result |
|---|---|
| Complete execution groups | 8/8 |
| Managed analytical artifacts | 103/103 |
| Regression tests | 185/185 |
| Existing analytical artifacts preserved | 95/95 |
| Supplementary balance artifacts preserved | 7/7 |
| Raw datasets preserved | 3/3 |
| Dashboard sections | 7/7 |
| Runtime exceptions | 0 |
| Unexpected differences | 0 |

### 24.3 Remaining Methodological Limitations

The new estimates do not eliminate residual confounding,
limited common support, dependent assignment or interference.

The graph-based additive estimate and AIPW estimate differ
under their respective model specifications.

The original audit resolution remains 12/18 (66.67%).
Six formally open findings retain their assessed status.

### 24.4 Internship Deliverables

The explicit ATE/CATE and direct DoWhy implementation requirements
now have corresponding technically validated modules.

The real-data ingestion requirement, interactive pricing
scenario simulation, executive pricing report and deployment
require further completion or assessment.

See reports/ATE_CATE_ANALYSIS_REPORT.md.

**Batch 5 Status:** TECHNICALLY VALIDATED WITH RETAINED
METHODOLOGICAL LIMITATIONS

---

## 25. Internship Requirement Alignment: Interactive Pricing Simulator

### 25.1 Implementation

On 23 December 2026, the interactive counterfactual pricing
scenario engine and Streamlit dashboard section were implemented.

The simulator incorporates configurable pricing reductions,
assumed elasticity, competitor spillovers and analytical
inventory-constrained Poisson sales expectations.

### 25.2 Technical Validation

| Validation | Result |
|---|---|
| New scenario regression tests | 25/25 |
| Complete execution groups | 9/9 |
| Managed artifacts | 105/105 |
| Regression tests | 210/210 |
| Previous artifacts preserved | 103/103 |
| Supplementary artifacts preserved | 7/7 |
| Raw datasets preserved | 3/3 |
| Dashboard sections | 8/8 |
| Runtime exceptions | 0 |
| Unexpected reproducibility differences | 0 |

### 25.3 Interpretation

The simulator uses generator-informed baseline demand and
explicit scenario assumptions.

It does not establish continuous causal price-response effects,
eliminate confounding or resolve interference-related inference
limitations.

The original audit resolution remains 12/18 (66.67%).

### 25.4 Remaining Internship Deliverables

- Executive causal pricing report.
- Final internship requirement alignment and methodological review.
- Confirmation of acceptable data-source scope.
- Dashboard deployment and independent deployment verification.

See reports/PRICING_SCENARIO_ANALYSIS_REPORT.md.

**Batch 6 Status:** TECHNICALLY VALIDATED WITH RETAINED
METHODOLOGICAL LIMITATIONS

---

## 26. Internship Requirements Alignment and Supplementary Diagnostics

The implementation adds external-data ingestion capability,
marketplace-level control-cohort SCM and extended DML feature
sensitivity.

All 260 regression tests and 112 managed artifact checks passed
in the isolated review environment.

Existing analytical results were preserved or numerically
reproduced without unexpected differences.

The original formal audit resolution remains 12/18 (66.67%),
with all 18 findings resolved or assessed.

External observed datasets, unobserved confounding, limited
overlap and interference-aware identification remain limitations.

Live dashboard deployment and data-scope confirmation are pending.

See [Internship Requirements Compliance](INTERNSHIP_REQUIREMENTS_COMPLIANCE.md).

---


## 27. Assignment Design Sensitivity Diagnostics

On 28 December 2026, exact first-order inclusion probability
calculations were implemented for the fixed synthetic catalog
under the configured weighted assignment design.

Additional balance, effective sample size and supplementary
weighted effect estimates were independently reconstructed.

The complete isolated execution passed all 285 regression
tests and validated 116 managed artifacts.

The additional diagnostics provide evidence of remaining
imbalance, weight concentration and specification sensitivity.

AUD-13, AUD-14 and AUD-18 retain their formally open status.

Formal audit resolution remains 12/18 (66.67 percent).

Existing primary analytical models and raw data were preserved.

See [Assignment Design Sensitivity Report](ASSIGNMENT_DESIGN_SENSITIVITY_REPORT.md).

---


## 28. Final SCM Methodology Assessment

On 28 December 2026, the remaining SCM audit findings
AUD-06, AUD-10 and AUD-11 were reassessed.

The actual first 60-day absolute mean SCM gap exceeded
the maximum absolute mean placebo gap in all five categories.

The treated post-intervention Flipkart cohort contained
zero actual stock-limited observations.

The additional evidence is descriptive and does not
establish exact randomization inference or paired
realized counterfactual outcomes.

All three findings retain their formally open status.

No existing analytical implementation or managed
artifact was modified.

See [Final SCM Methodology Assessment](SCM_FINAL_METHODOLOGY_ASSESSMENT.md).

---

**End of Report**
