import csv
import json
import tempfile
import unittest
from pathlib import Path

import yaml

from adsim_ese.aggregation import aggregate_results
from adsim_ese.consolidation import consolidate_results


class TestESEV06FactorReporting(unittest.TestCase):

    def test_nested_factors_are_reported_and_aggregated(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)

            runs = [
                {
                    "run": 1,
                    "repetition": 1,
                    "seed": 42,
                    "reaction_delay_s": 0.0,
                    "collision": False,
                },
                {
                    "run": 2,
                    "repetition": 1,
                    "seed": 42,
                    "reaction_delay_s": 0.5,
                    "collision": True,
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
                        "factors": {
                            "vehicles.ego.controller.reaction_delay_s":
                                run["reaction_delay_s"],
                        },
                    }
                }

                result = {
                    "parameters": {},
                    "intermediate": {},
                    "kpis": {
                        "collision": run["collision"],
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
                result_rows = list(csv.DictReader(file))

            factor_column = (
                "factors."
                "vehicles.ego.controller.reaction_delay_s"
            )

            self.assertIn(
                factor_column,
                result_rows[0],
            )

            self.assertEqual(
                [row[factor_column] for row in result_rows],
                ["0.0", "0.5"],
            )

            summary_path = aggregate_results(output_directory)

            with summary_path.open(
                "r", encoding="utf-8", newline=""
            ) as file:
                summary_rows = list(csv.DictReader(file))

            self.assertEqual(len(summary_rows), 2)

            self.assertEqual(
                [row[factor_column] for row in summary_rows],
                ["0.0", "0.5"],
            )

            self.assertEqual(
                summary_rows[0][
                    "kpis.collision.true_rate"
                ],
                "0.0",
            )

            self.assertEqual(
                summary_rows[1][
                    "kpis.collision.true_rate"
                ],
                "1.0",
            )


if __name__ == "__main__":
    unittest.main()
