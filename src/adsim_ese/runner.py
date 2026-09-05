import argparse
import importlib
from collections.abc import Callable
from typing import Any

from adsim_ese.config import load_experiment_config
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


def run_experiment(config_path: str) -> tuple[dict[str, Any], str]:
    """Load, execute, and store one ESE experiment run."""
    config = load_experiment_config(config_path)

    entry_point = config["simulation"]["entry_point"]
    run_simulation = load_entry_point(entry_point)

    result = run_simulation(config)
    run_directory = save_evidence(config_path, config, result)

    return result, str(run_directory)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an ADSim ESE experiment.")
    parser.add_argument(
        "--config",
        required=True,
        help="Path to the ESE experiment YAML file.",
    )
    args = parser.parse_args()

    result, run_directory = run_experiment(args.config)

    print(result)
    print(f"Evidence: {run_directory}")


if __name__ == "__main__":
    main()
