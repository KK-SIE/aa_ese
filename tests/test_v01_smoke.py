import unittest

from adsim_ese.config import load_experiment_config
from adsim_ese.runner import load_entry_point


class TestESEV01Smoke(unittest.TestCase):

    def test_same_config_and_seed_produce_same_result(self) -> None:
        config = load_experiment_config("configs/ese_v01_smoke.yaml")
        run_simulation = load_entry_point(
            config["simulation"]["entry_point"]
        )

        result_a = run_simulation(config)
        result_b = run_simulation(config)

        self.assertEqual(result_a, result_b)


if __name__ == "__main__":
    unittest.main()
