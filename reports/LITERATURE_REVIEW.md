# Literature Review and Theoretical Background

**Prepared by:** Sreeja

## 1. Introduction

Online marketplaces are connected. When a seller lowers the price of a product on one platform, demand for the same product on other platforms may also change. Measuring the effect of such a pricing intervention is difficult because we never observe what would have happened without it.

This report reviews the theory and published research behind our project, *Causal Inference & Synthetic Control Engine for Algorithmic Pricing*. Its purpose is to justify four choices: a causal-inference framework, the Synthetic Control Method (SCM), Double Machine Learning (DML), and attention to marketplace spillover effects.

The project uses a **synthetic** (simulated) daily panel of 146,000 rows: 100 products, 365 days in 2025, and four marketplaces (Flipkart, Amazon India, Meesho and Myntra). Twenty products are treated and 80 are controls, with four treated and sixteen controls in each of five categories. Treatment is a simulated 10% price reduction on treated Flipkart products from 28 August 2025 (Day 240). Days 1–239 are pre-intervention and days 240–365 post-intervention. The outcomes are units sold and gross revenue (revenue is not profit).

Because the data are simulated, nothing in this report or in the project's results proves real-world causality. The literature is used to explain methods and assumptions, not to claim real marketplace findings.

## 2. Causal Inference

**Causal inference** asks what would change in an outcome if a cause were changed. Five terms are used throughout.

- **Treatment:** the action whose effect we study. Here it is the 10% price reduction.
- **Outcome:** the result we measure: units sold and gross revenue.
- **Confounder:** a variable that influences both who gets treated and the outcome, such as category or baseline popularity, when they influence both treatment assignment and outcomes.
- **Counterfactual:** the outcome a treated product would have had without treatment. It is never observed.
- **Potential outcomes:** for each unit, Y(1) with treatment and Y(0) without. The causal effect is the comparison of the two (Rubin, 2005).

Rubin (2005) explains that the **assignment mechanism**, the rule that decides which units are treated, determines which potential outcomes we see. A common target is the average treatment effect on the treated (ATT): the average of Y(1) − Y(0) over treated units.

**Correlation is not causation.** Suppose sales are high during a promotion. That alone does not show the promotion caused the rise, because a festival season or a marketing campaign may have raised sales at the same time. A causal claim needs a credible counterfactual.

In our project, treatment assignment uses category-stratified, covariate-dependent weighted sampling without replacement. Treated products were therefore not selected by simple random assignment, and treated and control products can differ before treatment. A simple treated-versus-control comparison is not enough; baseline differences and treatment-propensity overlap need to be assessed and addressed (Rosenbaum & Rubin, 1983).

## 3. Algorithmic Pricing

Algorithmic pricing means setting or updating prices with software, using inputs such as demand, competitor prices, stock levels and business rules. Prices can be revised many times a day. Assad et al. (2024) studied this in the German retail gasoline market and found that adoption of pricing algorithms was linked to higher margins in some market structures but not others. Pricing software can therefore change competitive outcomes, which is one reason causal evaluation matters.

**Price elasticity of demand** describes how strongly quantity sold reacts to a price change. If a small price cut leads to a large rise in sales, demand is elastic. If sales barely move, it is inelastic.

*Illustrative calculation (not an observed project result):* suppose a product's price falls from 1,000 to 900 and units sold rise from 100 to 120.

| | Price | Units | Gross revenue |
|---|---|---|---|
| Before | 1,000 | 100 | 100,000 |
| After | 900 | 120 | 108,000 |

Price fell 10% and units rose 20%, a ratio of −2 (elastic demand), and gross revenue rose 8%. If units had risen only 5%, revenue would have fallen. Gross revenue is price times units and ignores costs, so it is not profit.

In our project the price cut is a simulated intervention, not the output of a real pricing algorithm.

## 4. Synthetic Control Method

SCM builds a counterfactual for a treated unit from untreated units (Abadie et al., 2010; Abadie, 2021).

- **Treated unit:** the unit receiving the intervention. In our project SCM works with category-level daily series.
- **Donor pool:** untreated units that could help reproduce the treated unit's path.
- **Pre-intervention fitting:** weights are chosen so that the weighted donor series matches the treated series before treatment (here, Days 1–239).
- **Weights:** in the standard formulation they are non-negative and sum to one, so the synthetic unit is an interpolation of donors rather than an extrapolation.
- **Post-intervention gap:** the difference between the treated series and the synthetic series after treatment (Days 240–365) is the estimated effect.

Similar untreated products are useful because they share seasonality and trends with the treated series, giving a transparent, data-driven counterfactual. Abadie et al. (2010) developed the method for aggregate units such as states, especially when few units are treated.

**Limits.** A good pre-treatment fit is necessary but not sufficient. Fit can be achieved by chance or by overfitting, and it cannot rule out an unobserved factor that changes at the treatment date. Other concerns are:

- **Donor contamination.** If donors are affected by the intervention, for example through substitution of demand, the counterfactual is biased.
- **Poor matches.** If no weighted combination reproduces the treated series, the gap is not interpretable.
- **Placebo diagnostics.** Placebo tests apply the method to units that were not treated. They show whether the estimated gap is unusually large, but they are diagnostics, not proof, and with few units they have limited power.

**Project-specific SCM variants.** The project includes realized-revenue SCM, an expected-revenue diagnostic using the original weights, and an independently optimized expected-revenue SCM.

Expected-revenue analyses use simulation-generated information and should be interpreted as diagnostic comparisons rather than independent evidence available from real marketplace observations. Expected-revenue ground truth is not an exactly matched realized-revenue counterfactual.

## 5. Double Machine Learning

DML estimates a treatment effect while using flexible machine learning to adjust for many baseline variables (Chernozhukov et al., 2018). In the partially linear model, the outcome depends on treatment through one coefficient and on baseline variables through an unknown function.

1. **Nuisance models.** One model predicts the outcome from baseline variables; another predicts the treatment (the probability of being treated) from the same variables.
2. **Cross-fitting.** The data are split into folds. Predictions for each fold come from models trained on the other folds, so every prediction is out-of-fold. This limits overfitting bias.
3. **Residualization.** Subtract the predicted outcome from the actual outcome, and the predicted treatment from the actual treatment. The adjusted treatment coefficient comes from regressing the outcome residuals on the treatment residuals.

Chernozhukov et al. (2018) establish asymptotic properties of estimators that combine Neyman-orthogonal moments with cross-fitting, subject to appropriate identification, nuisance-estimation and regularity conditions.

**Benefits:** flexible adjustment for many covariates and a framework for statistical inference under suitable theoretical conditions.

**Limitations:** DML inference and a causal interpretation depend on appropriate theoretical conditions and credible causal identification assumptions, including the relevant form of unconfoundedness, overlap, regularity conditions for nuisance estimation, and valid cross-fitting. These conditions are not guaranteed merely by fitting the estimator. Treated and control products must overlap in their baseline characteristics, because limited treatment variation and extreme propensity scores can reduce estimation stability and produce concentrated weights. Small samples make the machine-learning stage noisy, and our product-level data contain only 100 products. In this simulation, seasonality is an outcome predictor; it is not automatically a treatment confounder. It is a confounder only if it also affects treatment assignment.

The project preserves the original partially linear regression (PLR) estimator and now includes a separate cross-fitted doubly robust average treatment effect on the treated (ATT) estimator, implemented under AUD-05.

The ATT estimator uses product-level changes in realized average daily outcomes, out-of-fold propensity predictions and untreated outcome regression.

The estimated daily revenue ATT is INR 32,208.22 per treated product, and the estimated daily units sold ATT is 24.95 per treated product.

These are exploratory estimates within the simulated environment. Their normal-approximation intervals are not ATT-specific bootstrap confidence intervals.

Under AUD-07, the original-sample PLR estimation and bootstrap baseline were made consistent. AUD-08 introduced structured bootstrap failure reporting and strict completion validation. The existing bootstrap intervals remain specific to PLR.

Limited overlap, residual covariate imbalance and causal identification assumptions remain important limitations.

## 6. Spillover Effects

Standard causal analysis assumes **no interference**: one unit's outcome does not depend on whether other units are treated. Hudgens and Halloran (2008) show how to define effects when this fails. They distinguish **direct** effects (a unit's own treatment), **indirect** effects (the effect of others' treatment) and **total** effects (direct plus indirect). They also describe *partial interference*, where units interfere within groups but not across groups.

A **spillover** is the indirect effect of an intervention on units that were not the direct target. In online marketplaces, a Flipkart price cut may pull customers away from other platforms selling the same product. This is plausible because customers compare prices across sites.

In our project the simulation configures a **5% reduction in expected demand** for the same treated products in the other three marketplaces after the intervention. This is a built-in design parameter, not a measured result. Treating each product as a group across marketplaces resembles partial interference, with spillover assumed within a product and not across products. **Separate spillover causal estimation is pending.** Until it is done, a direct-effect estimate and a cross-marketplace total effect should not be treated as the same quantity.

## 7. SCM vs DML Comparison

The table describes the methods as implemented in this project, not a general ranking.

| Aspect | SCM | DML |
|---|---|---|
| Purpose | Estimate the effect by comparing the treated series with a synthetic counterfactual | Estimate an adjusted treatment coefficient from baseline covariates |
| Analysis unit | Category-level daily series | Product-level pre/post change |
| Key inputs | Treated series, untreated donor series, pre-period (Days 1–239) | Baseline product features, treatment indicator, product-level outcome change |
| Comparison | Weighted untreated donor series | Residualized PLR coefficient or cross-fitted doubly robust ATT estimate |
| Output | Daily gap between treated and synthetic series after Day 240 | Separate PLR and ATT estimates for revenue and units sold changes |
| Key assumption | Pre-fit is adequate and donors are unaffected | Overlap and no unmeasured confounding |
| Strengths | Transparent; shows effect over time; uses a long pre-period | Handles many covariates flexibly; formal inference theory |
| Limitations | Contamination, poor matches, pre-fit is not proof | Small sample (100 products), incomplete overlap, residual imbalance and exploratory ATT inference |

## 8. Research Paper Reviews

Five core papers are discussed below, followed by two supporting sources. The access note under each review distinguishes sources consulted through an abstract or bibliographic record from sources for which full text was consulted; the depth of discussion is limited accordingly.

### 8.1 Rubin (2005)

- **Citation:** Rubin, D. B. (2005). Causal inference using potential outcomes: Design, modeling, decisions. *Journal of the American Statistical Association, 100*(469), 322–331. https://doi.org/10.1198/016214504000001880
- **Objective:** To explain causal effects through potential outcomes and show how the framework applies beyond classical randomized experiments.
- **Method:** Conceptual and methodological discussion. Causal effects are comparisons of potential outcomes, and an assignment mechanism determines which are observed.
- **Findings:** The framework covers complex experiments and non-randomized studies. It separates scientific inference about causal effects from decisions based on that inference.
- **Limitations:** It is a conceptual paper; it supplies no estimator for our design.
- **Project relevance:** It supplies the vocabulary of treatment, counterfactual and assignment mechanism. Our covariate-dependent selection of treated products is an assignment mechanism that must be accounted for.
- **Access note:** Abstract and bibliographic record only; the full text was not available.

### 8.2 Abadie, Diamond and Hainmueller (2010)

- **Citation:** Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *Journal of the American Statistical Association, 105*(490), 493–505. https://doi.org/10.1198/jasa.2009.ap08746
- **Objective:** To formalize synthetic controls for evaluating policies at the aggregate level, using California's 1988 tobacco program (Proposition 99) as the case.
- **Method:** A synthetic California is built from other states, and new inference procedures test whether estimates are significant.
- **Findings:** Per-capita cigarette sales in California fell relative to its synthetic control, by about 26 packs by 2000.
- **Limitations:** It addresses one treated region and aggregate data; the method depends on a good pre-treatment fit and unaffected donors.
- **Project relevance:** It is the basis of our SCM. Our category-level daily series play the role of aggregate units, and the long pre-period supports fit assessment.
- **Access note:** Bibliographic record and abstract only.

### 8.3 Chernozhukov et al. (2018)

- **Citation:** Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal, 21*(1), C1–C68. https://doi.org/10.1111/ectj.12097
- **Objective:** To enable valid inference on a low-dimensional parameter when nuisance parameters are estimated by machine learning.
- **Method:** Neyman-orthogonal moments combined with cross-fitting, applied to partially linear regression, partially linear IV, average and treated-group effects, and local average treatment effects.
- **Findings:** Under the stated theoretical conditions, the resulting estimators support asymptotically normal inference with machine-learning-based nuisance estimation.
- **Limitations:** The theory is asymptotic, and causal interpretation relies on unconfoundedness and overlap; small samples can strain it.
- **Project relevance:** It justifies the DML estimator and its cross-fitting. Its treatment-effect framework also motivates the separate ATT-specific estimator implemented under AUD-05.
- **Access note:** Bibliographic record and abstract only.

### 8.4 Assad, Clark, Ershov and Xu (2024)

- **Citation:** Assad, S., Clark, R., Ershov, D., & Xu, L. (2024). Algorithmic pricing and competition: Empirical evidence from the German retail gasoline market. *Journal of Political Economy, 132*(3), 723–771. https://doi.org/10.1086/726906
- **Objective:** To estimate how adopting pricing algorithms affects competition.
- **Method:** Adoption dates were not recorded, so the authors identified adopters through structural breaks in pricing behavior and used headquarters' adoption decisions as an instrument.
- **Findings:** Adoption raised margins only for stations without a local monopoly; in duopolies and triopolies, margins rose only when all stations adopted.
- **Limitations:** The setting is physical fuel retail, and the outcome is margins rather than sales. Adoption had to be inferred.
- **Project relevance:** It shows that algorithmic pricing is a real object of causal study and that adoption timing and endogeneity are central difficulties. Our simulation avoids the timing problem because the intervention date is known.
- **Access note:** Bibliographic record and abstract only.

### 8.5 Hudgens and Halloran (2008)

- **Citation:** Hudgens, M. G., & Halloran, M. E. (2008). Toward causal inference with interference. *Journal of the American Statistical Association, 103*(482), 832–842. https://doi.org/10.1198/016214508000000292
- **Objective:** To define and estimate causal effects when one unit's treatment may affect others' outcomes.
- **Method:** Direct, indirect, total and overall effects are defined for groups with within-group interference, with unbiased estimators under two-stage randomization.
- **Findings:** The total effect equals the direct plus the indirect effect. Unbiased variance estimation generally needs extra assumptions, such as stratified interference.
- **Limitations:** Partial interference holds only when groups are sufficiently separate, and the stratified-interference assumption is itself an assumption.
- **Project relevance:** It supplies the definitions behind our spillover discussion and shows why direct and spillover effects must be separated.
- **Access note:** Open full text was consulted; the extracted text was truncated, so later sections were not fully read.

### 8.6 Supporting sources

- **Abadie (2021)** gives practical guidance on when synthetic controls are feasible, their data requirements and when they may fail. It supports our cautions about pre-fit and donor validity. (Abstract only.)
- **Rosenbaum and Rubin (1983)** introduced the propensity score and the condition that every unit has a probability strictly between 0 and 1 of treatment, the basis of the overlap check in Section 5. (Full text consulted.)

## 9. Literature Summary Table

| Paper / Year | Objective | Method | Findings | Project relevance |
|---|---|---|---|---|
| Rubin (2005) | Explain causal effects via potential outcomes | Conceptual framework, assignment mechanism | Framework extends beyond randomized experiments | Vocabulary; selection of treated products |
| Abadie et al. (2010) | Estimate policy effects at aggregate level | Synthetic control from weighted donors; placebo-style inference | California cigarette sales fell relative to synthetic control | Basis of our SCM |
| Chernozhukov et al. (2018) | Valid inference with ML nuisance models | Orthogonal moments and cross-fitting | Asymptotically normal inference under suitable conditions | Basis of our PLR and ATT estimators |
| Assad et al. (2024) | Effect of algorithmic pricing on competition | Structural breaks and instrument, German gasoline data | Margins rose only in some market structures | Motivates studying algorithmic pricing causally |
| Hudgens & Halloran (2008) | Causal effects under interference | Direct, indirect, total, overall effects; two-stage randomization | Total = direct + indirect | Definitions for cross-marketplace spillover |
| Abadie (2021) | Guide synthetic control practice | Review of feasibility and data requirements | Conditions for reliable use | Cautions on pre-fit and donors |
| Rosenbaum & Rubin (1983) | Adjust for observed covariates | Propensity score, balancing, strong ignorability | Propensity-score adjustment can address observed-covariate imbalance under appropriate assumptions | Overlap and balance in DML |

## 10. Research Gap

The reviewed studies each cover one part of our problem. Rubin (2005) and Rosenbaum and Rubin (1983) set out the causal framework; Abadie et al. (2010) and Chernozhukov et al. (2018) give two different estimation strategies; Assad et al. (2024) studies algorithmic pricing in a physical market; and Hudgens and Halloran (2008) address interference in general settings.

Our project combines these in one controlled setting: a simulated multi-marketplace pricing intervention with a known date, SCM and DML compared transparently side by side, and an explicit distinction between direct and spillover effects. We do not claim that no one has done this, because we have not carried out a comprehensive literature search. The scope of our work is narrower: a simulation in which the true configuration is known, so that methods can be examined and compared before they are applied to real data.

## 11. Relevance to the Project

Treatment assignment in the simulation uses **category-stratified, covariate-dependent weighted sampling without replacement**. Thus, assignment is structured by category and baseline covariates rather than being completely random. Baseline covariate balance checks have already been performed, and some imbalance remains. Propensity-score diagnostics and common-support analysis have also been implemented.

The legacy PLR common-support sample contains 68 products: 16 treated and 52 controls.

The ATT-specific empirical common-support interval is approximately 0.099019 to 0.484909, containing 16 treated products and 57 control products. The effective control sample size is approximately 46.38.

No products were excluded from the primary ATT estimator. Limited empirical overlap and residual covariate imbalance remain unresolved methodological concerns.

| Idea from the literature | Connection to our project | Status |
|---|---|---|
| Assignment mechanism (Rubin, 2005) | Category-stratified, covariate-dependent weighted sampling without replacement determines treatment assignment | Implemented in the simulation design |
| Baseline imbalance (Rosenbaum & Rubin, 1983) | Treated and control products can differ before treatment | Baseline covariate balance checks have been performed; some imbalance remains |
| Counterfactual construction (Abadie et al., 2010) | Weighted donor series built from untreated products, Days 1–239 | Implemented (SCM) |
| Propensity overlap (Rosenbaum & Rubin, 1983; Chernozhukov et al., 2018) | Propensity-score diagnostics and common-support analysis assess overlap in baseline features | Implemented: legacy PLR support contains 68 products; ATT empirical support contains 73 products; limitations remain |
| Cross-marketplace interference (Hudgens & Halloran, 2008) | Configured 5% expected-demand reduction in other marketplaces | Pending: separate spillover estimation |
| ATT-specific estimation (Chernozhukov et al., 2018) | Separate cross-fitted doubly robust ATT estimator | Implemented under AUD-05; ATT-specific bootstrap inference remains pending |
| PLR estimation and bootstrap consistency | Shared cross-fitted PLR estimator | Implemented under AUD-07 |
| Bootstrap execution safety | Structured failure reporting and strict completion validation | Implemented under AUD-08 |
| Identification checks | DoWhy identification and refutation | Not implemented |

Together these show that SCM and DML answer related questions with different assumptions, so agreement between them would be informative but would not by itself establish causality. In particular, DML inference is justified only when its theoretical conditions and the study's causal identification assumptions are appropriate. Seasonality is included as an outcome predictor in this simulation; it should not be labelled a treatment confounder unless it also influences treatment assignment.

## 12. Conclusion

The literature supports the project's methods. The potential-outcomes framework defines the question, SCM builds a transparent counterfactual from untreated products, DML adjusts flexibly for baseline differences, and the interference literature shows why spillover must be treated separately from the direct effect.

The same literature motivates caution. SCM depends on good pre-fit and uncontaminated donors, DML on overlap and measured confounders, and both on assumptions that data cannot fully verify. Although ATT-specific DML is now implemented, separate spillover estimation, ATT-specific bootstrap inference and formal identification checks remain incomplete. Results should therefore be read as a methodological demonstration using synthetic data, not as evidence about real marketplaces.

### Internal project documentation

Project implementation statements were updated during the technical review on 22 December 2026, using the project state at main commit b02e72f as the reference.

- `reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md`
- `reports/DML_ANALYSIS_REPORT.md`
- `reports/SCM_DML_COMPARISON.md`

## 13. References

Abadie, A. (2021). Using synthetic controls: Feasibility, data requirements, and methodological aspects. *Journal of Economic Literature, 59*(2), 391–425. https://doi.org/10.1257/jel.20191450

Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *Journal of the American Statistical Association, 105*(490), 493–505. https://doi.org/10.1198/jasa.2009.ap08746

Assad, S., Clark, R., Ershov, D., & Xu, L. (2024). Algorithmic pricing and competition: Empirical evidence from the German retail gasoline market. *Journal of Political Economy, 132*(3), 723–771. https://doi.org/10.1086/726906

Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. *The Econometrics Journal, 21*(1), C1–C68. https://doi.org/10.1111/ectj.12097

Hudgens, M. G., & Halloran, M. E. (2008). Toward causal inference with interference. *Journal of the American Statistical Association, 103*(482), 832–842. https://doi.org/10.1198/016214508000000292

Rosenbaum, P. R., & Rubin, D. B. (1983). The central role of the propensity score in observational studies for causal effects. *Biometrika, 70*(1), 41–55. https://doi.org/10.1093/biomet/70.1.41

Rubin, D. B. (2005). Causal inference using potential outcomes: Design, modeling, decisions. *Journal of the American Statistical Association, 100*(469), 322–331. https://doi.org/10.1198/016214504000001880
