# Final SCM Methodology Assessment

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Date:** 28 December 2026

**Verified baseline commit:** 29cf017

## 1. Objective

Reassess the remaining SCM audit findings AUD-06,
AUD-10 and AUD-11 without changing the validated
primary analytical models or raw datasets.

## 2. Generator Dependence: AUD-06

The original realized-revenue SCM uses observed
simulated realized revenue.

The two expected-revenue SCM specifications use
generator-generated expected demand and remain
classified as generator-assisted diagnostics.

The observed-outcome specification is retained as
the primary SCM model.

Generator-assisted specifications are not evidence
of superior real-world forecasting or causal validity.

## 3. Equal-Duration Placebo Assessment: AUD-10

Existing placebo windows begin on days 120, 150
and 180, with 60 evaluation days each.

All fifteen category-window combinations remain
strictly within the pretreatment period.

The actual first 60 intervention days, from day
240 through day 299, were reconstructed using
the committed primary SCM donor weights.

The actual mean gap was compared with the
maximum absolute mean placebo gap in each category.

| Category | Actual 60-day mean gap | Maximum absolute placebo gap | Ratio |
|---|---:|---:|---:|
| Beauty & Personal Care | 22457.5883 | 10434.9312 | 2.1522 |
| Electronics | 21577.3063 | 10403.5025 | 2.0740 |
| Fashion | 30939.6603 | 20841.9014 | 1.4845 |
| Grocery & Daily Essentials | 13647.2091 | 5504.9391 | 2.4791 |
| Home & Kitchen | 37875.3009 | 8353.9646 | 4.5338 |

Values are INR per product per day.

All five categories show a larger absolute mean
gap during the first sixty intervention days
than the maximum absolute mean placebo gap.

This constitutes descriptive sensitivity evidence.

The actual model uses 239 pretreatment days,
whereas the placebo models use shorter training
windows. The comparisons therefore do not constitute
exact randomization inference or independent
statistical significance tests.

## 4. Counterfactual Benchmark Assessment: AUD-11

| Metric | Result |
|---|---:|
| Mean realized SCM revenue gap | 28088.205031 |
| Mean unconstrained expected gap | 27332.880516 |
| Mean conditional inventory expected gap | 27332.876954 |
| Mean benchmark difference | -0.003561 |
| Treated post-intervention observations | 2520 |
| Actual stock-limited observations | 0 |

The conditional inventory expected benchmark
is almost identical to the unconstrained benchmark
under the existing synthetic configuration.

No actual stock-limited observations were found
among the treated post-intervention Flipkart records.

This finding is specific to the existing dataset
and does not establish that inventory constraints
are irrelevant in other marketplace environments.

The conditional expected benchmark should not
be represented as a separately realized paired
counterfactual outcome.

## 5. Reproduction Procedure

1. Filter the daily panel to Flipkart.
2. Select intervention days 240 through 299.
3. Calculate category-level average treated revenue.
4. Construct the synthetic trajectory using the
   committed category-specific donor weights.
5. Calculate the mean treated-minus-synthetic gap.
6. Compare it with the maximum absolute mean
   placebo gap from the three existing 60-day windows.
7. Verify stock limitation using demand greater
   than starting inventory in the treated post period.

## 6. Final Audit Status

| Finding | Status |
|---|---|
| AUD-06 | Open with assessed mitigation |
| AUD-10 | Open with additional sensitivity evidence |
| AUD-11 | Open with assessed benchmark mitigation |

The original audit resolution remains 12/18
findings (66.67 percent).

No additional analytical artifacts are added
to the managed execution inventory.

## 7. Technical Scope

The previously validated execution inventory remains:

- 12 execution groups.
- 18 core analytical stages.
- 116 managed analytical artifacts.
- 14 regression suites.
- 285 regression tests.
- Three preserved raw datasets.

No primary SCM model, existing analytical output,
dashboard component or raw dataset was modified
during this documentation-only assessment.

## 8. Conclusion

The existing SCM implementation produces
reproducible counterfactual estimates with
additional supportive temporal diagnostics.

Nevertheless, expected-outcome alignment,
residual temporal instability and the absence
of paired realized counterfactuals remain
research limitations.

The results must remain qualified as synthetic,
model-dependent analytical evidence.
