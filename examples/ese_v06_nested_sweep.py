from typing import Any


def run_simulation(config: dict[str, Any]) -> dict[str, Any]:
    """Deterministic nested-configuration smoke simulation for ESE v0.6."""
    reaction_delay_s = float(
        config["vehicles"]["ego"]["controller"]["reaction_delay_s"]
    )

    collision = reaction_delay_s >= 0.5

    return {
        "status": "completed",
        "parameters": {},
        "intermediate": {
            "reaction_delay_s": reaction_delay_s,
        },
        "kpis": {
            "collision": collision,
        },
    }
