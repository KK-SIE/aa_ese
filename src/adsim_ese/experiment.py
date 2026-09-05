from copy import deepcopy
from itertools import product
from typing import Any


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
        parameter_values = dict(zip(factor_names, combination))

        for repetition_index in range(repetitions):
            resolved = deepcopy(config)

            resolved["parameters"].update(parameter_values)

            resolved["experiment"]["run"] = run_index
            resolved["experiment"]["repetition"] = repetition_index + 1
            resolved["experiment"]["seed"] = base_seed + repetition_index

            runs.append(resolved)
            run_index += 1

    return runs
