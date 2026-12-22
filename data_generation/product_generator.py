from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg
from generator_validation import publish_products


import csv
import json
import random
from pathlib import Path


# Project root directory
ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "data_generation" / "generation_config.json"
OUTPUT_PATH = ROOT_DIR / "data" / "raw" / "products.csv"


def weighted_sample_without_replacement(items, weights, count, rng):
    """Select items using relative weights, without selecting duplicates."""
    remaining_items = items.copy()
    remaining_weights = weights.copy()
    selected = []

    if count > len(remaining_items):
        raise ValueError("Selection count cannot exceed available products.")

    for _ in range(count):
        if sum(remaining_weights) <= 0:
            raise ValueError("Selection weights must have a positive total.")

        chosen = rng.choices(
            remaining_items,
            weights=remaining_weights,
            k=1
        )[0]

        index = remaining_items.index(chosen)
        selected.append(chosen)

        remaining_items.pop(index)
        remaining_weights.pop(index)

    return selected


def main():
    # Load configuration
    config = cfg.load_config(ROOT_DIR)

    rng = random.Random(config["random_seed"])

    categories = config["categories"]
    product_settings = config["product_generation"]
    treatment_settings = config["treatment"]

    total_products = config["dataset"]["number_of_products"]
    treated_per_category = treatment_settings[
        "treated_products_per_category"
    ]
    control_per_category = treatment_settings[
        "control_products_per_category"
    ]

    # Validate configuration
    if sum(categories.values()) != total_products:
        raise ValueError("Category product counts must equal total products.")

    if treated_per_category + control_per_category != min(categories.values()):
        raise ValueError(
            "Treated and control counts must add up to products per category."
        )

    if treatment_settings["total_treated_products"] != (
        treated_per_category * len(categories)
    ):
        raise ValueError("Total treated product count is inconsistent.")

    if treatment_settings["total_control_products"] != (
        control_per_category * len(categories)
    ):
        raise ValueError("Total control product count is inconsistent.")

    products = []
    product_number = 1

    # Generate products category by category
    for category, count in categories.items():
        category_products = []

        for _ in range(count):
            base_price = round(
                rng.uniform(
                    product_settings["base_price_min"],
                    product_settings["base_price_max"]
                ),
                2
            )

            base_demand = rng.randint(
                product_settings["base_demand_min"],
                product_settings["base_demand_max"]
            )

            # Relative selection weight, not a propensity probability
            selection_weight = base_demand / base_price

            product = {
                "product_id": f"P{product_number:03d}",
                "product_name": f"{category} Product {product_number:03d}",
                "category": category,
                "base_price": base_price,
                "base_demand": base_demand,
                "price_elasticity": product_settings["price_elasticity"],
                "selection_weight": round(selection_weight, 8)
            }

            category_products.append(product)
            product_number += 1

        # Select exactly the configured number of treated products
        weights = [
            product["selection_weight"]
            for product in category_products
        ]

        treated_products = weighted_sample_without_replacement(
            category_products,
            weights,
            treated_per_category,
            rng
        )

        treated_ids = {
            product["product_id"]
            for product in treated_products
        }

        # Assign treatment and control labels
        for product in category_products:
            is_treated = product["product_id"] in treated_ids

            product["treatment_group"] = (
                "treated" if is_treated else "control"
            )
            product["treated_in_flipkart"] = is_treated

            products.append(product)

    # Save products CSV
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "product_id",
        "product_name",
        "category",
        "base_price",
        "base_demand",
        "price_elasticity",
        "selection_weight",
        "treatment_group",
        "treated_in_flipkart"
    ]

    publish_products(
        ROOT_DIR,
        config,
        products,
        fieldnames
    )

    # Print summary
    treated_count = sum(
        product["treatment_group"] == "treated"
        for product in products
    )
    control_count = sum(
        product["treatment_group"] == "control"
        for product in products
    )

    print("Product generation completed successfully!")
    print(f"Total products: {len(products)}")
    print(f"Treated products: {treated_count}")
    print(f"Control products: {control_count}")
    print(f"Categories: {len(categories)}")
    print(f"Output file: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
