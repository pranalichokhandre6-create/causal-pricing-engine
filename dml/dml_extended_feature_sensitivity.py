
"""Extended pre-treatment covariate sensitivity for cross-fitted AIPW."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.base import clone
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    brier_score_loss,
    roc_auc_score
)

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dml"))

from project_config import load_config

from dml_att_model import (
    load_data, NUMERIC_FEATURES, CATEGORICAL_FEATURES,
    OUTCOMES, RANDOM_SEED
)

from dml_plr_core import create_folds

from dml_ate_cate_model import (
    aipw_score, summarize_scores, LOWER, UPPER
)


ADDITIONAL_FEATURES = [
    "pre_promotion_rate",
    "pre_festival_rate",
    "pre_avg_seasonal_factor",
    "pre_price_std",
    "pre_units_std",
    "pre_revenue_std",
    "pre_demand_std",
    "pre_revenue_trend",
    "pre_units_trend",
    "pre_competitor_price_mean",
    "pre_competitor_price_std",
    "pre_weekend_units_difference",
    "pre_stockout_rate"
]

EXTENDED_FEATURES = NUMERIC_FEATURES + ADDITIONAL_FEATURES


def require(condition, message):

    if not condition:
        raise ValueError(message)


def slope(days, values):

    days = np.asarray(days, dtype=float)

    values = np.asarray(values, dtype=float)

    centered = days - days.mean()

    denominator = np.sum(centered ** 2)

    require(
        denominator > 0,
        "Invalid pretreatment trend window."
    )

    return np.sum(
        centered * (values - values.mean())
    ) / denominator


def prepare_features(data, panel, config):

    market = config["treatment"]["treatment_marketplace"]

    intervention = config["treatment"]["intervention_day"]

    pre = panel.loc[
        panel["marketplace"].eq(market)
        & panel["day_number"].lt(intervention)
    ].copy()

    require(
        not pre.duplicated(
            ["product_id", "day_number"]
        ).any(),
        "Duplicate pretreatment product observations."
    )

    require(
        pre["direct_treatment"].eq(0).all()
        and pre["spillover_treatment"].eq(0).all(),
        "Treatment exposure detected in feature construction."
    )

    require(
        set(pre["product_id"]) == set(data["product_id"]),
        "Pretreatment product coverage mismatch."
    )

    required = [
        "base_price", "base_demand",
        "selling_price", "units_sold", "revenue",
        "demand", "promotion", "festival",
        "seasonal_factor", "competitor_avg_price",
        "starting_inventory"
    ]

    require(
        np.isfinite(
            pre[required].to_numpy(dtype=float)
        ).all(),
        "Invalid pretreatment feature inputs."
    )

    require(
        pre["promotion"].isin([0, 1]).all()
        and pre["festival"].isin([0, 1]).all(),
        "Invalid calendar or promotion indicators."
    )

    records = []

    for product_id, group in pre.groupby("product_id"):

        group = group.sort_values("day_number")

        require(
            group["day_number"].tolist()
            == list(range(1, intervention)),
            "Incomplete pretreatment product history."
        )

        dates = pd.to_datetime(group["date"])

        expected_dates = pd.date_range(
            config["dataset"]["start_date"],
            periods=intervention - 1,
            freq="D"
        )

        require(
            np.array_equal(
                dates.to_numpy(),
                expected_dates.to_numpy()
            ),
            "Pretreatment calendar mismatch."
        )

        weekend = dates.dt.day_of_week.ge(5)

        require(
            weekend.any() and (~weekend).any(),
            "Both weekday and weekend observations required."
        )

        require(
            group["base_price"].nunique() == 1
            and group["base_demand"].nunique() == 1
            and group["category"].nunique() == 1
            and group["treatment_group"].nunique() == 1,
            "Inconsistent pretreatment product metadata."
        )

        records.append({
            "product_id": product_id,
            "category": group["category"].iloc[0],
            "treatment_group": group["treatment_group"].iloc[0],
            "base_price": group["base_price"].iloc[0],
            "base_demand": group["base_demand"].iloc[0],
            "pre_avg_price": group["selling_price"].mean(),
            "pre_avg_units_sold": group["units_sold"].mean(),
            "pre_avg_revenue": group["revenue"].mean(),
            "pre_promotion_rate": group["promotion"].mean(),
            "pre_festival_rate": group["festival"].mean(),
            "pre_avg_seasonal_factor": group["seasonal_factor"].mean(),
            "pre_price_std": group["selling_price"].std(ddof=1),
            "pre_units_std": group["units_sold"].std(ddof=1),
            "pre_revenue_std": group["revenue"].std(ddof=1),
            "pre_demand_std": group["demand"].std(ddof=1),
            "pre_revenue_trend": slope(
                group["day_number"], group["revenue"]
            ),
            "pre_units_trend": slope(
                group["day_number"], group["units_sold"]
            ),
            "pre_competitor_price_mean": group[
                "competitor_avg_price"
            ].mean(),
            "pre_competitor_price_std": group[
                "competitor_avg_price"
            ].std(ddof=1),
            "pre_weekend_units_difference": (
                group.loc[weekend, "units_sold"].mean()
                - group.loc[~weekend, "units_sold"].mean()
            ),
            "pre_stockout_rate": (
                group["demand"] > group["starting_inventory"]
            ).mean()
        })

    features = pd.DataFrame(records)

    comparable = NUMERIC_FEATURES + ADDITIONAL_FEATURES[:3]

    reference = data.merge(
        features,
        on="product_id",
        validate="one_to_one",
        suffixes=("_stored", "_reconstructed")
    )

    for column in comparable:

        np.testing.assert_allclose(
            reference[column + "_stored"],
            reference[column + "_reconstructed"],
            rtol=1e-10,
            atol=1e-7
        )

    for column in ["category", "treatment_group"]:

        require(
            reference[column + "_stored"].eq(
                reference[column + "_reconstructed"]
            ).all(),
            f"Invalid product metadata: {column}"
        )

    extended = data.merge(
        features[["product_id"] + ADDITIONAL_FEATURES[3:]],
        on="product_id",
        how="left",
        validate="one_to_one",
        sort=False
    )

    require(
        extended["product_id"].equals(
            data["product_id"]
        ),
        "Product ordering changed during feature preparation."
    )

    require(
        np.isfinite(
            extended[EXTENDED_FEATURES].to_numpy(dtype=float)
        ).all(),
        "Non-finite extended features."
    )

    return extended


def fit_nuisance(data, features, config):

    columns = features + CATEGORICAL_FEATURES

    require(
        set(features).issubset(EXTENDED_FEATURES),
        "Unapproved feature supplied to nuisance model."
    )

    X = data[columns]

    t = data["treatment"].to_numpy(dtype=int)

    folds, strategy = create_folds(
        data, seed=RANDOM_SEED
    )

    settings = config["analysis"]["dml"]["models"]["att"]

    def preprocessing():

        return ColumnTransformer([
            ("numeric", StandardScaler(), features),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ])

    propensity_template = Pipeline([
        ("preprocessor", preprocessing()),
        (
            "classifier",
            LogisticRegression(
                **settings["LogisticRegression"]
            )
        )
    ])

    outcome_template = Pipeline([
        ("preprocessor", preprocessing()),
        ("regressor", Ridge(**settings["Ridge"]))
    ])

    propensity = np.full(len(data), np.nan)

    fold_ids = np.zeros(len(data), dtype=int)

    coverage = np.zeros(len(data), dtype=int)

    predictions = {
        outcome: {
            0: np.full(len(data), np.nan),
            1: np.full(len(data), np.nan)
        }
        for outcome in OUTCOMES
    }

    for fold, (train, test) in enumerate(folds, start=1):

        require(
            not np.intersect1d(train, test).size,
            "Product leakage detected."
        )

        model_t = clone(propensity_template)

        model_t.fit(X.iloc[train], t[train])

        propensity[test] = model_t.predict_proba(
            X.iloc[test]
        )[:, 1]

        for group in [0, 1]:

            group_train = train[t[train] == group]

            for outcome in OUTCOMES:

                y = data[outcome].to_numpy(dtype=float)

                model_y = clone(outcome_template)

                model_y.fit(
                    X.iloc[group_train],
                    y[group_train]
                )

                predictions[outcome][group][test] = (
                    model_y.predict(X.iloc[test])
                )

        fold_ids[test] = fold

        coverage[test] += 1

    require(
        coverage.eq(1).all() if isinstance(coverage, pd.Series)
        else np.all(coverage == 1),
        "Incomplete out-of-fold coverage."
    )

    require(
        np.isfinite(propensity).all(),
        "Invalid propensity predictions."
    )

    for outcome in OUTCOMES:

        for group in [0, 1]:

            require(
                np.isfinite(
                    predictions[outcome][group]
                ).all(),
                "Invalid outcome predictions."
            )

    return propensity, predictions, fold_ids, strategy


def analyze(data, config):

    effects = []
    diagnostics = []
    nuisance = []

    t = data["treatment"].to_numpy(dtype=int)

    for specification, features in [
        ("primary_feature_reference", NUMERIC_FEATURES),
        ("extended_pre_treatment_features", EXTENDED_FEATURES)
    ]:

        e, predictions, folds, strategy = fit_nuisance(
            data, features, config
        )

        for outcome in OUTCOMES:

            y = data[outcome].to_numpy(dtype=float)

            mu0 = predictions[outcome][0]

            mu1 = predictions[outcome][1]

            scores = aipw_score(
                y, t, mu0, mu1, e
            )

            overall = summarize_scores(
                scores, t, e,
                outcome, "ATE", "ALL"
            )

            subgroup_results = []

            for category in sorted(data["category"].unique()):

                mask = data["category"].eq(category).to_numpy()

                subgroup_results.append(
                    summarize_scores(
                        scores[mask], t[mask], e[mask],
                        outcome, "CATE", category
                    )
                )

            np.testing.assert_allclose(
                sum(
                    row["estimated_effect"]
                    * row["total_products"]
                    for row in subgroup_results
                ) / len(data),
                overall["estimated_effect"],
                rtol=1e-12,
                atol=1e-8
            )

            for row in [overall] + subgroup_results:

                row["specification"] = specification

                row["numeric_feature_count"] = len(features)

                effects.append(row)

            diagnostics.append(pd.DataFrame({
                "specification": specification,
                "product_id": data["product_id"],
                "category": data["category"],
                "outcome": outcome,
                "treatment": t,
                "fold": folds,
                "observed_outcome_change": y,
                "predicted_untreated_change": mu0,
                "predicted_treated_change": mu1,
                "propensity_score": e,
                "propensity_clipped": np.clip(e, LOWER, UPPER),
                "aipw_score": scores
            }))

            for group, prediction in [(0, mu0), (1, mu1)]:

                mask = t == group

                nuisance.append({
                    "specification": specification,
                    "outcome": outcome,
                    "treatment_group": group,
                    "observations": int(mask.sum()),
                    "out_of_fold_mae": mean_absolute_error(
                        y[mask], prediction[mask]
                    ),
                    "out_of_fold_rmse": np.sqrt(
                        mean_squared_error(
                            y[mask], prediction[mask]
                        )
                    ),
                    "propensity_brier_score": brier_score_loss(t, e),
                    "propensity_roc_auc": roc_auc_score(t, e),
                    "cross_fitting_strategy": strategy
                })

    return (
        pd.DataFrame(effects),
        pd.concat(diagnostics, ignore_index=True),
        pd.DataFrame(nuisance)
    )


def main():

    config = load_config(ROOT)

    data = load_data()

    panel = pd.read_csv(
        ROOT / "data/raw/daily_marketplace_panel.csv"
    )

    extended = prepare_features(data, panel, config)

    effects, diagnostics, nuisance = analyze(
        extended, config
    )

    original = pd.read_csv(
        ROOT / "data/processed/dml_ate_cate_diagnostics.csv"
    )

    reference = diagnostics[
        diagnostics["specification"].eq(
            "primary_feature_reference"
        )
    ].drop(columns="specification")

    pd.testing.assert_frame_equal(
        reference.reset_index(drop=True),
        original,
        check_exact=False,
        rtol=1e-9,
        atol=1e-6
    )

    output = ROOT / "reports/dml_extended_diagnostics"

    output.mkdir(parents=True, exist_ok=True)

    feature_table = extended[
        ["product_id", "category"] + EXTENDED_FEATURES
    ]

    artifacts = {
        "dml_extended_pre_treatment_features.csv": feature_table,
        "dml_extended_feature_effects.csv": effects,
        "dml_extended_feature_diagnostics.csv": diagnostics,
        "dml_extended_feature_nuisance_metrics.csv": nuisance
    }

    for name, frame in artifacts.items():

        require(
            not frame.isna().any().any(),
            f"Missing values in {name}"
        )

        frame.to_csv(output / name, index=False)

        print(name, ":", frame.shape)

    print("\nPRIMARY FEATURE REPRODUCTION: PASS")

    print("Primary numeric features:", len(NUMERIC_FEATURES))

    print("Extended numeric features:", len(EXTENDED_FEATURES))

    constant_features = [
        column for column in EXTENDED_FEATURES
        if feature_table[column].nunique() == 1
    ]

    print("Constant numeric features:", constant_features)

    print("\nATE FEATURE SENSITIVITY")

    print(effects[effects["estimand"].eq("ATE")][[
        "specification",
        "outcome",
        "estimated_effect",
        "exploratory_ci_lower",
        "exploratory_ci_upper",
        "treated_within_support",
        "controls_within_support",
        "clipped_propensity_count"
    ]].round(4).to_string(index=False))

    print("\nOUT-OF-FOLD NUISANCE PERFORMANCE")

    print(nuisance.round(4).to_string(index=False))

    print("\nPrimary estimators modified: NO")
    print("Feature inputs restricted to pretreatment data: YES")
    print("Interpretation: exploratory feature-scope sensitivity")
    print("EXTENDED DML FEATURE ANALYSIS COMPLETED.")


if __name__ == "__main__":

    main()
