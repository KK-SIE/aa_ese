import csv
import json
import tempfile
import unittest
from pathlib import Path

import yaml

from adsim_ese.consolidation import consolidate_results


class TestESEV04Consolidation(unittest.TestCase):

    def test_evidence_packages_consolidate_to_result_table(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)

            runs = [
                {
                    "run": 1,
                    "repetition": 1,
                    "seed": 42,
                    "speed": 10.0,
                    "quality": 1.0,
                    "critical": False,
                },
                {
                    "run": 2,
                    "repetition": 2,
                    "seed": 43,
                    "speed": 10.0,
                    "quality": 1.2,
                    "critical": True,
                },
            ]

            for run in runs:
                run_directory = (
                    output_directory
                    / f"run_{run['run']:03d}_seed_{run['seed']}"
                )
                run_directory.mkdir()

                resolved_config = {
                    "experiment": {
                        "run": run["run"],
                        "repetition": run["repetition"],
                        "seed": run["seed"],
                    }
                }

                result = {
                    "parameters": {
                        "speed": run["speed"],
                    },
                    "intermediate": {
                        "quality": run["quality"],
                    },
                    "kpis": {
                        "critical": run["critical"],
                    },
                }

                with (run_directory / "resolved_config.yaml").open(
                    "w", encoding="utf-8"
                ) as file:
                    yaml.safe_dump(resolved_config, file)

                with (run_directory / "result.json").open(
                    "w", encoding="utf-8"
                ) as file:
                    json.dump(result, file)

            results_path = consolidate_results(output_directory)

            self.assertEqual(
                results_path,
                output_directory / "results.csv",
            )

            with results_path.open(
                "r", encoding="utf-8", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 2)

            self.assertEqual(
                list(rows[0].keys()),
                [
                    "run",
                    "repetition",
                    "seed",
                    "parameters.speed",
                    "intermediate.quality",
                    "kpis.critical",
                ],
            )

            self.assertEqual(rows[0]["run"], "1")
            self.assertEqual(rows[0]["repetition"], "1")
            self.assertEqual(rows[0]["seed"], "42")
            self.assertEqual(rows[0]["parameters.speed"], "10.0")
            self.assertEqual(rows[0]["intermediate.quality"], "1.0")
            self.assertEqual(rows[0]["kpis.critical"], "False")

            self.assertEqual(rows[1]["run"], "2")
            self.assertEqual(rows[1]["seed"], "43")
            self.assertEqual(rows[1]["kpis.critical"], "True")


    def test_nested_result_sections_are_recursively_flattened(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)

            run_directory = output_directory / "run_001_seed_42"
            run_directory.mkdir()

            resolved_config = {
                "experiment": {
                    "run": 1,
                    "repetition": 1,
                    "seed": 42,
                }
            }

            result = {
                "parameters": {
                    "rain_severity": "L2",
                },
                "intermediate": {
                    "sensor_state": {
                        "coverage_ratio_mean": 0.725,
                        "coverage_ratio_max": 0.825,
                        "evaluated_frames": 256,
                    }
                },
                "kpis": {
                    "collision_occurred": False,
                },
            }

            with (run_directory / "resolved_config.yaml").open(
                "w", encoding="utf-8"
            ) as file:
                yaml.safe_dump(resolved_config, file)

            with (run_directory / "result.json").open(
                "w", encoding="utf-8"
            ) as file:
                json.dump(result, file)

            results_path = consolidate_results(output_directory)

            with results_path.open(
                "r", encoding="utf-8", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
            row = rows[0]

            self.assertEqual(
                row["intermediate.sensor_state.coverage_ratio_mean"],
                "0.725",
            )
            self.assertEqual(
                row["intermediate.sensor_state.coverage_ratio_max"],
                "0.825",
            )
            self.assertEqual(
                row["intermediate.sensor_state.evaluated_frames"],
                "256",
            )
            self.assertEqual(
                row["kpis.collision_occurred"],
                "False",
            )


if __name__ == "__main__":
    unittest.main()
