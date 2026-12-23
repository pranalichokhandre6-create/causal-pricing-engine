# Counterfactual Pricing Scenario Analysis Report

**Date:** 23 December 2026

**Validation status:** TECHNICALLY VALIDATED

## 1. Objective

Provide an interactive scenario simulator for product managers
to explore alternative pricing reductions and spillover assumptions
within the synthetic marketplace environment.

## 2. Simulation Scope

| Parameter | Default configuration |
|---|---|
| Direct intervention marketplace | Flipkart |
| Assigned products | 20 |
| Product categories | 5 |
| Marketplaces | 4 |
| Total scenario observations | 29,200 |
| Post-intervention observations | 10,080 |
| Intervention day | 240 |
| Price reduction | 10% |
| Incremental price elasticity | 1.5 |
| Competitor demand reduction | 5% |
| Demand distribution | Poisson |
| Inventory replenishment | Daily |

The simulation holds the original product assignment, intervention
timing and baseline demand fixed. It does not optimize or reassign
treatment across products or marketplaces.

## 3. Counterfactual Methodology

The baseline is the stored synthetic expected demand under
the no-intervention condition.

For a price reduction d and assumed incremental elasticity e:

    Scenario price = Baseline price * (1 - d)

    Scenario demand = Baseline demand * (1 - d)^(-e)

For exposed competitor observations, scenario expected demand
is multiplied by (1 - s), where s is the selected spillover
demand-reduction assumption.

The generator's minimum expected-demand floor is retained.

A zero-price-reduction scenario requires zero pricing-induced
spillover. No scenario exposure is applied before intervention.

## 4. Inventory-Constrained Sales

For Poisson demand D with mean lambda and daily capacity K:

    Expected units sold = E[min(D, K)]

For integer K >= 1, the truncated expectation is:

    lambda * P(D <= K - 2) + K * P(D >= K)

When K is zero, expected units sold are zero.

Expected gross revenue equals scenario selling price multiplied
by inventory-constrained expected units sold.

The calculation assumes daily replenishment to the configured
inventory target. It does not model evolving supply constraints.

Expected prices are reconstructed from stored rounded prices.
The default benchmark allows small rounding differences relative
to the original generator.

## 5. Default Scenario Results

| Marketplace | Baseline expected revenue (INR) | Scenario expected revenue (INR) | Change (INR) | Change (%) |
|---|---:|---:|---:|---:|
| Amazon India | 1,184,733,825.61 | 1,125,497,134.33 | -59,236,691.28 | -5.0000% |
| Flipkart | 1,273,351,947.49 | 1,342,230,823.19 | 68,878,875.70 | +5.4093% |
| Meesho | 1,202,477,036.96 | 1,142,353,185.11 | -60,123,851.85 | -5.0000% |
| Myntra | 1,038,296,827.04 | 986,381,985.68 | -51,914,841.35 | -5.0000% |
| Combined | 4,698,859,637.09 | 4,596,463,128.31 | -102,396,508.78 | -2.1792% |

Totals cover the 126-day post-intervention period and only
the 20 originally assigned products on each marketplace.

The configured scenario increases expected Flipkart gross
revenue while reducing the expected revenue of exposed
competitor marketplace observations.

The combined revenue impact under these assumptions is negative.
This illustrates how cross-marketplace spillovers can alter the
interpretation of a locally positive pricing intervention.

The result is not a commercial recommendation, realized profit
estimate or independently identified network-wide causal effect.

## 6. Interactive Dashboard

Open the What-If Pricing Simulator dashboard section.

Available controls:

- Price reduction: 0 to 30 percent.
- Assumed incremental elasticity: 0 to 3.
- Competitor demand reduction: 0 to 30 percent.
- Product category selection.
- Marketplace display filter.
- Optional display of the original simulated observed revenue.

Available results:

- Expected baseline and scenario revenue.
- Revenue change and units-sold change.
- Daily revenue and sales trajectories.
- Cross-marketplace spillover comparison.
- Inventory constraint impact.
- Scenario summary and daily CSV downloads.

Marketplace selection filters results without changing the
original intervention assignment. The combined marketplace
metric retains all marketplaces in the selected category scope.

Interactive scenarios do not overwrite stored analytical outputs.

## 7. Artifact Inventory

| Artifact | Records | Columns |
|---|---:|---:|
| pricing_scenario_daily.csv | 7,300 | 21 |
| pricing_scenario_summary.csv | 20 | 19 |

Both default-scenario artifacts are stored under
reports/pricing_scenario_diagnostics/.

## 8. Technical Validation

| Validation | Result |
|---|---|
| Scenario regression tests | 25/25 |
| Complete execution groups | 9/9 |
| Managed analytical artifacts | 105/105 |
| Regression suites | 10/10 |
| Regression tests | 210/210 |
| Artifact fingerprints | 105/105 |
| Raw dataset fingerprints | 3/3 |
| Dashboard navigation | 8/8 |
| Default scenario reproduction | PASS |
| Zero-intervention identity | PASS |
| Alternative scenario controls | PASS |
| Inventory expectation reconstruction | PASS |
| Duplicate artifact-key rejection | PASS |
| Category and marketplace filters | PASS |
| Download controls | 2/2 |
| Runtime exceptions | 0 |
| Complete execution exit code | 0 |
| Complete execution duration | 247.465 seconds |

The previous 103 managed artifacts were independently compared:
93 byte-identical, nine numerically equivalent, and one
execution metadata update only.

All seven supplementary balance artifacts were preserved.

## 9. Research Limitations

- The data are synthetic rather than actual marketplace telemetry.
- The baseline is generator-informed, not an independently fitted SCM baseline.
- Elasticity and competitor demand reductions are assumptions, not learned dose-response effects.
- The simulation holds the original intervention assignment fixed.
- The projected outcomes do not carry estimated confidence intervals.
- Expected revenue does not include costs, profit or platform commissions.
- Network exposure and substitution assumptions are externally specified.

Existing SCM, PLR, ATT, ATE, CATE and DoWhy results remain
separate analytical outputs.

Formal resolution of the original audit remains 12/18.

The interactive scenario requirement is technically implemented,
while external data compatibility and deployment remain to
be verified.
