import csv
from collections import OrderedDict
from pathlib import Path
from typing import Any


def _parse_bool(value: str) -> bool | None:
    if value == "True":
        return True
    if value == "False":
        return False
    return None


def _parse_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def aggregate_results(output_directory: str | Path) -> Path:
    """Aggregate repeated ESE runs into a descriptive summary."""
    output_directory = Path(output_directory)
    results_path = output_directory / "results.csv"

    with results_path.open(
        "r", encoding="utf-8", newline=""
    ) as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError(
            f"No ESE results found in: {results_path}"
        )

    factor_columns = [
        column
        for column in rows[0]
        if column.startswith("factors.")
    ]

    parameter_columns = [
        column
        for column in rows[0]
        if column.startswith("parameters.")
    ]

    grouping_columns = (
        factor_columns
        if factor_columns
        else parameter_columns
    )

    result_columns = [
        column
        for column in rows[0]
        if (
            column.startswith("intermediate.")
            or column.startswith("kpis.")
        )
    ]

    groups: dict[tuple[str, ...], list[dict[str, str]]] = OrderedDict()

    for row in rows:
        key = tuple(row[column] for column in grouping_columns)
        groups.setdefault(key, []).append(row)

    summary_rows: list[dict[str, Any]] = []

    for key, group_rows in groups.items():
        summary_row: dict[str, Any] = {
            column: value
            for column, value in zip(grouping_columns, key)
        }

        for column in result_columns:
            values = [row[column] for row in group_rows]

            bool_values = [_parse_bool(value) for value in values]

            if all(value is not None for value in bool_values):
                typed_bool_values = [
                    value
                    for value in bool_values
                    if value is not None
                ]

                true_count = sum(typed_bool_values)

                summary_row[f"{column}.count"] = len(typed_bool_values)
                summary_row[f"{column}.true_count"] = true_count
                summary_row[f"{column}.true_rate"] = (
                    true_count / len(typed_bool_values)
                )
                continue

            float_values = [_parse_float(value) for value in values]

            if all(value is not None for value in float_values):
                typed_float_values = [
                    value
                    for value in float_values
                    if value is not None
                ]

                summary_row[f"{column}.count"] = len(typed_float_values)
                summary_row[f"{column}.mean"] = (
                    sum(typed_float_values) / len(typed_float_values)
                )
                summary_row[f"{column}.min"] = min(typed_float_values)
                summary_row[f"{column}.max"] = max(typed_float_values)

        summary_rows.append(summary_row)

    fieldnames: list[str] = []

    for row in summary_rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    summary_path = output_directory / "summary.csv"

    with summary_path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="raise",
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    return summary_path
