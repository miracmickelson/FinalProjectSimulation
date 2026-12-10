import csv
import math
import os
import tempfile
import unittest
from unittest.mock import patch

import reaction


class ReactionTests(unittest.TestCase):
    def test_new_parameters_reads_all_values_from_file(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "simulation_parameters.txt")
            with open(filename, "w", encoding="utf-8") as parameters_file:
                parameters_file.write(
                    "time_step = 0.1\n"
                    "initial_concentration = 1.5\n"
                    "rate_constant = 0.2\n"
                )
            with patch.object(reaction, "PARAMETERS_FILE", filename):
                result = reaction.new_parameters()

            self.assertEqual(
                result,
                (0.1, 1.5, 0.2),
            )

    def test_new_parameters_rejects_negative_concentration(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "simulation_parameters.txt")
            with open(filename, "w", encoding="utf-8") as parameters_file:
                parameters_file.write(
                    "time_step = 0.1\n"
                    "initial_concentration = -1\n"
                    "rate_constant = 0.2\n"
                )
            with patch.object(reaction, "PARAMETERS_FILE", filename):
                with self.assertRaisesRegex(ValueError, "cannot be negative"):
                    reaction.new_parameters()

    def test_new_parameters_rejects_missing_parameters(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "simulation_parameters.txt")
            with open(filename, "w", encoding="utf-8") as parameters_file:
                parameters_file.write("time_step = 0.1\n")
            with patch.object(reaction, "PARAMETERS_FILE", filename):
                with self.assertRaisesRegex(ValueError, "Missing simulation parameter"):
                    reaction.new_parameters()

    def test_step_reaction_updates_time_concentration_and_rate(self):
        result = reaction.step_reaction(0.5, 2.0, 0.1, 1.0)
        expected_concentration = 2.0 * math.exp(-0.1 * 1.5)

        self.assertAlmostEqual(result[0], 1.5)
        self.assertAlmostEqual(result[1], expected_concentration)
        self.assertAlmostEqual(result[2], -0.1 * expected_concentration)

    def test_count_half_lives_detects_boundary_crossing(self):
        half_life = math.log(2) / 0.5

        self.assertTrue(
            reaction.count_half_lives(0.9 * half_life, 1.1 * half_life, 0.5)
        )
        self.assertFalse(
            reaction.count_half_lives(0.1 * half_life, 0.9 * half_life, 0.5)
        )

    def test_check_if_complete_uses_one_percent_cutoff(self):
        self.assertTrue(reaction.check_if_complete(1.0, 0.01))
        self.assertFalse(reaction.check_if_complete(1.0, 0.02))

    def test_simulate_reaction_returns_metrics_and_trajectory(self):
        with patch.object(reaction, "new_parameters", return_value=(0.1, 1.0, 1.0)):
            result = reaction.simulate_reaction()

        self.assertAlmostEqual(result[3], 4.7)
        self.assertAlmostEqual(result[4], math.exp(-4.7))
        self.assertAlmostEqual(result[5], (1.0 - math.exp(-4.7)) / 2)
        self.assertEqual(result[6], 6)
        self.assertEqual(len(result[7]), 48)
        self.assertAlmostEqual(result[7][-1][0], result[3])

    def test_write_summary_writes_simulation_results(self):
        values = (0.5, 1.0, 0.05, 10.0, 0.01, 0.495, 1)

        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "summary.txt")
            reaction.write_summary(*values, filename=filename)
            with open(filename, encoding="utf-8") as summary_file:
                summary = summary_file.read()

        self.assertIn("Total reaction time: 10.0 s", summary)
        self.assertIn("Half-lives passed: 1", summary)

    def test_write_trajectory_writes_header_and_rows(self):
        trajectory = [(0.0, 1.0, 0.0, -0.05), (0.5, 0.98, 0.01, -0.049)]

        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "trajectory.csv")
            reaction.write_trajectory(trajectory, filename=filename)
            with open(filename, newline="", encoding="utf-8") as trajectory_file:
                rows = list(csv.reader(trajectory_file))

        self.assertEqual(rows[0][0], "time_s")
        self.assertEqual(len(rows), len(trajectory) + 1)
        self.assertEqual(rows[1], ["0.0", "1.0", "0.0", "-0.05"])

    def test_main_sends_results_to_both_writers(self):
        results = (
            0.5,
            1.0,
            0.05,
            10.0,
            0.01,
            0.495,
            1,
            [(0.0, 1.0, 0.0, -0.05)],
        )
        with (
            patch.object(reaction, "simulate_reaction", return_value=results),
            patch.object(reaction, "write_summary") as write_summary,
            patch.object(reaction, "write_trajectory") as write_trajectory,
        ):
            reaction.main()

        write_summary.assert_called_once_with(*results[:7])
        write_trajectory.assert_called_once_with(results[7])


if __name__ == "__main__":
    unittest.main()