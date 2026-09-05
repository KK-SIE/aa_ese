import unittest

from adsim_ese.config import load_experiment_config
from adsim_ese.experiment import resolve_runs


class TestESEV02Repetitions(unittest.TestCase):

    def test_repetitions_resolve_to_deterministic_seeds(self) -> None:
        config = load_experiment_config(
            "configs/ese_v02_repetitions.yaml"
        )

        runs_a = resolve_runs(config)
        runs_b = resolve_runs(config)

        self.assertEqual(len(runs_a), 3)
        self.assertEqual(runs_a, runs_b)

        self.assertEqual(
            [run["experiment"]["repetition"] for run in runs_a],
            [1, 2, 3],
        )

        self.assertEqual(
            [run["experiment"]["seed"] for run in runs_a],
            [42, 43, 44],
        )


if __name__ == "__main__":
    unittest.main()
