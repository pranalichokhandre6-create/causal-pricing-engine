# Independent DoWhy and Formal Causal Identification Review

## 1. Review Scope

This review independently examined the direct-treatment and spillover DoWhy implementations in the separate review clone.

- Branch: `siddhi-dowhy-independent-review`
- Starting commit: `29c4c450e7476064b380e9330ae86bb25f943706`
- Dataset: Synthetic Indian E-Commerce Marketplace Dataset
- Review focus: data and exposure validation, causal DAGs, identification, estimation, independent OLS reconstruction, refutation checks, test execution, and reproducibility of diagnostic outputs.

The review was performed in the separate clone. The original project working directory was not used for these changes.

## 2. Environment

- Python: 3.12.16
- DoWhy: 0.14
- Pandas: 3.1.2
- NumPy: 2.4.6
- Statsmodels: 0.15.0
- Dependency check: `pip check` completed with `No broken requirements found`.

## 3. Dataset and Research Design

The reviewed synthetic panel contains:

- 100 products across 5 categories.
- 4 marketplaces.
- 365 daily observations per product-marketplace combination.
- 146,000 product-marketplace-date observations.
- 20 treated products and 80 control products.
- 4 treated and 16 control products in each category.
- Pre-treatment period: 239 days.
- Post-treatment period: 126 days.

The direct intervention is a 10% price reduction on Flipkart for treated products, beginning on 28 August 2025.

The spillover design applies a 5% expected-demand reduction to treated products on Amazon India, Meesho, and Myntra.

Exposure validation confirmed:
- Direct exposed observations: 2,520.
- Spillover exposed observations: 7,560.
- No overlap between direct and spillover exposure flags was reported by the validation checks.

The data are synthetic. The review does not establish that the simulated relationships represent real marketplace behaviour.

## 4. Execution and Test Results

### Direct DoWhy

The direct DoWhy module executed successfully for both outcomes:
- `revenue_change`
- `units_sold_change`

Both estimates were reconstructed using an independent Statsmodels OLS specification and matched the DoWhy estimates.

Direct estimates:
- Revenue change: 40,004.524372
- Units-sold change: 24.702508

Direct DoWhy test suite: 13 tests passed.

### Spillover DoWhy

The spillover DoWhy module executed successfully for all 9 marketplace-outcome combinations.

The estimates were:

| Marketplace | Outcome | DoWhy estimate |
|---|---|---:|
| Amazon India | demand_change | -6.361284 |
| Amazon India | units_sold_change | -6.361284 |
| Amazon India | revenue_change | -15,772.219039 |
| Meesho | demand_change | -7.158597 |
| Meesho | units_sold_change | -7.158597 |
| Meesho | revenue_change | -16,838.331161 |
| Myntra | demand_change | -5.547766 |
| Myntra | units_sold_change | -5.547766 |
| Myntra | revenue_change | -14,913.200566 |

Spillover test suite: 33 tests passed.

### Complete test suite

The complete test suite finished successfully:

- Total tests: 260
- Passed: 260
- Failed: 0

Some tests intentionally exercise controlled failure and recovery paths. These were successful test cases; the overall suite ended with `OK`.

## 5. Independent OLS Reconstruction

All 11 DoWhy estimates were independently reconstructed using OLS.

- Direct models: 2.
- Spillover models: 9.
- Maximum absolute difference between DoWhy and independent OLS: approximately 1.055013854 × 10^-10.
- Matching tolerance: 1 × 10^-6.
- Result: all 11 estimates matched within tolerance.

This confirms numerical agreement between the implemented DoWhy linear-regression estimates and the independent OLS reconstructions. It does not independently prove that the causal assumptions are correct.

## 6. Estimands and Identification

The direct implementation requests an Average Treatment Effect (ATE).

The spillover implementation requests an Average Treatment Effect on the Treated (ATT).

Both implementations use DoWhy's `backdoor.linear_regression` estimator under their specified causal graphs. The code also reconstructs the linear regression independently and checks agreement.

The estimates should therefore be interpreted as model-based additive effects conditional on the specified graph, adjustment choices, sample construction, and linear-regression assumptions.

Identification under a specified DAG is not proof that the DAG represents the true data-generating process.

## 7. DAG and Adjustment-Set Review

The reviewed research design and DAG documentation distinguish baseline characteristics, treatment assignment, intervention, mediators, outcomes, and spillover pathways.

Important modelling considerations:

- Baseline category, base price, and base demand are relevant to treatment assignment and outcome modelling.
- Selling price is a mediator of the direct price intervention. Automatically adjusting for it may remove part of the total treatment effect.
- Competitor average price may be post-treatment and requires careful causal justification before adjustment.
- Starting and ending inventory may be affected by prior sales or treatment and should not automatically be treated as baseline confounders.
- `expected_demand` is a generator diagnostic and should not be used as an ordinary predictor.
- The documented DAGs encode assumptions; they do not establish those assumptions empirically.

The direct and spillover implementations use different outcome samples and estimands. Their estimates should not be treated as interchangeable.

## 8. Refutation and Latent-Confounding Checks

The direct implementation ran 30 random-common-cause refutation simulations for each of its 2 outcomes.

The spillover implementation ran 30 simulations for each of its 9 marketplace-outcome models.

The implementations also assessed alternative graphs containing a latent common cause. These alternative graphs were not backdoor identified by the reviewed DoWhy checks.

DoWhy emitted warnings that one variable was assumed unobserved because it was not present in the observed dataset.

These checks are useful sensitivity exercises, but they do not prove the absence of unobserved confounding. Random-common-cause refutation is not a substitute for validating the causal graph or conducting a complete sensitivity analysis over plausible confounding strengths.

## 9. Baseline Balance and Overlap Concerns

The treatment assignment is category-stratified, with 4 treated and 16 control products in each category.

However, baseline numerical characteristics are not closely balanced:

| Variable | Treated mean | Control mean | Standardized mean difference |
|---|---:|---:|---:|
| Base price | 3,277.8345 | 5,377.6281 | -0.760588 |
| Base demand | 147.9000 | 104.9125 | 0.866906 |

These standardized differences indicate substantial baseline imbalance in base price and base demand despite category balance.

The observed ranges overlap, but range overlap alone does not establish conditional overlap or positivity.

The `selection_weight` field should not be interpreted as a validated propensity score or a true treatment probability. The review did not establish propensity-score overlap through an estimated propensity model and distribution diagnostics.

The estimates rely on the specified adjustment model; the imbalance makes careful qualification of causal interpretation important.

## 10. Spillover Estimates and Benchmark Comparison

The conventional spillover analysis regenerated its five diagnostic CSV outputs, including exposure validation, product-level changes, effect estimates, expected benchmarks, and benchmark comparisons.

The adjusted spillover estimates had negative directions across the three affected marketplaces. The expected benchmark comparisons also had negative directions, but the estimated magnitudes differed from the benchmark magnitudes.

For revenue, the absolute differences between adjusted estimates and expected benchmark effects were approximately:

- Amazon India: 2,942.07
- Meesho: 3,619.27
- Myntra: 3,845.80

These differences should be reported rather than treated as a successful numerical recovery of the benchmark.

The demand-change and units-sold-change estimates are identical within each marketplace in both the reviewed DoWhy output and the conventional adjusted analysis. This is a diagnostic observation that merits further investigation; this review does not establish its cause.

The benchmark data represent generator-based expected outcomes, not paired realized counterfactual outcomes. They should not be described as directly observed counterfactual ground truth.

## 11. Data Integrity and Reproducibility

The SHA-256 hashes of all three raw input files were checked before and after analysis.

The hashes matched the recorded starting values:

- `daily_marketplace_panel.csv`: `a1c43894ec00c08a75b24dac442f24c3b64ef2490d58d38074766f8f9807b850`
- `ground_truth_effects.csv`: `c752e08ad050e823177ebd7dafda11fa9270ee10102553b45bb1650e262ab325`
- `products.csv`: `e408df352e11d8d36c207ea4567847de3ba5a6d3e6bc6300f0a9772bc4df700f`

All three raw input files remained unchanged.

Regenerated diagnostic CSVs were compared with their pre-run copies. The observed differences were limited to very small floating-point precision variations, with no substantive or structural changes. The four changed tracked diagnostic CSVs were restored to their committed versions so that regenerated outputs are not included in this review commit.

The full dataset-generation pipeline was not independently rerun as part of this review. Successful analysis execution and test results should not be interpreted as a complete independent reproduction of the original data-generation process.

## 12. Limitations

1. The dataset is synthetic and cannot establish real-world marketplace effects.
2. The causal estimates depend on the assumed DAGs, adjustment sets, sample construction, and linear-regression specifications.
3. Baseline imbalance in base price and base demand raises concerns about comparability and overlap.
4. The latent-confounding checks do not rule out unobserved confounding.
5. Expected benchmark outcomes are generator-based expectations, not paired realized counterfactual observations.
6. Demand and units-sold estimates are identical within each marketplace and require further investigation.
7. The documented demand-generation process uses a fixed price-elasticity assumption of 1.5; the product-level `price_elasticity` field is not independently applied as a product-specific elasticity in that generator logic.
8. A dedicated spillover DML implementation was not part of the reviewed implementation.
9. The full dataset generator was not independently rerun.

## 13. Overall Assessment

The direct and spillover DoWhy modules executed successfully. Their 11 estimates matched independent OLS reconstructions within the specified numerical tolerance. The dedicated direct and spillover test suites passed, and the complete 260-test suite finished successfully.

Raw input integrity was preserved, dependency checks passed, and regenerated tracked diagnostic outputs were restored after comparison.

The review nevertheless identifies material qualifications for causal interpretation: baseline imbalance, unverified conditional overlap, dependence on assumed DAGs, possible latent confounding, divergence from expected benchmark magnitudes, and identical demand and units-sold estimates.

**Conclusion:** The reviewed implementation and its numerical outputs are reproducible under the tested environment and specifications. The results should be presented as conditional, model-based estimates from a synthetic research design, not as independently established causal effects or proof of real-world marketplace impact.


## 14. Team Leader Verification Addendum

**Verification date:** 27 December 2026

**Verified main repository commit:** `cbfb482`

**Prepared by:** Project Team Leader

This addendum records subsequent team-leader verification
and methodological clarifications. Sections 1-13 remain
the original independent review submission.

### 14.1 Verification of reported numerical estimates

All 11 reported DoWhy effect estimates were compared with
the committed analytical results. The reported values
matched to the displayed numerical precision.

The agreement between DoWhy and OLS is a numerical
consistency check of the additive regression specification.
It is not independent proof of causal identification.

### 14.2 Standardized mean difference methodology

The independent review used a sample-size-weighted pooled
sample variance:

    pooled_variance =
        ((n_t - 1) * s_t^2 + (n_c - 1) * s_c^2)
        / (n_t + n_c - 2)

    SMD = (treated_mean - control_mean)
          / sqrt(pooled_variance)

The existing covariate balance diagnostics use the
equal-group variance convention:

    pooled_variance = (s_t^2 + s_c^2) / 2

Both calculations were independently reconstructed from
the committed product dataset.

| Covariate | Sample-size-weighted SMD | Equal-group variance SMD |
|---|---:|---:|
| Base price | -0.760588 | -0.751841 |
| Base demand | 0.866906 | 0.943996 |

The numerical differences arise from different denominator
conventions rather than inconsistent source data.

Both conventions indicate substantial baseline imbalance.

### 14.3 Treatment assignment and adjustment set

The authoritative product generator computes the relative
selection weight as base demand divided by base price.

Treatment assignment uses weighted sampling without
replacement separately within each product category,
selecting four treated products per category.

The selection weight is not a propensity probability.

The identified adjustment set recorded for both direct
and spillover DoWhy analyses contains:

- Base demand.
- Base price.
- Category indicator 0: Electronics.
- Category indicator 1: Fashion.
- Category indicator 2: Grocery & Daily Essentials.
- Category indicator 3: Home & Kitchen.

Beauty & Personal Care is the reference category.

These observed characteristics are consistent with the
documented treatment assignment mechanism.

In the specified reduced-form DAG, the pretreatment
outcome is represented as a descendant of baseline
characteristics and a predictor of outcome change.
It is not specified as a cause of treatment assignment.

Its absence from the recorded adjustment set is consistent
with the specified backdoor graph. This conclusion depends
on the graph assumptions and does not prove that all
relevant confounders have been observed.

### 14.4 Raw dataset fingerprint verification

All three committed raw datasets were independently
compared with the SHA-256 fingerprints reported in
Section 11.

| Raw dataset | Verification |
|---|---|
| daily_marketplace_panel.csv | MATCH |
| ground_truth_effects.csv | MATCH |
| products.csv | MATCH |

No raw dataset changes were introduced by this addendum.

### 14.5 Execution evidence

The independent reviewer reported successful execution
of all 260 regression tests.

The reviewer's original execution logs were not supplied
for separate inspection during this team-leader review.

A separate team-leader complete project execution on
27 December 2026, through the new central launcher,
also reported 112 validated analytical artifacts,
260 passed regression tests, and preservation of
all three raw datasets.

This provides additional technical validation evidence,
but does not replace inspection of the independent
reviewer's original execution logs.

### 14.6 Final team-leader assessment

The independent review is accepted as a technical and
methodological review deliverable.

The reported estimates are consistent with the committed
analytical results, and the SMD discrepancy has been
reconciled through explicit formula verification.

The review does not establish real-world causal effects
or eliminate the methodological limitations documented
in Sections 9, 10 and 12.

Acceptance of this report does not imply resolution of
all methodological findings from the original project audit.

No existing analytical models, datasets, dashboard
components or managed analytical outputs are modified
as part of this report integration.
