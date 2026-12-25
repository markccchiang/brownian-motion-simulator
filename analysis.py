"""Measurements, error bars and textbook formulas for the case studies."""

import csv
from math import erf

import numpy as np


# --- Statistics ---


def mean_and_error(values, axis=0):
    """Return the mean of independent values and its standard error."""
    values = np.asarray(values, dtype=float)
    return values.mean(axis), values.std(axis, ddof=1) / np.sqrt(values.shape[axis])


def slope_through_origin(t, values):
    """Return the least-squares slope of values = slope * t, along the first axis."""
    return np.tensordot(t, values, axes=1) / np.dot(t, t)


# --- Textbook formulas ---


def free_msd(t, diffusion, dimensions=2):
    """Mean squared displacement of a free particle."""
    return 2 * dimensions * diffusion * t


def gaussian(x, variance):
    """Normal density with zero mean."""
    return np.exp(-(x**2) / (2 * variance)) / np.sqrt(2 * np.pi * variance)


def survival(t, x0, diffusion):
    """Chance that a 1-D particle from x0 has not yet reached an absorber at 0."""
    return np.array([erf(x0 / np.sqrt(4 * diffusion * ti)) if ti > 0 else 1.0 for ti in t])


def escape_time(width, length, height, diffusion):
    """Mean time to leave a length x height chamber through a gate in one side.

    The gate is centred on a side of the given height, and particles start evenly
    spread. For a small gate this is the narrow-escape law, growing as ln(1/width).
    For a fully open side it is the 1-D result length**2 / (3 D). It leaves out
    terms of order exp(-4 pi length / height), which are tiny for this box.
    """
    mouth = np.log(1 / np.sin(np.pi * width / (2 * height))) / np.pi
    return length * height / diffusion * (length / (3 * height) + mouth)


# --- Output ---


def write_csv(path, parameters, columns):
    """Write columns (name -> values), after the parameters as '# name: value' lines."""
    with open(path, "w", newline="") as file:
        for name, value in parameters.items():
            file.write(f"# {name}: {value}\n")
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        for row in zip(*columns.values(), strict=True):
            writer.writerow([f"{value:.6g}" for value in row])
