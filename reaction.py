"""
Final Project Simulation

Simulate the decomposition of hydrogen peroxide. The program prompts for the initial concentration and uses fixed,
illustrative values for the rate constant and time step.

Functions
---------
new_parameters
    Get user input for initial parameters #MAYBE?#
step_reaction
    Calculate the reaction state after one time step.
count_half_lives
    Decide if a half life passed.
check_if_complete
    Decide whether the reaction is effectively complete.
simulate_reaction
    Run the simulation and calculate total reaction time, final oxygen gas concentration, and half life count.
write_summary
    Write parameters and simulation metrics to a text file.
write_trajectory
    Write time-series data to a CSV file.
main
    Coordinate the program workflow.

Physics model
-------------
rate_of_decay = - rate_constant * next_concentration
next_concentration = initial_concentration * e ^ ( - rate_constant * next_time)
half_life = ln (2) / rate_constant

Concentrations are in mol/L, time is in seconds

Simulation parameters
---------------------
initial_concentration is entered by the user; time_step and rate_constant are fixed below.
"""

import csv
import math

TIME_STEP = 0.005
RATE_CONSTANT = 0.05  # Illustrative; actual kinetics depend on reaction conditions.


def new_parameters():
    """Get the initial concentration and return the fixed simulation parameters"""
    initial_concentration = float(input("Enter the initial concentration (mol/L): "))

    if not math.isfinite(initial_concentration):
        raise ValueError("Initial concentration must be a finite number.")
    if initial_concentration < 0:
        raise ValueError("Initial concentration cannot be negative.")

    return TIME_STEP, initial_concentration, RATE_CONSTANT


def step_reaction(time_step, initial_concentration, rate_constant, next_time):
    """Calculate new states for all variables after one time step"""
    next_time = next_time + time_step
    next_concentration = initial_concentration * math.exp(-rate_constant * next_time)
    rate_of_decay = -rate_constant * next_concentration

    return next_time, next_concentration, rate_of_decay


def count_half_lives(previous_time, next_time, rate_constant):
    """Return whether this step crossed a half-life boundary"""
    half_life = math.log(2) / rate_constant
    previous_half_lives = math.floor(previous_time / half_life)
    next_half_lives = math.floor(next_time / half_life)

    return next_half_lives > previous_half_lives


def check_if_complete(initial_concentration, next_concentration):
    """Return whether 1% or less of the initial concentration remains"""
    return next_concentration <= initial_concentration * 0.01


def simulate_reaction():
    """Run the simulation and return its results and time-series data."""
    time_step, initial_concentration, rate_constant = new_parameters()
    next_time = 0.0
    next_concentration = initial_concentration
    half_life_count = 0
    trajectory = [(next_time, next_concentration, 0.0, -rate_constant * next_concentration)]

    while not check_if_complete(initial_concentration, next_concentration):
        previous_time = next_time
        next_time, next_concentration, rate_of_decay = step_reaction(
            time_step, initial_concentration, rate_constant, next_time
        )
        if count_half_lives(previous_time, next_time, rate_constant):
            half_life_count += 1
        oxygen_concentration = (initial_concentration - next_concentration) / 2
        trajectory.append((next_time, next_concentration, oxygen_concentration, rate_of_decay))

    final_oxygen_concentration = (initial_concentration - next_concentration) / 2
    return (
        time_step,
        initial_concentration,
        rate_constant,
        next_time,
        next_concentration,
        final_oxygen_concentration,
        half_life_count,
        trajectory,
    )


def write_summary(
    time_step,
    initial_concentration,
    rate_constant,
    total_time,
    final_concentration,
    final_oxygen_concentration,
    half_life_count,
    filename="summary.txt",
):
    """Write parameters and simulation results to a text file"""
    with open(filename, "w", encoding="utf-8") as summary_file:
        summary_file.write(f"Time step: {time_step} s\n")
        summary_file.write(f"Rate constant: {rate_constant} 1/s\n")
        summary_file.write(f"Initial concentration: {initial_concentration} mol/L\n")
        summary_file.write(f"Total reaction time: {total_time} s\n")
        summary_file.write(f"Final hydrogen peroxide concentration: {final_concentration} mol/L\n")
        summary_file.write(f"Final oxygen concentration: {final_oxygen_concentration} mol/L\n")
        summary_file.write(f"Half-lives passed: {half_life_count}\n")


def write_trajectory(trajectory, filename="trajectory.csv"):
    """Write time-series data to a CSV file"""
    with open(filename, "w", newline="", encoding="utf-8") as trajectory_file:
        writer = csv.writer(trajectory_file)
        writer.writerow(
            [
                "time_s",
                "hydrogen_peroxide_concentration_mol_per_L",
                "oxygen_concentration_mol_per_L",
                "rate_of_decay_mol_per_L_per_s",
            ]
        )
        writer.writerows(trajectory)


def main():
    """Coordinates all workflow"""
    (   
        time_step,
        initial_concentration,
        rate_constant,
        total_time,
        final_concentration,
        final_oxygen_concentration,
        half_life_count,
        trajectory,
    ) = simulate_reaction()
    write_summary(
        time_step,
        initial_concentration,
        rate_constant,
        total_time,
        final_concentration,
        final_oxygen_concentration,
        half_life_count,
    )
    write_trajectory(trajectory)


if __name__ == "__main__":
    main()