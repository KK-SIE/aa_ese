import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def save_evidence(
    config_path: str | Path,
    config: dict[str, Any],
    result: dict[str, Any],
) -> Path:
    """Store the evidence package for one ESE run."""
    source_config_path = Path(config_path)
    output_root = Path(config["outputs"]["directory"])

    experiment = config["experiment"]
    repetition = experiment.get("repetition", 1)
    run_index = experiment.get("run", repetition)
    seed = experiment["seed"]

    run_id = f"run_{run_index:03d}_seed_{seed}"
    run_directory = output_root / run_id

    run_directory.mkdir(parents=True, exist_ok=False)

    shutil.copy2(
        source_config_path,
        run_directory / "experiment.yaml",
    )

    with (run_directory / "resolved_config.yaml").open(
        "w", encoding="utf-8"
    ) as file:
        yaml.safe_dump(config, file, sort_keys=False)

    with (run_directory / "result.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(result, file, indent=2)

    metadata = {
        "run_id": run_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "repetition": repetition,
        "seed": seed,
        "entry_point": config["simulation"]["entry_point"],
    }

    with (run_directory / "metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=2)

    return run_directory
