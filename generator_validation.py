from pathlib import Path

import csv
import os
import shutil
import tempfile

import numpy as np
import pandas as pd

from pipeline_validation import (
    require,
    load_contracts,
    validate_csv,
    validate_raw_datasets
)


def validate_product_frame(frame, config):

    dataset = config["dataset"]
    treatment = config["treatment"]
    settings = config["product_generation"]

    require(
        len(frame) == dataset["number_of_products"],
        "Generated product count is incorrect."
    )

    require(
        not frame.isna().any().any(),
        "Generated products contain missing values."
    )

    require(
        frame["product_id"].is_unique,
        "Duplicate generated product IDs."
    )

    require(
        frame.groupby("category").size().to_dict()
        == config["categories"],
        "Generated category counts are incorrect."
    )

    require(
        set(frame["treatment_group"]) == {
            "treated", "control"
        },
        "Invalid generated treatment labels."
    )

    require(
        frame["treated_in_flipkart"].isin(
            [True, False]
        ).all(),
        "Invalid generated treatment flags."
    )

    treated = frame["treatment_group"].eq("treated")

    require(
        frame["treated_in_flipkart"].eq(treated).all(),
        "Generated treatment flags are inconsistent."
    )

    require(
        treated.sum() == treatment["total_treated_products"],
        "Generated treated product count is incorrect."
    )

    require(
        (~treated).sum() == treatment["total_control_products"],
        "Generated control product count is incorrect."
    )

    for category in config["categories"]:

        group = frame.loc[
            frame["category"].eq(category)
        ]

        require(
            group["treatment_group"].eq("treated").sum()
            == treatment["treated_products_per_category"],
            f"Invalid generated treated count: {category}"
        )

        require(
            group["treatment_group"].eq("control").sum()
            == treatment["control_products_per_category"],
            f"Invalid generated control count: {category}"
        )

    numeric = frame[
        [
            "base_price",
            "base_demand",
            "price_elasticity",
            "selection_weight"
        ]
    ]

    require(
        np.isfinite(
            numeric.to_numpy(dtype=float)
        ).all(),
        "Generated products contain non-finite values."
    )

    require(
        frame["base_price"].between(
            settings["base_price_min"],
            settings["base_price_max"]
        ).all(),
        "Generated base prices are outside configured bounds."
    )

    require(
        frame["base_demand"].between(
            settings["base_demand_min"],
            settings["base_demand_max"]
        ).all(),
        "Generated base demand is outside configured bounds."
    )

    require(
        frame["price_elasticity"].eq(
            settings["price_elasticity"]
        ).all(),
        "Generated price elasticity is inconsistent."
    )

    require(
        frame["selection_weight"].gt(0).all(),
        "Invalid generated selection weights."
    )

    require(
        np.allclose(
            frame["selection_weight"],
            (frame["base_demand"] / frame["base_price"]).round(8),
            rtol=1e-9,
            atol=1e-8
        ),
        "Generated selection weights are inconsistent."
    )


def validate_product_file(root, config):

    root = Path(root)

    contracts = load_contracts(root)

    frame = validate_csv(
        root / "data/raw/products.csv",
        contracts["raw_csv"]["products.csv"],
        config["dataset"]["number_of_products"]
    )

    validate_product_frame(frame, config)

    return frame


class PublicationRollbackError(RuntimeError):
    pass


def publish_file_set(
    raw_dir,
    staged_dir,
    names,
    replace_file=None
):

    if replace_file is None:
        replace_file = os.replace

    raw_dir = Path(raw_dir)
    staged_dir = Path(staged_dir)

    backup_dir = staged_dir / "publication_backups"

    backup_dir.mkdir()

    existed = {}

    for name in names:

        require(
            Path(name).name == name,
            f"Invalid publication filename: {name}"
        )

        require(
            (staged_dir / name).is_file(),
            f"Missing validated staged output: {name}"
        )

        destination = raw_dir / name

        existed[name] = destination.exists()

        if existed[name]:

            shutil.copy2(
                destination,
                backup_dir / name
            )

    try:

        for name in names:

            replace_file(
                staged_dir / name,
                raw_dir / name
            )

    except BaseException as original_error:

        errors = []

        for name in names:

            destination = raw_dir / name

            try:

                if existed[name]:

                    os.replace(
                        backup_dir / name,
                        destination
                    )

                elif destination.exists():

                    destination.unlink()

            except Exception as error:

                errors.append(
                    f"{name}: {error}"
                )

        if errors:

            raise PublicationRollbackError(
                f"Dataset publication failed: {original_error}. "
                f"Rollback errors: {errors}. "
                f"Recovery backups: {backup_dir}"
            ) from original_error

        raise


def publish_products(
    root,
    config,
    records,
    fieldnames
):

    root = Path(root)

    frame = pd.DataFrame(
        records,
        columns=fieldnames
    )

    contracts = load_contracts(root)

    expected = contracts["raw_csv"]["products.csv"]

    require(
        frame.columns.tolist() == expected["columns"],
        "Generated product schema is invalid."
    )

    validate_product_frame(frame, config)

    raw_dir = root / "data/raw"

    raw_dir.mkdir(parents=True, exist_ok=True)

    stage = Path(
        tempfile.mkdtemp(
            prefix=".product_generation_",
            dir=raw_dir
        )
    )

    preserve_stage = False

    try:

        path = stage / "products.csv"

        # Preserve the original CSV writer and serialization.
        with path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            writer.writerows(records)

        reloaded = validate_csv(
            path,
            expected,
            config["dataset"]["number_of_products"]
        )

        validate_product_frame(
            reloaded,
            config
        )

        publish_file_set(
            raw_dir,
            stage,
            ["products.csv"]
        )

    except PublicationRollbackError:

        preserve_stage = True

        raise

    finally:

        if not preserve_stage:

            shutil.rmtree(stage)

    return raw_dir / "products.csv"


def publish_panel_and_truth(
    root,
    config,
    panel,
    ground_truth
):

    root = Path(root)

    contracts = load_contracts(root)

    expected_rows = config["dataset"][
        "expected_observations"
    ]

    frames = {
        "daily_marketplace_panel.csv": panel,
        "ground_truth_effects.csv": ground_truth
    }

    for name, frame in frames.items():

        contract = contracts["raw_csv"][name]

        require(
            frame.columns.tolist() == contract["columns"],
            f"Invalid generated schema: {name}"
        )

        require(
            len(frame) == expected_rows,
            f"Invalid generated observation count: {name}"
        )

        require(
            not frame.isna().any().any(),
            f"Missing generated values: {name}"
        )

        require(
            not frame.duplicated(
                contract["unique_key"]
            ).any(),
            f"Duplicate generated keys: {name}"
        )

        require(
            np.isfinite(
                frame.select_dtypes(
                    include="number"
                ).to_numpy()
            ).all(),
            f"Non-finite generated values: {name}"
        )

    raw_dir = root / "data/raw"

    raw_dir.mkdir(parents=True, exist_ok=True)

    stage = Path(
        tempfile.mkdtemp(
            prefix=".panel_generation_",
            dir=raw_dir
        )
    )

    preserve_stage = False

    try:

        staged_root = stage / "project"

        staged_raw = staged_root / "data/raw"

        staged_raw.mkdir(parents=True)

        staged_config = staged_root / "data_generation"

        staged_config.mkdir()

        shutil.copy2(
            root / "data_generation/generation_config.json",
            staged_config / "generation_config.json"
        )

        shutil.copy2(
            raw_dir / "products.csv",
            staged_raw / "products.csv"
        )

        for name, frame in frames.items():

            frame.to_csv(
                staged_raw / name,
                index=False
            )

        # Comprehensive validation happens before either
        # final panel or ground-truth CSV is replaced.
        summary = validate_raw_datasets(
            staged_root,
            contracts
        )

        require(
            summary["panel_observations"] == expected_rows,
            "Staged panel validation failed."
        )

        require(
            summary["ground_truth_observations"] == expected_rows,
            "Staged ground-truth validation failed."
        )

        publish_file_set(
            raw_dir,
            staged_raw,
            list(frames)
        )

    except PublicationRollbackError:

        preserve_stage = True

        raise

    finally:

        if not preserve_stage:

            shutil.rmtree(stage)

    return (
        raw_dir / "daily_marketplace_panel.csv",
        raw_dir / "ground_truth_effects.csv"
    )
