import csv
import json
from pathlib import Path
from typing import Any

import yaml


def _flatten_section(
    prefix: str,
    values: dict[str, Any],
) -> dict[str, Any]:
    """Recursively flatten one result section using dotted column names."""
    flattened: dict[str, Any] = {}

    for key, value in values.items():
        dotted_key = f"{prefix}.{key}"

        if isinstance(value, dict):
            flattened.update(
                _flatten_section(
                    dotted_key,
                    value,
                )
            )
        else:
            flattened[dotted_key] = value

    return flattened


def consolidate_results(output_directory: str | Path) -> Path:
    """Consolidate individual ESE evidence packages into results.csv."""
    output_directory = Path(output_directory)

    rows = []

    run_directories = sorted(
        path
        for path in output_directory.iterdir()
        if path.is_dir() and path.name.startswith("run_")
    )

    for run_directory in run_directories:
        with (run_directory / "resolved_config.yaml").open(
            "r", encoding="utf-8"
        ) as file:
            resolved_config = yaml.safe_load(file)

        with (run_directory / "result.json").open(
            "r", encoding="utf-8"
        ) as file:
            result = json.load(file)

        experiment = resolved_config["experiment"]

        row = {
            "run": experiment.get("run", experiment.get("repetition", 1)),
            "repetition": experiment.get("repetition", 1),
            "seed": experiment["seed"],
        }

        factors = experiment.get("factors", {})
        row.update(_flatten_section("factors", factors))

        for section in ("parameters", "intermediate", "kpis"):
            values = result.get(section, {})
            row.update(_flatten_section(section, values))

        rows.append(row)

    if not rows:
        raise ValueError(
            f"No ESE run evidence found in: {output_directory}"
        )

    fieldnames = list(rows[0].keys())

    for row in rows[1:]:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    results_path = output_directory / "results.csv"

    with results_path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="raise",
        )
        writer.writeheader()
        writer.writerows(rows)

    return results_path
