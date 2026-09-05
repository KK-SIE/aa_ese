from typing import Any


def run_simulation(config: dict[str, Any]) -> dict[str, Any]:
    """Execute a minimal deterministic simulation for the ESE v0.1 smoke test."""
    parameters = config["parameters"]
    seed = config["experiment"]["seed"]

    initial_speed_mps = parameters["initial_speed_mps"]
    pedestrian_distance_m = parameters["pedestrian_distance_m"]

    stopping_distance_m = initial_speed_mps * 2.0
    collision_occurred = stopping_distance_m >= pedestrian_distance_m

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
