from typing import Any


def run_simulation(config: dict[str, Any]) -> dict[str, Any]:
    """Execute a deterministic seed-dependent simulation for ESE v0.5."""
    parameters = config["parameters"]
    seed = config["experiment"]["seed"]

    impairment_level = parameters["impairment_level"]

    stopping_distance_m = (
        20.0
        + impairment_level * 4.0
        + (seed - 42) * 0.5
    )

    collision_occurred = stopping_distance_m >= 22.0

    return {
        "status": "completed",
        "parameters": parameters,
        "intermediate": {
            "aeb_triggered": True,
        },
        "kpis": {
            "stopping_distance_m": stopping_distance_m,
            "collision_occurred": collision_occurred,
        },
        "metadata": {
            "seed": seed,
        },
    }
