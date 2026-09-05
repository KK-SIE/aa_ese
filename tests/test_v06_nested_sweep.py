import unittest

from adsim_ese.experiment import resolve_runs


class TestESEV06NestedSweep(unittest.TestCase):

    def test_dotted_sweep_path_updates_nested_configuration(self) -> None:
        config = {
            "experiment": {
                "name": "ese_v06_nested_sweep",
                "repetitions": 1,
                "base_seed": 42,
            },
            "simulation": {
                "entry_point": "examples.ese_v01_smoke:run_simulation",
            },
            "parameters": {},
            "vehicles": {
                "ego": {
                    "controller": {
                        "reaction_delay_s": 0.25,
                    }
                },
                "crossing": {
                    "start_delay_s": 0.0,
                },
            },
            "sweep": {
                "vehicles.ego.controller.reaction_delay_s": [
                    0.0,
                    0.5,
                ],
                "vehicles.crossing.start_delay_s": [
                    0.0,
                    1.0,
                ],
            },
            "outputs": {
                "directory": "results/ese_v06_nested_sweep",
            },
        }

        runs = resolve_runs(config)

        self.assertEqual(len(runs), 4)

        combinations = [
            (
                run["vehicles"]["ego"]["controller"][
                    "reaction_delay_s"
                ],
                run["vehicles"]["crossing"]["start_delay_s"],
            )
            for run in runs
        ]

        self.assertEqual(
            combinations,
            [
                (0.0, 0.0),
                (0.0, 1.0),
                (0.5, 0.0),
                (0.5, 1.0),
            ],
        )

        self.assertEqual(
            runs[0]["experiment"]["factors"],
            {
                "vehicles.ego.controller.reaction_delay_s": 0.0,
                "vehicles.crossing.start_delay_s": 0.0,
            },
        )

        self.assertEqual(
            runs[3]["experiment"]["factors"],
            {
                "vehicles.ego.controller.reaction_delay_s": 0.5,
                "vehicles.crossing.start_delay_s": 1.0,
            },
        )

        self.assertEqual(
            [run["experiment"]["run"] for run in runs],
            [1, 2, 3, 4],
        )

        self.assertEqual(
            [run["experiment"]["seed"] for run in runs],
            [42, 42, 42, 42],
        )

        self.assertEqual(
            config["vehicles"]["ego"]["controller"][
                "reaction_delay_s"
            ],
            0.25,
        )

    def test_flat_sweep_names_are_recorded_canonically(self) -> None:
        config = {
            "experiment": {
                "name": "ese_v06_flat_compatibility",
                "repetitions": 1,
                "base_seed": 42,
            },
            "simulation": {
                "entry_point": "examples.ese_v01_smoke:run_simulation",
            },
            "parameters": {
                "initial_speed_mps": 10.0,
            },
            "sweep": {
                "initial_speed_mps": [
                    10.0,
                    15.0,
                ],
            },
            "outputs": {
                "directory": "results/ese_v06_flat_compatibility",
            },
        }

        runs = resolve_runs(config)

        self.assertEqual(
            runs[0]["experiment"]["factors"],
            {
                "parameters.initial_speed_mps": 10.0,
            },
        )

        self.assertEqual(
            runs[1]["experiment"]["factors"],
            {
                "parameters.initial_speed_mps": 15.0,
            },
        )

        self.assertEqual(
            runs[1]["parameters"]["initial_speed_mps"],
            15.0,
        )

    def test_invalid_dotted_sweep_path_is_rejected(self) -> None:
        config = {
            "experiment": {
                "name": "ese_v06_invalid_nested_sweep",
                "repetitions": 1,
                "base_seed": 42,
            },
            "simulation": {
                "entry_point": "examples.ese_v01_smoke:run_simulation",
            },
            "parameters": {},
            "vehicles": {
                "ego": {
                    "controller": {
                        "reaction_delay_s": 0.25,
                    }
                },
            },
            "sweep": {
                "vehicles.egoo.controller.reaction_delay_s": [
                    0.0,
                    0.5,
                ],
            },
            "outputs": {
                "directory": "results/ese_v06_invalid_nested_sweep",
            },
        }

        with self.assertRaises(ValueError):
            resolve_runs(config)


if __name__ == "__main__":
    unittest.main()
