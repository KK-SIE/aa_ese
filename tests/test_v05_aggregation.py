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


if __name__ == "__main__":
    unittest.main()
