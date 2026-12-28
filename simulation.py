"""Motion of Brownian particles, in free space and in the two-chamber box.

A particle with diffusion constant D moves, in a time step dt, by a normally
distributed amount with standard deviation sigma = sqrt(2 D dt) along each axis.
"""

import numpy as np

# Box walls
X_MIN, X_MAX = -2.0, 4.0
Y_MIN, Y_MAX = -2.0, 2.0
BOX = (X_MIN, X_MAX, Y_MIN, Y_MAX)

# Dividing wall at x = WALL_X, open for GATE[0] <= y <= GATE[1]
WALL_X = 1.0
GATE = (-0.2, 0.2)
CLOSED = (np.inf, np.inf)  # a gate that nothing passes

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


def step_with_contacts(positions, sigma, rng, gate=GATE, push=0.0, box=BOX):
    """Return the positions in the box after one random step, and the walls hit.

    push is an extra displacement, such as the swimming of active particles.
    box holds the outer walls, as (x_min, x_max, y_min, y_max).
    Walls hit are given as (n, 2) directions pointing away from the wall: 1 or -1
    along each axis on which the particle was reflected, and 0 elsewhere.
    """
    x_min, x_max, y_min, y_max = box
    x_old, y_old = positions.T
    x, y = (positions + push + rng.normal(scale=sigma, size=positions.shape)).T

    # Reflect particles that hit the dividing wall anywhere but the gate.
    crossed = (x_old < WALL_X) != (x < WALL_X)
    # Height at which each path meets the wall (only meaningful if it crossed).
    dx = np.where(crossed, x - x_old, 1.0)
    y_wall = y_old + (WALL_X - x_old) * (y - y_old) / dx
    in_gate = (y_wall >= gate[0]) & (y_wall <= gate[1])
    blocked = crossed & ~in_gate
    x = np.where(blocked, 2 * WALL_X - x, x)

    away_x = np.where(blocked, np.where(x_old < WALL_X, -1, 1), 0)
    away_x = np.where(x < x_min, 1, np.where(x > x_max, -1, away_x))
    away_y = np.where(y < y_min, 1, np.where(y > y_max, -1, 0))
    positions = np.column_stack((reflect(x, x_min, x_max), reflect(y, y_min, y_max)))
    return positions, np.column_stack((away_x, away_y))


def step(positions, sigma, rng, gate=GATE, push=0.0):
    """Return the (n, 2) particle positions in the box after one random step."""
    return step_with_contacts(positions, sigma, rng, gate, push)[0]


def turn_away(heading, away):
    """Mirror the headings of swimmers that hit a wall, so that they leave it."""
    direction = np.column_stack((np.cos(heading), np.sin(heading)))
    direction = np.where(away != 0, away * np.abs(direction), direction)
    return np.where((away != 0).any(axis=1), np.arctan2(direction[:, 1], direction[:, 0]), heading)


def leave_at(heading, away, angle):
    """Turn swimmers that head into a wall they hit, so that they leave it at this angle.

    The angle, in radians, is measured from the wall: 0 lines them up with it. They keep
    their direction along the wall. In a corner, they are mirrored away from both walls.
    """
    x, y = np.cos(heading), np.sin(heading)
    into = (away[:, 0] * x < 0) | (away[:, 1] * y < 0)
    along, off = np.cos(angle), np.sin(angle)
    new_x = np.where(away[:, 0] != 0, away[:, 0] * off, np.copysign(along, x))
    new_y = np.where(away[:, 1] != 0, away[:, 1] * off, np.copysign(along, y))
    turned = np.where((away != 0).all(axis=1), turn_away(heading, away), np.arctan2(new_y, new_x))
    return np.where(into, turned, heading)


def uniform_right(particles, rng, box=BOX):
    """Return positions spread evenly over the right chamber."""
    _, x_max, y_min, y_max = box
    return rng.uniform((WALL_X, y_min), (x_max, y_max), size=(particles, 2))


def disk_step(positions, sigma, rng, opening, push=0.0):
    """Return the positions in a disk of radius 1 after one step, who left, and who hit the wall.

    The wall has an opening of this angle, centred on the positive x axis. Particles
    that hit the wall elsewhere are mirrored back along the radius.
    """
    move = push + rng.normal(scale=sigma, size=positions.shape)
    new = positions + move
    radius = np.hypot(*new.T)
    out = radius > 1
    left = np.zeros(len(new), dtype=bool)
    if out.any():
        # Find where each path crosses the wall.
        start, d, r = positions[out], move[out], radius[out, None]
        along, length2 = (start * d).sum(axis=1), (d * d).sum(axis=1)
        inside = np.maximum(1 - (start * start).sum(axis=1), 0)
        part = (np.sqrt(along**2 + length2 * inside) - along) / length2
        x, y = (start + part[:, None] * d).T
        left[out] = np.abs(np.arctan2(y, x)) <= opening / 2
        new[out] *= (2 - r) / r
    return new, left, out & ~left


def drift_step(z, velocity, dt, sigma, rng):
    """Return heights after one step of steady fall at a velocity, with a floor at 0."""
    return np.abs(z - velocity * dt + rng.normal(scale=sigma, size=z.shape))


def trap_step(x, rate, dt, sigma, rng):
    """Return positions after one step in a harmonic trap that pulls back at rate * x."""
    return x - rate * x * dt + rng.normal(scale=sigma, size=x.shape)


def exact_trap_step(x, centre, rate, duration, diffusion, rng):
    """Return positions after any time in a harmonic trap that stays the same, without error from finite steps."""
    decay = np.exp(-rate * duration)
    spread = np.sqrt(-np.expm1(-2 * rate * duration) * diffusion / rate)
    return centre + (x - centre) * decay + rng.normal(scale=spread, size=x.shape)


def coupled_trap_step(positions, stiffness, temperatures, diffusion, dt, rng):
    """Return positions after one step in a 2-D harmonic trap in which x and y have their own temperatures.

    The potential is r.K.r / 2 with this 2 x 2 matrix K, in units of the kT at which particles diffuse with this constant.
    The force is taken at the middle of the step, so that finite steps leave the steady spread of the particles exact.
    """
    pull = diffusion * dt / 2 * np.asarray(stiffness)
    noise = rng.normal(size=positions.shape) * np.sqrt(2 * diffusion * dt * np.asarray(temperatures))
    return (positions @ (np.eye(2) - pull).T + noise) @ np.linalg.inv(np.eye(2) + pull).T


def double_well_step(x, barrier, a, diffusion, dt, rng):
    """Return positions after one step in a double well with minima at -a and a.

    The potential is U = barrier * ((x / a)^2 - 1)^2, in units of kT.
    """
    slope = 4 * barrier * x / a**2 * ((x / a) ** 2 - 1)
    return x - diffusion * slope * dt + rng.normal(scale=step_sigma(diffusion, dt), size=x.shape)


def inertial_double_well_step(x, v, barrier, a, friction, thermal_speed, dt, rng):
    """Return positions and velocities after one step of a particle with inertia in the double well.

    Half a push by the force, then a step of Langevin motion without force, then the other half of the push.
    """
    def push(x):
        return -4 * barrier * x / a**2 * ((x / a) ** 2 - 1) * thermal_speed**2 * dt / 2

    x, v = langevin_step(x, v + push(x), friction, thermal_speed, dt, rng)
    return x, v + push(x)


def washboard_step(x, height, tilt, period, diffusion, dt, rng):
    """Return positions after one step in the potential height * cos(2 pi x / period) - tilt * x, in units of kT.

    The force is averaged over the start and a first guess of the end of the step, so errors fall with dt^2.
    """
    wave = 2 * np.pi / period

    def drift(x):
        return diffusion * (tilt + height * wave * np.sin(wave * x)) * dt

    kick = rng.normal(scale=step_sigma(diffusion, dt), size=x.shape)
    first = drift(x)
    return x + (first + drift(x + first + kick)) / 2 + kick


def inertial_washboard_step(x, v, height, tilt, period, friction, thermal_speed, dt, rng):
    """Return positions and velocities after one step of a particle with inertia on the tilted washboard.

    Half a push by the force, then a step of Langevin motion without force, then the other half of the push.
    """
    wave = 2 * np.pi / period

    def push(x):
        return (tilt + height * wave * np.sin(wave * x)) * thermal_speed**2 * dt / 2

    x, v = langevin_step(x, v + push(x), friction, thermal_speed, dt, rng)
    return x, v + push(x)


def swim(heading, speed, turning, dt, rng, circling=0.0):
    """Return the displacement from swimming for one step, and the new headings.

    Headings are angles that diffuse with rotational diffusion constant turning, and
    turn steadily at the rate circling, counterclockwise if it is positive.
    Half of the turn comes before the move and half after it.
    """
    half_turn = np.sqrt(turning * dt)
    steady = circling * dt / 2
    heading = heading + steady + rng.normal(scale=half_turn, size=heading.shape)
    move = speed * dt * np.column_stack((np.cos(heading), np.sin(heading)))
    return move, heading + steady + rng.normal(scale=half_turn, size=heading.shape)


def langevin_step(x, v, friction, thermal_speed, dt, rng):
    """Return positions and velocities after one step of a particle with inertia.

    The particle coasts for half a step, its velocity is damped and kicked, and it
    coasts for the other half. thermal_speed is sqrt(kT / m), along one axis.
    """
    keep = np.exp(-friction * dt)
    x = x + v * dt / 2
    v = keep * v + rng.normal(scale=thermal_speed * np.sqrt(1 - keep**2), size=v.shape)
    return x + v * dt / 2, v
