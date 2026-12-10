#########################################
# Programmer: Mira Mickelson
# Final Project
# Last Edit Date:
#########################################

"""
Final Project Simulation

Simulate the decomposition of hydrogen peroxide using parameters from a text file.

Functions
---------
new_parameters
    Read and validate initial parameters from a text file.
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
plot_scenarios
    Run both parameter sets and display their three-panel comparison.
format_plot_axis
    Apply the shared simulation plot colors and formatting.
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
time_step, initial_concentration, and rate_constant are read from
simulation_parameters.txt.
"""

import csv
import math
from pathlib import Path

PARAMETERS_FILE = "simulation_parameters.txt"
PLOT_PALETTE = {
    "scenario_1": "#2878A5",
    "scenario_2": "#D97745",
    "background": "#FAF8F3",
    "text": "#263238",
    "grid": "#D8DEE5",
}
_SCENARIO_PARAMETER_FILES = {
    "Scenario 1": "simulation_parameters.txt",
    "Scenario 2": "simulation_custom_parameters.txt",
}


def format_plot_axis(axis, title, x_label, y_label):
    """Apply consistent styling to a Matplotlib axis."""
    axis.set_facecolor(PLOT_PALETTE["background"])
    axis.set_title(title, color=PLOT_PALETTE["text"], fontsize=10, fontweight="bold")
    axis.set_xlabel(x_label, color=PLOT_PALETTE["text"], fontsize=9)
    axis.set_ylabel(y_label, color=PLOT_PALETTE["text"], fontsize=9)
    axis.tick_params(axis="both", colors=PLOT_PALETTE["text"], labelsize=8)
    axis.grid(
        True,
        color=PLOT_PALETTE["grid"],
        linestyle=":",
        linewidth=0.8,
    )
    axis.set_axisbelow(True)
    for spine in axis.spines.values():
        spine.set_color(PLOT_PALETTE["grid"])


def plot_scenarios():
    """Run both parameter sets and display their three-panel comparison."""
    import matplotlib.pyplot as plt

    global PARAMETERS_FILE
    previous_parameter_file = PARAMETERS_FILE
    results = {}
    try:
        for scenario, parameter_file in _SCENARIO_PARAMETER_FILES.items():
            PARAMETERS_FILE = parameter_file
            results[scenario] = simulate_reaction()
    finally:
        PARAMETERS_FILE = previous_parameter_file

    figure, axes = plt.subplots(
        2,
        3,
        figsize=(17, 8),
        squeeze=False,
        sharex="col",
        sharey="col",
    )
    for row, (scenario, result) in enumerate(results.items()):
        time = [point[0] for point in result[-1]]
        peroxide = [point[1] for point in result[-1]]
        rate = [point[3] for point in result[-1]]
        rate_constant = result[2]
        color = PLOT_PALETTE[f"scenario_{row + 1}"]

        format_plot_axis(
            axes[row, 0],
            f"{scenario}: H2O2 concentration over time",
            "Time (s)",
            "Concentration (mol/L)",
        )
        axes[row, 0].plot(time, peroxide, color=color, linewidth=2)

        format_plot_axis(
            axes[row, 1],
            f"{scenario}: Decay rate over time",
            "Time (s)",
            "Rate (mol/L/s)",
        )
        axes[row, 1].plot(time, rate, color=color, linewidth=2)

        format_plot_axis(
            axes[row, 2],
            f"{scenario}: Rate vs H2O2 concentration",
            "H2O2 concentration (mol/L)",
            "Rate (mol/L/s)",
        )
        axes[row, 2].plot(
            peroxide,
            rate,
            color=color,
            linewidth=2,
            label=rf"$r_{{decay}}=-k[H_2O_2]$, $k={rate_constant:g}\,\mathrm{{s}}^{{-1}}$",
        )
        axes[row, 2].legend(
            loc="center left",
            bbox_to_anchor=(1.02, 0.5),
            frameon=False,
            fontsize=8,
            labelcolor=PLOT_PALETTE["text"],
        )

    figure.suptitle(
        "Hydrogen Peroxide Decomposition by Scenario",
        fontsize=14,
        fontweight="bold",
    )
    figure.tight_layout(rect=(0, 0, 0.83, 0.96))
    plt.show()


def new_parameters():
    """Read and validate the simulation parameters from the parameters file."""
    parameters_path = Path(PARAMETERS_FILE)
    if not parameters_path.is_absolute():
        parameters_path = Path(__file__).resolve().parent / parameters_path
    parsed_parameters = {}
    with parameters_path.open(encoding="utf-8") as parameters_file:
        for line_number, line in enumerate(parameters_file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(
                    f"Invalid parameter format on line {line_number}; expected key=value."
                )
            name, value = (part.strip() for part in line.split("=", 1))
            if name not in {"time_step", "initial_concentration", "rate_constant"}:
                raise ValueError(f"Unknown simulation parameter '{name}'.")
            if name in parsed_parameters:
                raise ValueError(f"Duplicate simulation parameter '{name}'.")
            try:
                parsed_parameters[name] = float(value)
            except ValueError as error:
                raise ValueError(
                    f"Simulation parameter '{name}' must be a number."
                ) from error

    required_parameters = {"time_step", "initial_concentration", "rate_constant"}
    missing_parameters = required_parameters - parsed_parameters.keys()
    if missing_parameters:
        raise ValueError(
            "Missing simulation parameter(s): "
            + ", ".join(sorted(missing_parameters))
            + "."
        )

    for name, value in parsed_parameters.items():
        if not math.isfinite(value):
            raise ValueError(f"Simulation parameter '{name}' must be finite.")
    if parsed_parameters["time_step"] <= 0:
        raise ValueError("Time step must be greater than zero.")
    if parsed_parameters["initial_concentration"] < 0:
        raise ValueError("Initial concentration cannot be negative.")
    if parsed_parameters["rate_constant"] <= 0:
        raise ValueError("Rate constant must be greater than zero.")

    return (
        parsed_parameters["time_step"],
        parsed_parameters["initial_concentration"],
        parsed_parameters["rate_constant"],
    )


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