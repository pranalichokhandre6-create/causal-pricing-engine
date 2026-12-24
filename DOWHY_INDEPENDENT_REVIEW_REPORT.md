# DoWhy Independent Review Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing  
**Review focus:** Existing DoWhy spillover identification and validation evidence  
**Status:** Partial independent code review; repository execution and direct-effect review remain outstanding.

## 1. Executive summary

The supplied spillover DoWhy script has useful engineering safeguards: it validates exposure before analysis, builds product-level samples for each marketplace/outcome, calls DoWhy identification with `proceed_when_unidentifiable=False`, stops when a backdoor estimand is unavailable, reconstructs the additive regression with statsmodels, checks matrix rank, runs a seeded `random_common_cause` refuter, and tests an alternative graph containing a latent common cause.

These checks support internal consistency and reproducibility. They do **not** prove that the DAG is correct, that all confounders are observed, that the estimate is causal, or that the random-common-cause test establishes robustness to unmeasured confounding.

Main concerns:
1. The script assumes every candidate covariate is a cause of both assignment and outcome, but does not demonstrate that each arrow is supported by the actual assignment/outcome generator.
2. The previously supplied illustrative treatment generator uses baseline demand, promotion rate and seasonality in treatment priority. The spillover script adjusts for baseline demand but not promotion rate or seasonality. This must be reconciled against the authoritative spillover assignment code; the earlier generator was explicitly illustrative, so it is not proof of omission in the repository implementation.
3. Statsmodels OLS reconstructs the same additive regression used by DoWhy. This is a software consistency check, not an independent causal estimator.
4. `random_common_cause` adds an independent random variable; it is not a realistic test of a confounder that affects both treatment and outcome.
5. The latent-confounder graph demonstrates dependence on the no-unmeasured-confounding assumption, but does not quantify the strength of confounding needed to alter the result.
6. The supplied tests validate stored outputs and arithmetic identities, but do not independently establish causal identification, positivity, correct exposure mapping or robustness.

**Overall conclusion:** The supplied workflow is a useful conditional, additive, model-based diagnostic. The available evidence does not justify an unqualified claim that spillover causal effects have been independently validated.

## 2. Scope and evidence boundary

Reviewed materials:
- User-supplied spillover DoWhy Python script.
- Supplied unittest file `turn13file0` (33 tests).
- Previously supplied conceptual DAG and illustrative treatment-assignment generator.

Not supplied for this review:
- Full `evaluation/spillover_effect_analysis.py` implementation and configuration.
- Actual `spillover_dowhy_identification.csv` numerical output and `spillover_assumed_dag.dot`.
- Direct-effect DoWhy module and its results.
- Clean-run execution log, package versions, starting commit or independent reproduction.

No numerical DoWhy effect or refutation result is asserted in this report. Findings below are code-level observations unless explicitly stated otherwise.

## 3. Treatment, unit, outcomes and estimand

The script uses `assigned` as treatment and `change` as outcome, calling `product_changes(panel, marketplace, outcome)` for each affected marketplace and each outcome in `OUTCOMES`. The supplied tests expect 100 products per marketplace/outcome, 20 treated and 80 controls, across three marketplaces and three outcomes (nine result rows).

The repository report should define exactly what `assigned=1` means in each marketplace: assigned spillover exposure, exposure proxy, or realized exposure. These are not interchangeable. It should also specify how `change` is calculated for demand, units sold and revenue: pre/post date windows, aggregation, units, missing-day rules and sign convention.

The requested target is `att`. State the estimand in plain language: average effect among products assigned the defined spillover exposure in a specified affected marketplace, on the specified outcome change, under the stated graph and assumptions. Explain whether exposure is marketplace-specific and how cross-marketplace interference is represented.

## 4. DAG and adjustment set

### Graph encoded by the script

The supplied code creates:
- `assigned -> change`;
- for each adjustment candidate `X`: `X -> assigned`, `X -> pre_mean`, and `X -> change`;
- `pre_mean -> change`;
- in the alternative graph, `latent_common_cause -> assigned` and `latent_common_cause -> change`.

The candidate adjustment variables are `base_price`, `base_demand` and one-hot category indicators. `pre_mean` is standardized but is not included in the adjustment candidate list.

### Positive features

- Category is one-hot encoded with a reference category, rather than treated as a continuous integer.
- A category-indicator mapping is recorded.
- The DAG is passed explicitly to DoWhy.
- Identification is not forced when DoWhy reports non-identification.
- The code checks that the returned adjustment set contains the candidate variables.
- The design matrix rank is checked before OLS reconstruction.

### Methodological concerns

**Edges are assumptions, not facts.** The script makes every candidate a cause of both treatment and outcome. This needs evidence from the authoritative generator and temporal ordering. A variable can predict the outcome without causing treatment, and a variable associated with treatment need not be a confounder.

**Potentially omitted assignment causes.** The earlier illustrative generator's treatment priority uses baseline demand, promotion rate and seasonality. Promotion and seasonality do not appear in this spillover script's adjustment candidates. Inspect the actual spillover exposure generator and include these variables only if it confirms that they are pre-treatment common causes of `assigned` and `change`.

**Ambiguous `pre_mean` role.** The graph makes `pre_mean` a cause of the outcome change, but not of assignment, so it is not a confounder in the encoded graph. Establish whether it is only a prognostic pre-period summary or also an input to assignment. If it affects assignment, the current graph/adjustment set may be incomplete.

**Potential overadjustment/collider risk.** The code does not establish whether every variable is pre-treatment or whether any is a mediator, collider, proxy or descendant of exposure. Verify variable timing and role; do not adjust for post-treatment variables when estimating a total spillover effect.

**Latent graph.** Adding an unobserved common cause is a useful stress scenario. Failure to identify a backdoor effect under that graph means the chosen observed-data backdoor route is unavailable under that graph. It does not measure bias magnitude in the original estimate.

**Required improvement:** Add an edge-justification table listing each node, measurement time, causal role, source in the assignment/outcome generator and rationale for every arrow. Distinguish assignment causes, baseline outcome causes, prognostic predictors, proxies, mediators and unmeasured common causes. Derive the adjustment set from the defensible graph rather than requiring every candidate predictor automatically.

## 5. Identification assumptions

| Assumption | Review assessment |
|---|---|
| Conditional exchangeability | Not established by code. Depends on completeness and correct adjustment of common causes of assignment and outcome. |
| Positivity / overlap | The supplied script does not show propensity/common-support diagnostics. 20/80 counts alone do not establish overlap. |
| Consistency | Requires a precise, stable definition of spillover exposure and treatment versions across products/marketplaces. |
| Interference / exposure mapping | Central to this task. Define what interference remains after conditioning on assigned exposure, and why the chosen exposure mapping is sufficient. |
| Temporal ordering | Confirm all adjustment variables precede exposure and outcome windows in the actual data-generation code. |
| Functional form | Additive linear regression assumes a constant treatment coefficient unless interactions are included. |
| Measurement error | Exposure misclassification and measurement error are not assessed by the supplied code. |

`identified_under_specified_graph=True` means DoWhy found an identification expression under the graph supplied to it. It is not empirical proof that the graph's assumptions hold.

## 6. Effect estimation and regression comparison

The script estimates with `backdoor.linear_regression`, control 0, treatment 1 and `target_units="att"`. This is interpretable but depends on the specified graph, additive functional form, measured confounders and adequate overlap.

The statsmodels regression uses a constant, `assigned` and the identified adjustment variables. Equality with the DoWhy coefficient is useful for detecting design-matrix or implementation discrepancies. It is **not an independent causal estimate**, because it reconstructs the same additive regression. Label it “OLS implementation reconstruction check”, not “independent causal validation”.

With no treatment interactions, the additive linear model has a constant treatment effect; its model-implied ATT and ATE are numerically the same. Therefore the `att` label does not demonstrate heterogeneous treatment effects among treated products. If heterogeneity matters, model and justify it explicitly.

The supplied script does not export standard errors or confidence intervals. Do not infer significance from point estimates or the refuter. Any interval should use inference appropriate to the actual assignment mechanism and product/marketplace dependence; a naive iid OLS interval may be inappropriate.

## 7. Refutation and sensitivity

### Random common cause

The code runs `random_common_cause` with 30 simulations, seed 42 and one worker. This is reproducible and useful as a perturbation check. An independent random variable is not a plausible omitted confounder that causes both assignment and outcome. Stability under this test does not establish robustness to unmeasured confounding.

Report the original estimate, refuted estimate, signed and absolute changes, simulations, seed and the exact DoWhy result. Do not treat a small change as proof of validity.

### Latent common-cause graph

This scenario appropriately highlights dependence on the no-unmeasured-confounding assumption. It is not a quantitative sensitivity analysis. Add, if required, a bias-function or omitted-variable sensitivity analysis, plausible ranges for confounder-treatment and confounder-outcome associations, and a tipping-point analysis.

### Other checks absent from supplied script

No placebo-treatment refuter, subset refuter, negative-control outcome, alternative defensible adjustment-set analysis or explicit exposure-mapping sensitivity is shown. Add only scientifically justified checks and explain their target; more refuters do not compensate for a misspecified design.

## 8. Review of the 33 supplied tests

The tests cover raw panel/truth row counts, unique panel keys, direct/spillover exposure counts and marketplace assignment, non-simultaneous flags, exposure validation and deliberate corruption, product-level row counts/keys, product-change reconstruction, effect coverage and sample counts, finite values, positive HC3 standard errors, exploratory interval arithmetic, benchmark comparison arithmetic, DoWhy result coverage, stored identification flags, DoWhy/OLS equality, 30 simulation count, refutation-difference arithmetic, latent-graph non-identification, ATT label, DAG artifact nodes and expected output inventory.

Limitations:
1. Most checks validate output shape or arithmetic, not causal identification from raw data.
2. The test checks a stored identification Boolean; it does not independently reconstruct the graph and invoke DoWhy.
3. DoWhy/OLS equality is expected because both use the same additive regression design.
4. The test checks the requested refutation count, not the validity of the refuter for the assignment design or the behavior/distribution of the refuted estimates.
5. The latent test checks a stored Boolean; it does not establish that the omitted-confounder graph is the correct alternative.
6. No positivity, confounder completeness, effect heterogeneity, quantitative unmeasured-confounding sensitivity or alternative DAG test is shown.
7. Clean-clone reproduction and package-version compatibility are not verified.
8. The exact artifact inventory check is useful for scope control but may fail if unrelated files are added to that directory; document the intended contract.

**Test conclusion:** The 33 tests provide useful pipeline and consistency coverage, but they are not a causal-validity certification.

## 9. Priority improvements

### Critical before stronger causal claims
1. Inspect the authoritative spillover assignment/exposure generator and trace every input to `assigned`.
2. Reconcile the DAG and adjustment set with the actual assignment and outcome mechanisms.
3. Resolve whether promotion and seasonality are common causes and adjust if supported by the authoritative generator.
4. Document exposure mapping, interference assumptions and target population for each marketplace.
5. Add marketplace-specific overlap/common-support diagnostics.
6. Relabel OLS as a reconstruction check, not independent causal validation.

### High priority
7. Add quantitative unmeasured-confounding sensitivity analysis.
8. Evaluate alternative defensible DAGs/adjustment sets without selecting a graph to obtain a preferred estimate.
9. Either assess treatment-effect heterogeneity or clearly retain constant-effect limitation.
10. Add uncertainty estimates appropriate to assignment and dependence structure.
11. Export complete refutation details, including p-values only if actually returned by the installed DoWhy version.
12. Record commit, Python/DoWhy/statsmodels versions, command, seed, runtime, logs and output hashes for clean-run reproduction.

### Reporting
13. State units and sign convention for each outcome.
14. Separate direct, spillover and total effects; do not combine without an explicit estimand and exposure mapping.
15. State that the data are synthetic and do not establish real-world marketplace effects.

## 10. Overall assessment

| Area | Status from supplied evidence | Reason |
|---|---|---|
| Code structure/reproducibility controls | Partially supported | Fixed seed, one worker, validation and output checks are present. |
| Treatment definition | Needs confirmation | Meaning of `assigned` depends on unreviewed exposure implementation. |
| DAG correctness | Not independently established | Edges are asserted; authoritative generator and outcome mechanism are not supplied. |
| Adjustment set | Needs justification/review | Possible omitted assignment predictors; candidate variables assumed to be common causes. |
| DoWhy identification call | Code-level safeguard present | Non-identification is not overridden, but identification depends on graph correctness. |
| Regression comparison | Internal consistency only | OLS reconstructs the same additive specification. |
| Random-common-cause refutation | Code present; output not supplied | Perturbation check, not realistic unmeasured-confounding sensitivity. |
| Latent-confounder scenario | Conceptually useful | Shows assumption dependence, not quantitative sensitivity. |
| Test coverage | Partial | Pipeline invariants and stored outputs, not causal validity. |
| Independent reproduction | Not verified | No execution log or clean-clone evidence supplied. |

**Final reviewer conclusion:** The supplied spillover DoWhy workflow is technically structured and includes useful validation safeguards. The evidence supports describing it as a conditional, additive, model-based analysis under an assumed DAG. It does not support an unqualified claim that direct or spillover causal effects have been independently validated. Resolve assignment/DAG alignment, overlap, interference and sensitivity-analysis issues before making stronger causal claims. The direct-effect DoWhy implementation requires a separate review because it was not supplied.

## Appendix A. Repository verification checklist

- [ ] Record starting Git commit and branch.
- [ ] Record Python, DoWhy, pandas, NumPy, statsmodels and NetworkX versions.
- [ ] Inspect `evaluation/spillover_effect_analysis.py`, configuration and authoritative treatment/exposure generator.
- [ ] Re-run spillover analysis from a clean checkout.
- [ ] Verify all nine marketplace/outcome rows and inspect actual estimates.
- [ ] Inspect actual DoWhy estimand and adjustment set for every row.
- [ ] Inspect actual random-common-cause refutation objects and values.
- [ ] Verify latent-confounder graph and returned identification status.
- [ ] Re-run all 33 tests and retain complete log.
- [ ] Review direct-effect DoWhy module separately.
- [ ] Preserve raw inputs and existing pipeline outputs; submit the review report unless code changes are requested.

## Appendix B. References

- DoWhy documentation/API: https://www.pywhy.org/dowhy/
- Hernán, M. A. and Robins, J. M., *Causal Inference: What If*.
- Pearl, J., *Causality: Models, Reasoning, and Inference*.
- VanderWeele, T. J., *Explanation in Causal Inference: Methods for Mediation and Interaction*.

*This is a code-level independent review of the supplied script and test specification. It does not claim that the repository was executed or that unavailable numerical outputs were verified.*
