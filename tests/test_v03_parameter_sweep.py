import unittest

from adsim_ese.config import load_experiment_config
from adsim_ese.experiment import resolve_runs


class TestESEV03ParameterSweep(unittest.TestCase):

    def test_parameter_sweep_resolves_deterministically(self) -> None:
        config = load_experiment_config(
            "configs/ese_v03_parameter_sweep.yaml"
        )

        runs_a = resolve_runs(config)
        runs_b = resolve_runs(config)

        self.assertEqual(len(runs_a), 12)
        self.assertEqual(runs_a, runs_b)

        self.assertEqual(
            [run["experiment"]["run"] for run in runs_a],
            list(range(1, 13)),
        )

        self.assertEqual(
            [run["experiment"]["seed"] for run in runs_a],
            [42, 43] * 6,
        )

        combinations = [
            (
                run["parameters"]["initial_speed_mps"],
                run["parameters"]["impairment_level"],
                run["experiment"]["repetition"],
            )
            for run in runs_a
        ]

        self.assertEqual(
            combinations,
            [
                (10.0, 0.0, 1),
                (10.0, 0.0, 2),
                (10.0, 0.5, 1),
                (10.0, 0.5, 2),
                (10.0, 1.0, 1),
                (10.0, 1.0, 2),
                (15.0, 0.0, 1),
                (15.0, 0.0, 2),
                (15.0, 0.5, 1),
                (15.0, 0.5, 2),
                (15.0, 1.0, 1),
                (15.0, 1.0, 2),
            ],
        )


if __name__ == "__main__":
    unittest.main()
