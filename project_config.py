from pathlib import Path
from datetime import date, timedelta
import json


ROOT = Path(__file__).resolve().parent


def require(condition, message):

    if not condition:
        raise ValueError(message)


def load_config(root=ROOT):

    path = (
        Path(root) / "data_generation" /
        "generation_config.json"
    )

    with path.open(encoding="utf-8") as file:
        config = json.load(file)

    dataset = config["dataset"]
    treatment = config["treatment"]
    analysis = config["analysis"]
    simulation = config["simulation_parameters"]

    require(
        sum(config["categories"].values())
        == dataset["number_of_products"],
        "Invalid configured category counts."
    )

    require(
        len(set(config["marketplaces"]))
        == dataset["number_of_marketplaces"]
        == len(config["marketplaces"]),
        "Invalid configured marketplace count."
    )

    require(
        dataset["number_of_products"]
        * dataset["number_of_days"]
        * dataset["number_of_marketplaces"]
        == dataset["expected_observations"],
        "Invalid configured observation count."
    )

    require(
        1 < treatment["intervention_day"]
        <= dataset["number_of_days"],
        "Invalid intervention day."
    )

    require(
        treatment["treatment_marketplace"]
        in config["marketplaces"],
        "Invalid treatment marketplace."
    )

    require(
        analysis["dml"]["cross_fitting_folds"] >= 2,
        "Invalid cross-fitting fold count."
    )

    require(
        analysis["dml"]["bootstrap_iterations"] >= 2,
        "Invalid bootstrap iteration count."
    )

    require(
        analysis["scm"]["placebo_space_iterations"] > 0,
        "Invalid placebo iteration count."
    )

    require(
        0 <= simulation["promotion_probability"] <= 1,
        "Invalid promotion probability."
    )

    for key in [
        "marketplace_price_factors",
        "marketplace_demand_factors"
    ]:

        require(
            set(simulation[key])
            == set(config["marketplaces"]),
            f"Incomplete marketplace factors: {key}"
        )

        require(
            all(value > 0 for value in simulation[key].values()),
            f"Non-positive marketplace factor: {key}"
        )


    for key in [
        "number_of_products",
        "number_of_days",
        "number_of_marketplaces",
        "expected_observations"
    ]:

        require(
            type(dataset[key]) is int
            and dataset[key] > 0,
            f"Invalid integer dataset setting: {key}"
        )

    require(
        dataset["number_of_marketplaces"] >= 2,
        "At least two marketplaces are required."
    )

    for key in [
        "treated_products_per_category",
        "control_products_per_category",
        "total_treated_products",
        "total_control_products",
        "intervention_day"
    ]:

        require(
            type(treatment[key]) is int
            and treatment[key] > 0,
            f"Invalid integer treatment setting: {key}"
        )

    for category, count in config["categories"].items():

        require(
            type(count) is int
            and count == (
                treatment["treated_products_per_category"]
                + treatment["control_products_per_category"]
            ),
            f"Inconsistent category allocation: {category}"
        )

    require(
        treatment["total_treated_products"]
        == treatment["treated_products_per_category"]
        * len(config["categories"]),
        "Invalid total treated product count."
    )

    require(
        treatment["total_control_products"]
        == treatment["control_products_per_category"]
        * len(config["categories"]),
        "Invalid total control product count."
    )

    require(
        0 <= treatment["price_reduction_pct"] < 100,
        "Invalid configured price reduction."
    )

    require(
        0 <= config["spillover"]["demand_reduction_pct"] <= 100,
        "Invalid configured spillover reduction."
    )

    dml = analysis["dml"]
    scm = analysis["scm"]

    for key in [
        "random_seed",
        "cross_fitting_folds",
        "bootstrap_iterations"
    ]:

        require(
            type(dml[key]) is int,
            f"Invalid integer DML setting: {key}"
        )

    require(
        dml["random_seed"] >= 0,
        "Invalid DML random seed."
    )

    require(
        dml["cross_fitting_folds"] <= min(
            treatment["total_treated_products"],
            treatment["total_control_products"]
        ),
        "Cross-fitting folds exceed treatment-group size."
    )

    require(
        type(scm["placebo_space_random_seed"]) is int
        and scm["placebo_space_random_seed"] >= 0,
        "Invalid placebo random seed."
    )

    require(
        type(scm["placebo_space_iterations"]) is int,
        "Invalid placebo iteration type."
    )

    fake_day = scm["placebo_time_intervention_day"]
    fake_days = scm["placebo_time_post_days"]

    require(
        type(fake_day) is int
        and type(fake_days) is int
        and fake_day > 1
        and fake_days > 0
        and fake_day + fake_days - 1
        < treatment["intervention_day"],
        "Placebo time evaluation overlaps the actual intervention."
    )

    robustness = scm["robustness_intervention_days"]

    require(
        len(robustness) == len(set(robustness))
        and treatment["intervention_day"] in robustness
        and all(
            type(day) is int
            and 1 < day <= dataset["number_of_days"]
            for day in robustness
        ),
        "Invalid robustness intervention dates."
    )

    require(
        simulation["minimum_target_inventory"] > 0
        and simulation["target_inventory_multiplier"] > 0
        and simulation["minimum_expected_demand"] > 0
        and simulation["seasonal_cycle_days"] > 0
        and simulation["price_noise_mean"] > 0
        and simulation["price_noise_standard_deviation"] >= 0
        and simulation["weekend_demand_multiplier"] > 0
        and 0 <= simulation["seasonal_amplitude"] < 1,
        "Invalid simulation parameters."
    )

    for festival_date in simulation["festival_dates"]:

        date.fromisoformat(festival_date)

    require(
        config["output"]["products_file"] == "products.csv"
        and config["output"]["panel_file"]
        == "daily_marketplace_panel.csv"
        and config["output"]["ground_truth_file"]
        == "ground_truth_effects.csv",
        "Configured filenames differ from current dataset contracts."
    )

    return config


CONFIG = load_config()

DATASET = CONFIG["dataset"]

TREATMENT = CONFIG["treatment"]

DML = CONFIG["analysis"]["dml"]

SCM = CONFIG["analysis"]["scm"]

SIMULATION = CONFIG["simulation_parameters"]

INTERVENTION_DAY = TREATMENT["intervention_day"]

PRE_END_DAY = INTERVENTION_DAY - 1

POST_DAYS = DATASET["number_of_days"] - PRE_END_DAY

START_DATE = date.fromisoformat(DATASET["start_date"])

END_DATE = START_DATE + timedelta(
    days=DATASET["number_of_days"] - 1
)

INTERVENTION_DATE = START_DATE + timedelta(
    days=PRE_END_DAY
)

MARKETPLACE = TREATMENT["treatment_marketplace"]
