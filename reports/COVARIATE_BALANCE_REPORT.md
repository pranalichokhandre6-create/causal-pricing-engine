# Covariate Balance and Common-Support Diagnostics

## 1. Objective and scope

This analysis independently evaluates pretreatment covariate comparability and empirical propensity-score overlap for the existing cross-fitted doubly robust ATT analysis. It uses stored out-of-fold propensity scores and ATT control weights. It does not refit the primary model, change treatment assignments, trim products, or recalculate primary ATT estimates.

The dataset is synthetic/simulated. These diagnostics describe the supplied experiment and do not establish real-world marketplace effects or causal identification.

## 2. Data and validation

- Product-level records: 100 (treated: 20; controls: 80).
- Product categories: 5 (four treated and sixteen controls per category validated).
- ATT diagnostic records: 200 (100 per outcome); the revenue-change slice was used after confirming propensity, fold, treatment and weight values matched across outcomes.
- Clipped propensity scores: 0.
- Product IDs, treatment labels, numeric covariates, propensity ranges, one-to-one joins, and stored weight reconstruction were validated.

## 3. Methodology

Five continuous pretreatment covariates were evaluated: base price, base demand, pretreatment average price, pretreatment average units sold, and pretreatment average revenue. Five category-indicator covariates were also included.

The signed standardized mean difference (SMD) before weighting is the treated mean minus the unweighted control mean, divided by the pooled sample standard deviation. The same fixed, unweighted pooled standard deviation is used after weighting. The weighted control mean uses stored ATT control odds weights, independently checked against e/(1-e) for controls.

Weights are normalized only when calculating weighted means; stored weights are not modified.

An absolute SMD of 0.10 is used as a practical screening threshold, not as proof of exchangeability. A zero pooled standard deviation with unequal means is reported as undefined.

Empirical common support is the intersection of the observed treated and control raw propensity-score ranges. Interval boundaries are included. Products outside this interval are listed descriptively; none are removed from the primary ATT estimator.

## 4. Covariate balance results

| Feature | SMD before | SMD after | Absolute SMD after | Improved | Within 0.10 |
|---|---:|---:|---:|---|---|
| base_price | -0.7518 | -0.3014 | 0.3014 | Yes | No |
| base_demand | 0.9440 | 0.3135 | 0.3135 | Yes | No |
| pre_avg_price | -0.7526 | -0.3021 | 0.3021 | Yes | No |
| pre_avg_units_sold | 0.9485 | 0.3225 | 0.3225 | Yes | No |
| pre_avg_revenue | -0.1392 | -0.1177 | 0.1177 | Yes | No |
| category_Beauty & Personal Care | 0.0000 | 0.0189 | 0.0189 | No | Yes |
| category_Electronics | 0.0000 | -0.0125 | 0.0125 | No | Yes |
| category_Fashion | 0.0000 | 0.0062 | 0.0062 | No | Yes |
| category_Grocery & Daily Essentials | 0.0000 | -0.0188 | 0.0188 | No | Yes |
| category_Home & Kitchen | 0.0000 | 0.0062 | 0.0062 | No | Yes |

Among the five continuous covariates, 5/5 improved in absolute SMD and 0/5 reached the 0.10 threshold.

## 5. Common-support results

- Empirical common-support interval: [0.099019, 0.484909].
- Treated products within support: 16/20 (80.00%).
- Control products within support: 57/80 (71.25%).

Products outside the empirical common-support interval:

| Product ID | Group | Raw propensity |
|---|---|---:|
| P001 | control | 0.045577 |
| P002 | control | 0.071772 |
| P012 | control | 0.087139 |
| P013 | control | 0.055403 |
| P016 | control | 0.066765 |
| P019 | control | 0.055262 |
| P023 | treated | 0.531510 |
| P025 | control | 0.052971 |
| P026 | control | 0.083400 |
| P028 | control | 0.050388 |
| P032 | treated | 0.508588 |
| P036 | control | 0.070048 |
| P037 | control | 0.046643 |
| P039 | control | 0.096720 |
| P047 | control | 0.037727 |
| P048 | control | 0.081933 |
| P049 | control | 0.057648 |
| P055 | control | 0.034481 |
| P056 | control | 0.067074 |
| P064 | control | 0.093411 |
| P070 | control | 0.076813 |
| P072 | control | 0.036997 |
| P075 | control | 0.047197 |
| P084 | treated | 0.494748 |
| P086 | treated | 0.527381 |
| P088 | control | 0.081453 |
| P098 | control | 0.032162 |

The interval is a descriptive range-overlap diagnostic, not a formal proof of positivity. No product was trimmed and the primary ATT estimate was not changed.

## 6. ATT control-weight diagnostics

- Number of controls: 80.
- Weight minimum / maximum: 0.033231 / 0.941404.
- Weight mean / median / 95th percentile: 0.233350 / 0.168367 / 0.725510.
- Sum of control weights: 18.667987.
- Effective control sample size: 46.379087.
- Maximum normalized control-weight share: 0.050429.
- Clipped propensity count: 0.

Highest normalized control-weight shares:

| Product ID | Raw propensity | Control weight | Normalized share |
|---|---:|---:|---:|
| P043 | 0.484909 | 0.941404 | 0.050429 |
| P009 | 0.453535 | 0.829945 | 0.044458 |
| P011 | 0.434660 | 0.768846 | 0.041185 |
| P063 | 0.422705 | 0.732216 | 0.039223 |
| P027 | 0.420343 | 0.725157 | 0.038845 |
| P077 | 0.392827 | 0.646977 | 0.034657 |
| P100 | 0.352059 | 0.543351 | 0.029106 |
| P022 | 0.348323 | 0.534503 | 0.028632 |
| P017 | 0.337225 | 0.508808 | 0.027256 |
| P090 | 0.323121 | 0.477369 | 0.025572 |

## 7. Visualizations

### Covariate balance love plot

![Covariate balance love plot](balance_figures/covariate_balance_love_plot.png)

The plot compares signed SMDs before and after ATT weighting for continuous pretreatment covariates. Movement toward zero indicates improved measured balance.

### Propensity-score overlap

![Propensity score overlap](balance_figures/propensity_score_overlap.png)

The shaded interval represents the intersection of the observed treated and control propensity ranges. Observations outside it remain in the primary ATT analysis.

### ATT weight distribution

![ATT weight distribution](balance_figures/att_weight_distribution.png)

The histogram shows the dispersion of stored control odds weights. Concentration in a small number of controls can reduce effective sample size.

## 8. Findings and limitations

- Continuous covariate balance improved for 5 of 5 covariates; 0 of 5 reached the practical 0.10 threshold.
- The empirical support interval contains 16 treated and 57 control products.
- The effective control sample size is 46.3791, compared with 80 available controls.
- The diagnostics are based on measured pretreatment covariates and supplied estimated propensity scores. They cannot assess unmeasured confounding or establish conditional parallel trends.
- Existing ATT and legacy PLR estimates are distinct estimands/methods. PLR results and their bootstrap intervals are not ATT-specific inference.
- Existing PLR bootstrap results must not be represented as ATT-specific bootstrap intervals.

## 9. Recommendations for a potential next stage

Further work may investigate alternative prespecified propensity or balancing strategies and sensitivity to limited overlap. Any such analysis should be separately specified and validated.

This diagnostics task does not implement alternative weights, trim observations, or change the primary ATT estimate.

## 10. Reproducibility

Run from the repository root:

```powershell
python analysis/covariate_balance_diagnostics.py
```

The script reads existing product-level, ATT diagnostic and ATT result CSV files and regenerates the three balance tables, three figures and this report. It does not modify source data or model outputs.
