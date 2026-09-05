from copy import deepcopy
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

    runs = []

    for repetition_index in range(repetitions):
        resolved = deepcopy(config)

        resolved["experiment"]["seed"] = base_seed + repetition_index
        resolved["experiment"]["repetition"] = repetition_index + 1

        runs.append(resolved)

    return runs
