from copy import deepcopy
from itertools import product
from typing import Any


def _set_existing_path(
    config: dict[str, Any],
    path: str,
    value: Any,
) -> None:
    """Set an existing dotted configuration path.

    Plain sweep names remain backward-compatible and are interpreted
    as entries below ``parameters``.
    """
    if "." not in path:
        config["parameters"][path] = value
        return

    keys = path.split(".")
    target: Any = config

    for key in keys[:-1]:
        if not isinstance(target, dict) or key not in target:
            raise ValueError(
                f"Sweep path does not exist in configuration: {path}"
            )
        target = target[key]

    final_key = keys[-1]

    if not isinstance(target, dict) or final_key not in target:
        raise ValueError(
            f"Sweep path does not exist in configuration: {path}"
        )

    target[final_key] = value


def resolve_runs(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Resolve one experiment definition into concrete run configurations."""
    experiment = config["experiment"]

    repetitions = experiment.get("repetitions", 1)
    base_seed = experiment.get("base_seed", experiment.get("seed"))

    if not isinstance(repetitions, int) or repetitions < 1:
        raise ValueError("experiment.repetitions must be an integer >= 1.")

    if base_seed is None:
        raise ValueError(
            "Experiment must define either experiment.base_seed or experiment.seed."
        )

    sweep = config.get("sweep", {})

    if sweep:
        factor_names = list(sweep.keys())
        factor_values = [sweep[name] for name in factor_names]
        combinations = list(product(*factor_values))
    else:
        factor_names = []
        combinations = [()]

    runs = []
    run_index = 1

    for combination in combinations:
        factor_values_for_run = dict(zip(factor_names, combination))

        for repetition_index in range(repetitions):
            resolved = deepcopy(config)

            factors: dict[str, Any] = {}

            for path, value in factor_values_for_run.items():
                _set_existing_path(
                    resolved,
                    path,
                    value,
                )

                canonical_path = (
                    path
                    if "." in path
                    else f"parameters.{path}"
                )
                factors[canonical_path] = value

            resolved["experiment"]["factors"] = factors
            resolved["experiment"]["run"] = run_index
            resolved["experiment"]["repetition"] = repetition_index + 1
            resolved["experiment"]["seed"] = base_seed + repetition_index

            runs.append(resolved)
            run_index += 1

    return runs
