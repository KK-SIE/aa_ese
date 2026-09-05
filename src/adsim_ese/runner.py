import argparse
import importlib
from collections.abc import Callable
from typing import Any

from adsim_ese.aggregation import aggregate_results
from adsim_ese.config import load_experiment_config
from adsim_ese.consolidation import consolidate_results
from adsim_ese.experiment import resolve_runs
from adsim_ese.results import save_evidence


def load_entry_point(entry_point: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Load a simulation function from a module:function entry-point string."""
    try:
        module_name, function_name = entry_point.split(":", maxsplit=1)
    except ValueError as exc:
        raise ValueError(
            "Simulation entry point must have the form 'module:function'."
        ) from exc

    module = importlib.import_module(module_name)
    function = getattr(module, function_name)

    if not callable(function):
        raise TypeError(f"Simulation entry point is not callable: {entry_point}")

    return function


def run_experiment(config_path: str) -> list[tuple[dict[str, Any], str]]:
    """Resolve, execute, and store all runs of one ESE experiment."""
    config = load_experiment_config(config_path)
    resolved_runs = resolve_runs(config)

    completed_runs = []

    for resolved_config in resolved_runs:
        entry_point = resolved_config["simulation"]["entry_point"]
        run_simulation = load_entry_point(entry_point)

        result = run_simulation(resolved_config)
        run_directory = save_evidence(
            config_path,
            resolved_config,
            result,
        )

        completed_runs.append((result, str(run_directory)))

    consolidate_results(config["outputs"]["directory"])
    aggregate_results(config["outputs"]["directory"])

    return completed_runs


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an ADSim ESE experiment.")
    parser.add_argument(
        "--config",
        required=True,
        help="Path to the ESE experiment YAML file.",
    )
    args = parser.parse_args()

    completed_runs = run_experiment(args.config)

    for result, run_directory in completed_runs:
        print(result)
        print(f"Evidence: {run_directory}")


if __name__ == "__main__":
    main()
