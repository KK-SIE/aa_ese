import csv
import tempfile
import unittest
from pathlib import Path

from adsim_ese.aggregation import aggregate_results


class TestESEV05Aggregation(unittest.TestCase):

    def test_repeated_runs_aggregate_to_descriptive_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)
            results_path = output_directory / "results.csv"

            fieldnames = [
                "run",
                "repetition",
                "seed",
                "parameters.impairment_level",
                "kpis.stopping_distance_m",
                "kpis.collision_occurred",
            ]

            rows = [
                {
                    "run": 1,
                    "repetition": 1,
                    "seed": 42,
                    "parameters.impairment_level": 0.5,
                    "kpis.stopping_distance_m": 20.0,
                    "kpis.collision_occurred": False,
                },
                {
                    "run": 2,
                    "repetition": 2,
                    "seed": 43,
                    "parameters.impairment_level": 0.5,
                    "kpis.stopping_distance_m": 20.5,
                    "kpis.collision_occurred": False,
                },
                {
                    "run": 3,
                    "repetition": 3,
                    "seed": 44,
                    "parameters.impairment_level": 0.5,
                    "kpis.stopping_distance_m": 21.0,
                    "kpis.collision_occurred": True,
                },
            ]

            with results_path.open(
                "w", encoding="utf-8", newline=""
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames,
                )
                writer.writeheader()
                writer.writerows(rows)

            summary_path = aggregate_results(output_directory)

            self.assertEqual(
                summary_path,
                output_directory / "summary.csv",
            )

            with summary_path.open(
                "r", encoding="utf-8", newline=""
            ) as file:
                summary_rows = list(csv.DictReader(file))

            self.assertEqual(len(summary_rows), 1)

            row = summary_rows[0]

            self.assertEqual(
                row["parameters.impairment_level"],
                "0.5",
            )

            self.assertEqual(
                row["kpis.stopping_distance_m.count"],
                "3",
            )
            self.assertEqual(
                row["kpis.stopping_distance_m.mean"],
                "20.5",
            )
            self.assertEqual(
                row["kpis.stopping_distance_m.min"],
                "20.0",
            )
            self.assertEqual(
                row["kpis.stopping_distance_m.max"],
                "21.0",
            )

            self.assertEqual(
                row["kpis.collision_occurred.count"],
                "3",
            )
            self.assertEqual(
                row["kpis.collision_occurred.true_count"],
                "1",
            )
            self.assertAlmostEqual(
                float(row["kpis.collision_occurred.true_rate"]),
                1.0 / 3.0,
            )


    def test_intermediate_observations_are_descriptively_aggregated(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)
            results_path = output_directory / "results.csv"

            fieldnames = [
                "run",
                "repetition",
                "seed",
                "parameters.rain_severity",
                "intermediate.sensor_state.coverage_ratio_mean",
            ]

            rows = [
                {
                    "run": 1,
                    "repetition": 1,
                    "seed": 42,
                    "parameters.rain_severity": "L2",
                    "intermediate.sensor_state.coverage_ratio_mean": 0.70,
                },
                {
                    "run": 2,
                    "repetition": 2,
                    "seed": 43,
                    "parameters.rain_severity": "L2",
                    "intermediate.sensor_state.coverage_ratio_mean": 0.75,
                },
                {
                    "run": 3,
                    "repetition": 3,
                    "seed": 44,
                    "parameters.rain_severity": "L2",
                    "intermediate.sensor_state.coverage_ratio_mean": 0.80,
                },
            ]

            with results_path.open(
                "w", encoding="utf-8", newline=""
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames,
                )
                writer.writeheader()
                writer.writerows(rows)

            summary_path = aggregate_results(output_directory)

            with summary_path.open(
                "r", encoding="utf-8", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
            row = rows[0]

            prefix = (
                "intermediate.sensor_state."
                "coverage_ratio_mean"
            )

            self.assertEqual(row[f"{prefix}.count"], "3")
            self.assertAlmostEqual(
                float(row[f"{prefix}.mean"]), 0.75
            )
            self.assertAlmostEqual(
                float(row[f"{prefix}.min"]), 0.70
            )
            self.assertAlmostEqual(
                float(row[f"{prefix}.max"]), 0.80
            )


if __name__ == "__main__":
    unittest.main()
