"""Command-line options and plot style shared by the cases."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from simulation import DEFAULT_D

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update(
    {
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.titlesize": 11,
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "legend.frameon": False,
        "lines.linewidth": 2,
        "savefig.dpi": 150,
    }
)


def positive(kind):
    """Return an argparse type for positive numbers of the given kind."""

    def convert(text):
        value = kind(text)
        if not 0 < value < float("inf"):
            raise argparse.ArgumentTypeError("must be above 0")
        return value

    return convert


def make_parser(description, particles):
    """Return a parser with the options that every case has."""
    parser = argparse.ArgumentParser(
        description=description, formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("-n", "--particles", type=positive(int), default=particles, help="number of particles")
    parser.add_argument("-D", "--diffusion", type=positive(float), default=DEFAULT_D, help="diffusion constant")
    parser.add_argument("--seed", type=int, default=1, help="random seed")
    parser.add_argument("--output-dir", type=Path, default=Path("results"), help="folder for the plot and CSV files")
    return parser


def save_figure(fig, path):
    """Save and close a figure."""
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved {path}")
