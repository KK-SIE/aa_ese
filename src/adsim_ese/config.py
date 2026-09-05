from pathlib import Path
from typing import Any

import yaml


def load_experiment_config(path: str | Path) -> dict[str, Any]:
    """Load and minimally validate an ESE experiment definition."""
    config_path = Path(path)

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Experiment configuration must be a YAML mapping.")

    required_sections = ("experiment", "simulation", "parameters", "outputs")

    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required section: {section}")

    return config
