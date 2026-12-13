#########################################
# Programmer: Mira Mickelson
# Final Project
# Last Edit Date: 12/13/26
#########################################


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
GRAPH_CAPTIONS = (
    "With a larger rate constant (double), the concentration drops off much faster, "
    "and the reaction completes in half the time.",
    "The larger rate constant causes the initial rate to be much larger",
    "The slope of this graph equals the rate constant",
)


def format_plot_axis(axis, title, x_label, y_label):
    """Apply consistent styling to a Matplotlib axis.

    Args:
        axis: Matplotlib axis to format.
        title (str): Title displayed above the axis.
        x_label (str): Label displayed on the horizontal axis.
        y_label (str): Label displayed on the vertical axis.

    Returns:
        None
    """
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
    """Run both parameter sets and display their three-panel comparison.

    Args:
        None

    Returns:
        None
    """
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
        figsize=(17, 9),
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
    figure.tight_layout(rect=(0, 0.12, 0.83, 0.96))
    for column, caption in enumerate(GRAPH_CAPTIONS):
        words = caption.split()
        caption_lines = [
            " ".join(words[index : index + 7])
            for index in range(0, len(words), 7)
        ]
        position = axes[-1, column].get_position()
        figure.text(
            (position.x0 + position.x1) / 2,
            0.09,
            "\n".join(caption_lines),
            ha="center",
            va="top",
            fontsize=9,
            color=PLOT_PALETTE["text"],
        )
    plt.show()


def _create_scenario_animation(scenario_results):
    """Create a synchronized comparison animation for both scenarios.

    Args:
        scenario_results (list): Two-item scenario entries containing the scenario
            name, simulation result tuple, and Matplotlib color.

    Returns:
        matplotlib.animation.FuncAnimation: The configured synchronized animation.
    """
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    longest_time = max(result[3] for _, result, _ in scenario_results)
    maximum_concentration = max(result[1] for _, result, _ in scenario_results)
    frame_count = 36
    animation_times = [
        index * longest_time / (frame_count - 1) for index in range(frame_count)
    ]
    figure, axes = plt.subplots(
        2,
        2,
        figsize=(12, 7),
        squeeze=False,
    )
    figure.patch.set_facecolor(PLOT_PALETTE["background"])
    figure.suptitle(
        "Hydrogen Peroxide Decomposition: Scenario Comparison",
        fontsize=14,
        fontweight="bold",
        color=PLOT_PALETTE["text"],
    )
    figure.subplots_adjust(left=0.07, right=0.98, bottom=0.10, top=0.80, wspace=0.23, hspace=0.42)
    x_positions = [0.25, 0.39, 0.53, 0.67, 0.81]
    oxygen_color = "#388E7A"
    scenario_artists = []

    for column, (scenario, result, color) in enumerate(scenario_results):
        time_step, initial_concentration, rate_constant = result[:3]
        trajectory = result[-1]
        times = [point[0] for point in trajectory]
        peroxide = [point[1] for point in trajectory]
        oxygen = [point[2] for point in trajectory]
        half_life = math.log(2) / rate_constant

        molecule_axis = axes[0, column]
        molecule_axis.set_facecolor(PLOT_PALETTE["background"])
        molecule_axis.set(xlim=(0, 1), ylim=(0, 1))
        molecule_axis.axis("off")
        molecule_axis.set_title(
            f"{scenario}: representative molecules",
            color=PLOT_PALETTE["text"],
            fontsize=10,
            fontweight="bold",
        )
        molecule_axis.text(
            0.5,
            0.94,
            r"$2H_2O_2 \rightarrow 2H_2O + O_2$",
            ha="center",
            color=PLOT_PALETTE["text"],
            fontsize=10,
        )
        groups = {
            "H₂O₂": (color, [(x, y) for y in (0.73, 0.61) for x in x_positions], 1),
            "H₂O": (
                "#8796A5",
                [(x, y) for y in (0.42, 0.30) for x in x_positions],
                0,
            ),
            "O₂": ("#388E7A", [(x, 0.12) for x in x_positions], 0),
        }
        molecule_artists = {}
        for label, (molecule_color, positions, alpha) in groups.items():
            x_values, y_values = zip(*positions)
            molecule_artists[label] = molecule_axis.scatter(
                x_values,
                y_values,
                s=360,
                color=molecule_color,
                edgecolors=PLOT_PALETTE["text"],
                linewidths=0.7,
                alpha=alpha,
            )
            molecule_axis.text(
                0.02,
                sum(y_values) / len(y_values),
                label,
                ha="left",
                va="center",
                color=PLOT_PALETTE["text"],
                fontsize=8,
            )

        readout = figure.text(
            (column + 0.5) / 2,
            0.89,
            "",
            ha="center",
            va="top",
            color=PLOT_PALETTE["text"],
            fontsize=8,
        )
        history_axis = axes[1, column]
        format_plot_axis(
            history_axis,
            f"{scenario}: concentration history",
            "Time (s)",
            "Concentration (mol/L)",
        )
        history_axis.set_xlim(0, longest_time if longest_time > 0 else time_step)
        history_axis.set_ylim(
            0,
            maximum_concentration * 1.1 if maximum_concentration else 1,
        )
        peroxide_line, = history_axis.plot(
            [],
            [],
            color=color,
            linewidth=2,
            label="H₂O₂",
        )
        oxygen_line, = history_axis.plot(
            [],
            [],
            color=oxygen_color,
            linewidth=2,
            label="O₂",
        )
        time_cursor = history_axis.axvline(
            0,
            color=PLOT_PALETTE["text"],
            linestyle=":",
        )
        peroxide_marker, = history_axis.plot([], [], "o", color=color, markersize=5)
        oxygen_marker, = history_axis.plot(
            [],
            [],
            "o",
            color=oxygen_color,
            markersize=5,
        )
        history_axis.legend(frameon=False, labelcolor=PLOT_PALETTE["text"])
        scenario_artists.append(
            (
                times,
                peroxide,
                oxygen,
                initial_concentration,
                half_life,
                molecule_artists,
                readout,
                peroxide_line,
                oxygen_line,
                time_cursor,
                peroxide_marker,
                oxygen_marker,
            )
        )

    figure.text(
        0.5,
        0.035,
        "Particle opacity represents concentration",
        ha="center",
        color=PLOT_PALETTE["text"],
        fontsize=8,
    )

    def update(frame_number):
        """Update both scenario plots for one animation frame.

        Args:
            frame_number (int): Index of the current animation frame.

        Returns:
            None
        """
        animation_time = animation_times[frame_number]
        for (
            times,
            peroxide,
            oxygen,
            initial_concentration,
            half_life,
            molecule_artists,
            readout,
            peroxide_line,
            oxygen_line,
            time_cursor,
            peroxide_marker,
            oxygen_marker,
        ) in scenario_artists:
            current_time = min(animation_time, times[-1])
            trajectory_index = min(
                round(current_time / times[-1] * (len(times) - 1)),
                len(times) - 1,
            ) if times[-1] > 0 else 0
            current_time = times[trajectory_index]
            current_peroxide = peroxide[trajectory_index]
            current_oxygen = oxygen[trajectory_index]
            remaining_fraction = (
                current_peroxide / initial_concentration
                if initial_concentration > 0
                else 0
            )
            reacted_fraction = 1 - remaining_fraction
            molecule_artists["H₂O₂"].set_alpha(remaining_fraction)
            molecule_artists["H₂O"].set_alpha(reacted_fraction)
            molecule_artists["O₂"].set_alpha(reacted_fraction)
            peroxide_line.set_data(times[: trajectory_index + 1], peroxide[: trajectory_index + 1])
            oxygen_line.set_data(times[: trajectory_index + 1], oxygen[: trajectory_index + 1])
            time_cursor.set_xdata([current_time, current_time])
            peroxide_marker.set_data([current_time], [current_peroxide])
            oxygen_marker.set_data([current_time], [current_oxygen])
            finished = animation_time >= times[-1]
            readout.set_text(
                f"Time: {current_time:.2f} s"
                f"{' (complete)' if finished else ''} | "
                f"[H₂O₂]: {current_peroxide:.4f} mol/L | "
                f"[O₂]: {current_oxygen:.4f} mol/L\n"
                f"Half-lives passed: {math.floor(current_time / half_life)}"
            )

    animation = FuncAnimation(
        figure,
        update,
        frames=range(frame_count),
        interval=200,
        repeat=True,
        blit=False,
    )
    return animation


def animate_scenarios():
    """Create one synchronized animation comparing both parameter scenarios.

    Args:
        None

    Returns:
        list: A list containing the Matplotlib animation object.
    """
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

    scenario_results = [
        (scenario, result, PLOT_PALETTE[f"scenario_{index}"])
        for index, (scenario, result) in enumerate(results.items(), start=1)
    ]
    animation = _create_scenario_animation(scenario_results)
    plt.close(animation._fig)
    return [animation]


def new_parameters():
    """Read and validate the simulation parameters from the parameters file.

    Args:
        None

    Returns:
        tuple: The time step, initial concentration, and rate constant.

    Raises:
        ValueError: If the file is malformed or contains invalid or missing values.
    """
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
    """Calculate the time, concentration, and decay rate after one time step.

    Args:
        time_step (float): Duration added during the simulation step, in seconds.
        initial_concentration (float): Initial hydrogen peroxide concentration,
            in moles per liter.
        rate_constant (float): First-order rate constant, in inverse seconds.
        next_time (float): Current elapsed time before the step, in seconds.

    Returns:
        tuple: The updated time, hydrogen peroxide concentration, and decay rate.
    """
    next_time = next_time + time_step
    next_concentration = initial_concentration * math.exp(-rate_constant * next_time)
    rate_of_decay = -rate_constant * next_concentration

    return next_time, next_concentration, rate_of_decay


def count_half_lives(previous_time, next_time, rate_constant):
    """Determine whether a step crosses a half-life boundary.

    Args:
        previous_time (float): Elapsed time before the step, in seconds.
        next_time (float): Elapsed time after the step, in seconds.
        rate_constant (float): First-order rate constant, in inverse seconds.

    Returns:
        bool: True if the step crosses at least one additional half-life.
    """
    half_life = math.log(2) / rate_constant
    previous_half_lives = math.floor(previous_time / half_life)
    next_half_lives = math.floor(next_time / half_life)

    return next_half_lives > previous_half_lives


def check_if_complete(initial_concentration, next_concentration):
    """Check whether the reaction has reached the 1 percent cutoff.

    Args:
        initial_concentration (float): Initial hydrogen peroxide concentration,
            in moles per liter.
        next_concentration (float): Current hydrogen peroxide concentration,
            in moles per liter.

    Returns:
        bool: True if 1 percent or less of the initial concentration remains.
    """
    return next_concentration <= initial_concentration * 0.01


def simulate_reaction():
    """Run the hydrogen peroxide decomposition simulation.

    Args:
        None

    Returns:
        tuple: Contains time step, initial concentration, rate constant, total
        time, final hydrogen peroxide concentration, final oxygen concentration,
        half-life count, and trajectory points. Each trajectory point contains
        time, hydrogen peroxide concentration, oxygen concentration, and decay
        rate.
    """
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
    """Write parameters and simulation results to a text file.

    Args:
        time_step (float): Duration of each simulation step, in seconds.
        initial_concentration (float): Initial hydrogen peroxide concentration,
            in moles per liter.
        rate_constant (float): First-order rate constant, in inverse seconds.
        total_time (float): Total simulated reaction time, in seconds.
        final_concentration (float): Final hydrogen peroxide concentration,
            in moles per liter.
        final_oxygen_concentration (float): Final oxygen concentration,
            in moles per liter.
        half_life_count (int): Number of half-life boundaries crossed.
        filename (str or pathlib.Path): Destination summary file path.

    Returns:
        None
    """
    with open(filename, "w", encoding="utf-8") as summary_file:
        summary_file.write(f"Time step: {time_step} s\n")
        summary_file.write(f"Rate constant: {rate_constant} 1/s\n")
        summary_file.write(f"Initial concentration: {initial_concentration} mol/L\n")
        summary_file.write(f"Total reaction time: {total_time} s\n")
        summary_file.write(f"Final hydrogen peroxide concentration: {final_concentration} mol/L\n")
        summary_file.write(f"Final oxygen concentration: {final_oxygen_concentration} mol/L\n")
        summary_file.write(f"Half-lives passed: {half_life_count}\n")


def write_trajectory(trajectory, filename="trajectory.csv"):
    """Write time-series trajectory data to a CSV file.

    Args:
        trajectory (list): Four-item tuples containing time, hydrogen peroxide
            concentration, oxygen concentration, and decay rate.
        filename (str or pathlib.Path): Destination CSV file path.

    Returns:
        None
    """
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
    """Coordinate simulation and output-file generation.

    Args:
        None

    Returns:
        None
    """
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