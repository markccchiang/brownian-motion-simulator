#!/usr/bin/env python3
"""Simulate 2-D Brownian motion in a box with two chambers joined by a small gate.

All particles start at one point in the right-hand chamber and diffuse, passing
into the left-hand chamber only through the gate. The result is saved as a video.
"""

import argparse
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import imageio_ffmpeg
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter

# Box walls
X_MIN, X_MAX = -2.0, 4.0
Y_MIN, Y_MAX = -2.0, 2.0

# Dividing wall at x = WALL_X, open for GATE_Y_MIN <= y <= GATE_Y_MAX
WALL_X = 1.0
GATE_Y_MIN, GATE_Y_MAX = -0.2, 0.2

START = (2.0, 0.0)

# Each step reflects at most once per wall, so steps must be small
# compared with the size of a chamber.
MAX_SIGMA = 0.3


def reflect(values, low, high):
    """Mirror values that lie outside [low, high] back inside."""
    values = np.where(values < low, 2 * low - values, values)
    return np.where(values > high, 2 * high - values, values)


def step(positions, sigma, rng):
    """Return the (n, 2) particle positions after one random step."""
    x_old, y_old = positions.T
    x, y = (positions + rng.normal(scale=sigma, size=positions.shape)).T

    # Reflect particles that hit the dividing wall anywhere but the gate.
    crossed = (x_old < WALL_X) != (x < WALL_X)
    # Height at which each path meets the wall (only meaningful if it crossed).
    dx = np.where(crossed, x - x_old, 1.0)
    y_wall = y_old + (WALL_X - x_old) * (y - y_old) / dx
    in_gate = (y_wall >= GATE_Y_MIN) & (y_wall <= GATE_Y_MAX)
    x = np.where(crossed & ~in_gate, 2 * WALL_X - x, x)

    return np.column_stack((reflect(x, X_MIN, X_MAX), reflect(y, Y_MIN, Y_MAX)))


def draw_box(ax):
    """Draw the box and the dividing wall."""
    ax.set(
        xlim=(-4, 6),
        ylim=(-4, 4),
        xlabel="x",
        ylabel="y",
        title="2-D Brownian motion in a box with two chambers",
    )
    ax.plot(
        [X_MIN, X_MAX, X_MAX, X_MIN, X_MIN],
        [Y_MIN, Y_MIN, Y_MAX, Y_MAX, Y_MIN],
        color="C0",
        linewidth=2,
    )
    ax.plot([WALL_X, WALL_X], [Y_MIN, GATE_Y_MIN], color="C0", linewidth=2)
    ax.plot([WALL_X, WALL_X], [GATE_Y_MAX, Y_MAX], color="C0", linewidth=2)


def simulate(output, particles, steps, sigma, fps, seed=None):
    """Run the simulation, save it to output, and return the final positions."""
    # Use the system ffmpeg if there is one, otherwise the bundled binary.
    plt.rcParams["animation.ffmpeg_path"] = (
        shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()
    )

    rng = np.random.default_rng(seed)
    positions = np.tile(START, (particles, 1))

    fig, ax = plt.subplots()
    draw_box(ax)
    (points,) = ax.plot(*positions.T, "ro", markeredgecolor="none")

    writer = FFMpegWriter(fps=fps, metadata={"title": "2-D Brownian motion"})
    with writer.saving(fig, str(output), dpi=100):
        writer.grab_frame()
        for _ in range(steps):
            positions = step(positions, sigma, rng)
            points.set_data(*positions.T)
            writer.grab_frame()
    plt.close(fig)
    return positions


def positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def step_size(text):
    value = float(text)
    if not 0 < value <= MAX_SIGMA:
        raise argparse.ArgumentTypeError(f"must be above 0 and at most {MAX_SIGMA}")
    return value


def parse_args():
    parser = argparse.ArgumentParser(
        description="Simulate 2-D Brownian motion in a box with two chambers.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-o", "--output", type=Path, default="brownian-2d-1.mp4", help="output video")
    parser.add_argument("-n", "--particles", type=positive_int, default=500, help="number of particles")
    parser.add_argument("-s", "--steps", type=positive_int, default=100, help="number of time steps")
    parser.add_argument("--sigma", type=step_size, default=0.1, help="standard deviation of a step in x and y")
    parser.add_argument("--fps", type=positive_int, default=15, help="frames per second")
    parser.add_argument("--seed", type=int, help="random seed, for repeatable runs")
    return parser.parse_args()


def main():
    args = parse_args()
    positions = simulate(**vars(args))
    left = np.count_nonzero(positions[:, 0] < WALL_X)
    print(f"Saved {args.output}: {left} of {args.particles} particles ended in the left chamber")


if __name__ == "__main__":
    main()
