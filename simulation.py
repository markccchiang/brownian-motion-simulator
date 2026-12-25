"""Motion of Brownian particles, in free space and in the two-chamber box.

A particle with diffusion constant D moves, in a time step dt, by a normally
distributed amount with standard deviation sigma = sqrt(2 D dt) along each axis.
"""

import numpy as np

# Box walls
X_MIN, X_MAX = -2.0, 4.0
Y_MIN, Y_MAX = -2.0, 2.0

# Dividing wall at x = WALL_X, open for GATE[0] <= y <= GATE[1]
WALL_X = 1.0
GATE = (-0.2, 0.2)

START = (2.0, 0.0)

# Each step reflects at most once per wall, so steps must be small
# compared with the size of a chamber.
MAX_SIGMA = 0.3

# With dt = 1 this gives the video script's default step, sigma = 0.1.
DEFAULT_D = 0.005


def step_sigma(diffusion, dt):
    """Return the standard deviation of a step along one axis."""
    return np.sqrt(2 * diffusion * dt)


def step_dt(diffusion, sigma):
    """Return the time step that gives steps of standard deviation sigma."""
    return sigma**2 / (2 * diffusion)


def free_paths(particles, steps, sigma, rng, dimensions=2):
    """Return free paths from the origin, shape (steps + 1, particles, dimensions)."""
    moves = rng.normal(scale=sigma, size=(steps, particles, dimensions))
    return np.concatenate((np.zeros((1, particles, dimensions)), moves.cumsum(axis=0)))


def reflect(values, low, high):
    """Mirror values that lie outside [low, high] back inside."""
    values = np.where(values < low, 2 * low - values, values)
    return np.where(values > high, 2 * high - values, values)


def step(positions, sigma, rng, gate=GATE):
    """Return the (n, 2) particle positions in the box after one random step."""
    x_old, y_old = positions.T
    x, y = (positions + rng.normal(scale=sigma, size=positions.shape)).T

    # Reflect particles that hit the dividing wall anywhere but the gate.
    crossed = (x_old < WALL_X) != (x < WALL_X)
    # Height at which each path meets the wall (only meaningful if it crossed).
    dx = np.where(crossed, x - x_old, 1.0)
    y_wall = y_old + (WALL_X - x_old) * (y - y_old) / dx
    in_gate = (y_wall >= gate[0]) & (y_wall <= gate[1])
    x = np.where(crossed & ~in_gate, 2 * WALL_X - x, x)

    return np.column_stack((reflect(x, X_MIN, X_MAX), reflect(y, Y_MIN, Y_MAX)))


def uniform_right(particles, rng):
    """Return positions spread evenly over the right chamber."""
    return rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(particles, 2))
