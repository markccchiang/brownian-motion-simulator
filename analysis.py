"""Measurements, error bars and textbook formulas for the case studies."""

import csv
from math import erf, erfc, lgamma

import numpy as np


# --- Statistics ---


def mean_and_error(values, axis=0):
    """Return the mean of independent values and its standard error."""
    values = np.asarray(values, dtype=float)
    return values.mean(axis), values.std(axis, ddof=1) / np.sqrt(values.shape[axis])


def slope_through_origin(t, values):
    """Return the least-squares slope of values = slope * t, along the first axis."""
    return np.tensordot(t, values, axes=1) / np.dot(t, t)


def binned_density(positions, edges):
    """Return the density of positions in each bin and its standard error."""
    counts, _ = np.histogram(positions, edges)
    fraction = counts / len(positions)
    error = np.sqrt(fraction * (1 - fraction) / len(positions))
    return fraction / np.diff(edges), error / np.diff(edges)


def bin_average(density, edges, points=50):
    """Return the average of a density function over each bin."""
    offsets = (np.arange(points) + 0.5) / points
    x = edges[:-1, None] + np.diff(edges)[:, None] * offsets
    return density(x.ravel()).reshape(x.shape).mean(axis=1)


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


def zero_step(sizes, values, errors, shape=lambda size: size):
    """Return the value at step size 0, its error, the slope and chi squared, from a weighted fit of value + slope * shape(size)."""
    sizes, values, errors = (np.asarray(a, dtype=float) for a in (sizes, values, errors))
    design = np.column_stack((np.ones(len(sizes)), shape(sizes))) / errors[:, None]
    covariance = np.linalg.inv(design.T @ design)
    value, slope = covariance @ design.T @ (values / errors)
    misfit = (values - value - slope * shape(sizes)) / errors
    return value, np.sqrt(covariance[0, 0]), slope, (misfit**2).sum()


def bouncing_escape_time(width, area, speed):
    """Mean time for swimmers that bounce off the walls to reach a gate, without diffusion.

    Holds when they are spread evenly in place and heading: a share
    speed * width / (pi * area) of them then reaches the gate per unit time.
    """
    return np.pi * area / (speed * width)


def disk_escape_time(opening, diffusion, start=None):
    """Mean time to diffuse out of a disk of radius 1 through an opening of this angle.

    For particles spread evenly over the disk, or that all start at the centre.
    """
    constant = 1 / 4 if start == "centre" else 1 / 8
    return (constant - np.log(np.sin(opening / 4))) / diffusion


def slow_disk_escape_time(opening, speed, turning, lag=True):
    """Mean time to swim out of a disk of radius 1 from its centre, for slow turners that push.

    The swimmer reaches the wall, then slides to where its heading points, until that
    turns to the opening. Without lag this is equation 7 of Debnath and others (2021).

    With lag, it allows for the time a swimmer takes to slide after its heading. The
    sliding is then like the motion of a particle with inertia, which on average passes
    an absorbing point by the Milne length, -zeta(1/2) = 1.4603 times its stopping length.
    """
    arc = 2 * np.pi - opening
    extra = 1.4603 * np.sqrt(turning / speed) if lag else 0.0
    at_wall = (arc**2 / 6 + extra * arc + extra**2) / (2 * turning)
    return 1 / speed + arc / (2 * np.pi) * at_wall


def aligned_disk_escape_time(opening, speed):
    """Mean time to swim out of a disk of radius 1 from its centre, lined up with the wall.

    For swimmers that never turn on their own. From Angelani (2024), figure 4.
    """
    return (1 + (2 * np.pi - opening) ** 2 / (4 * np.pi)) / speed


def touch_chance(flat, width, index):
    """Return the chance that a swimmer sliding along a flat wall touches it again within the exit.

    The swimmer starts on the wall, lined up with it, at one end. The exit is in the
    middle. index is 1/2 if it leaves the wall by diffusion, and 1/4 if its heading
    diffuses (the last touch before a time t is at t * z, with z from a beta distribution).
    """
    start = (flat - width) / (flat + width)
    # The density z^(index - 1) (1 - z)^(-index) is singular at both ends. A new variable for
    # each end removes that: z^index up to the middle, and (1 - z)^(1 - index) beyond it.
    middle = max(start, 0.5)
    total = 0.0
    for low, high, power in ((start, middle, index), (0.0, 1 - middle, 1 - index)):
        s = np.linspace(low**power, high**power, 2001)
        x = ((s[1:] + s[:-1]) / 2) ** (1 / power)
        total += ((1 - x) ** -power).sum() * (s[1] - s[0]) / power
    return np.sin(np.pi * index) / np.pi * total


def box_density(x, t, x0, low, high, diffusion, terms=200):
    """Density at time t of particles from x0, between reflecting walls."""
    length = high - low
    n = np.arange(1, terms + 1)[:, None]
    k = n * np.pi / length
    decay = np.exp(-(k**2) * diffusion * t)
    series = np.cos(k * (x - low)) * np.cos(k * (x0 - low)) * decay
    return (1 + 2 * series.sum(axis=0)) / length


def falling_density(z, t, z0, velocity, diffusion):
    """Density at time t of particles that start at z0 and drift down to a floor at 0."""
    spread = 4 * diffusion * t
    direct = np.exp(-((z - z0 + velocity * t) ** 2) / spread)
    # Combined exponent, so that neither factor overflows alone.
    image = np.exp(velocity * z0 / diffusion - (z + z0 + velocity * t) ** 2 / spread)
    tail = np.array([erfc(a) for a in (z + z0 - velocity * t) / np.sqrt(spread)])
    pile = velocity / (2 * diffusion) * np.exp(-velocity * z / diffusion) * tail
    return (direct + image) / np.sqrt(np.pi * spread) + pile


def trap_variance(t, rate, diffusion):
    """Variance at time t of particles that start at one point in a harmonic trap."""
    return diffusion / rate * (1 - np.exp(-2 * rate * t))


def langevin_msd(t, friction, diffusion, dimensions=2):
    """Mean squared displacement of a free particle with inertia."""
    return 2 * dimensions * diffusion * (t - (1 - np.exp(-friction * t)) / friction)


def active_msd(t, speed, turning, diffusion):
    """Mean squared displacement of a free self-propelled particle in 2-D."""
    swimming = 2 * speed**2 / turning * (t - (1 - np.exp(-turning * t)) / turning)
    return 4 * diffusion * t + swimming


def active_diffusion(speed, turning, diffusion):
    """Long-time diffusion constant of a self-propelled particle in 2-D."""
    return diffusion + speed**2 / (2 * turning)


def circling_msd(t, speed, turning, circling, diffusion):
    """Mean squared displacement of a free swimmer that also turns steadily (van Teeffelen and Loewen, 2008)."""
    a, w = turning, circling
    fading = np.exp(-a * t) * ((a**2 - w**2) * np.cos(w * t) - 2 * a * w * np.sin(w * t))
    return 4 * diffusion * t + 2 * speed**2 / (a**2 + w**2) ** 2 * (w**2 - a**2 + a * (a**2 + w**2) * t + fading)


def circling_diffusion(speed, turning, circling, diffusion):
    """Long-time diffusion constant of a swimmer that also turns steadily."""
    return diffusion + speed**2 * turning / (2 * (turning**2 + circling**2))


def circling_disk_escape_time(opening, circling):
    """Mean escape time of a circling swimmer without noise that pushes on the wall of a disk.

    The disk has radius 1, the swimmer has speed 1 and starts at the centre. circling must
    be below 1, or the swimmer leaves the wall. It slides around the wall, and its angle from the
    wall's normal settles to arcsin(circling), which is taken to happen before it leaves.
    """
    first = np.arcsin(circling / 2)  # angle from the normal when it reaches the wall
    missed = 1 - opening / (2 * np.pi)
    return (2 * first + missed * (np.pi - opening / 2 + np.arcsin(circling) - first)) / circling


def full_exit_escape_time(coverage, area, width):
    """Mean escape time, times the speed, if swimmers leave through a full exit at their own speed.

    coverage is the share of the chamber's area that they cover. In the exit they are packed
    as closely as disks can be.
    """
    return coverage * area / (np.pi / np.sqrt(12) * width)


def single_file_law(t, density, diffusion):
    """Long-time mean squared displacement of points on a line that cannot pass each other (Harris, 1965)."""
    return 2 / density * np.sqrt(diffusion * t / np.pi)


def single_file_msd(t, density, diffusion, points=1201):
    """Mean squared displacement at any time of points on a line that cannot pass each other, placed at random.

    Colliding particles that swap names move freely. A marked one that starts at 0 is beyond y if more of the left ones
    are beyond y than of the right ones are below it, counting itself. The numbers of both have Poisson distributions.
    """
    spread = np.sqrt(2 * diffusion * t)
    y = np.linspace(0, 9 * min(spread, np.sqrt(single_file_law(t, density, diffusion))), points)
    beyond = np.array([erfc(value / np.sqrt(2)) / 2 for value in y / spread])
    left = density * spread * (gaussian(y / spread, 1.0) - y / spread * beyond)  # mean number from the left that is beyond y
    right = left + density * y  # mean number from the right that is below y
    n = np.arange(int(right.max() + 12 * np.sqrt(right.max() + 1) + 30))
    log_factorial = np.array([lgamma(k + 1) for k in n])
    p_left, p_right = (np.exp(n * np.log(np.maximum(m, 1e-300))[:, None] - m[:, None] - log_factorial) for m in (left, right))
    at_most = np.cumsum(p_right, axis=1)
    as_many, more = (p_left * at_most).sum(axis=1), (p_left[:, 1:] * at_most[:, :-1]).sum(axis=1)
    return 4 * np.trapezoid(y * (beyond * as_many + (1 - beyond) * more), y)


def hard_disk_pressure(coverage):
    """Pressure of hard disks relative to an ideal gas of the same density (Henderson, 1975)."""
    return (1 + coverage**2 / 8) / (1 - coverage) ** 2


def resetting_passage_time(rate, distance, diffusion):
    """Mean time to reach a point on a line for a particle sent back to its start at this rate (Evans and Majumdar, 2011)."""
    return np.expm1(np.sqrt(rate / diffusion) * distance) / rate


def returning_passage_time(rate, distance, diffusion, return_speed):
    """The same if the way back takes time, at a steady speed (Pal, Kusmierz and Reuveni, 2020)."""
    return resetting_passage_time(rate, distance, diffusion) + returning_distance(rate, distance, diffusion) / return_speed


def returning_distance(rate, distance, diffusion):
    """Mean total length of the ways back in this search."""
    z = np.sqrt(rate / diffusion) * distance
    return distance * (2 * np.sinh(z) / z - 1)


def fastest_resetting(work):
    """Return the shortest mean search time for this much work, in units of distance^2 / D and kT, and the rate for it, times distance^2 / D.

    A steady force drags the particle back (Pal, Pal, Park and Lee, 2023).
    """
    z = np.linspace(0.02, 1.6, 20001)  # the best rate never exceeds that for free resets
    time = np.expm1(z) / z**2 + returning_distance(z**2, 1.0, 1.0) ** 2 / work
    return time.min(), z[time.argmin()] ** 2


def least_reset_work(spread, known=False):
    """Least work, in units of kT, to bring a particle back into a normal density, after spreading freely for a random time.

    The spread of this density is in units of sqrt(D / rate). If known, the time since the last reset can be used.
    """
    if known:
        t = (np.arange(200000) + 0.5) / 200000
        return np.mean(np.log1p(-2 * np.log(t) / spread**2)) / 2
    # Before the reset, the density is the exponential one of resetting, blurred by the spread.
    step = min(spread / 20, 0.01)
    reach = np.ceil(20 / step) * step
    x = np.arange(-reach, reach + step / 2, step)
    near = np.arange(-np.ceil(8 * spread / step), np.ceil(8 * spread / step) + 1) * step
    blur = np.exp(-(near**2) / (2 * spread**2))
    density = np.convolve(resetting_density(x, 1.0, 1.0), blur / blur.sum(), mode="same")
    return density_entropy(density / (density.sum() * step), step) - spread_entropy(spread**2)


def timed_reset_work(spread, duration):
    """Least mean work, in units of kT, for such a reset within a duration x rate, if the time since the last reset is known."""
    t = (np.arange(200000) + 0.5) / 200000
    width = np.sqrt(spread**2 - 2 * np.log(t))
    return least_reset_work(spread, known=True) + np.mean((width - spread) ** 2) / duration


def resetting_density(x, rate, diffusion):
    """Steady density of a free particle on a line that is sent back to x = 0 at this rate."""
    scale = np.sqrt(rate / diffusion)
    return scale / 2 * np.exp(-scale * np.abs(x))


def predicted_resetting_time(times, rate):
    """Return the mean time with resetting at this rate, and its standard error, from times without resetting."""
    in_time, error = mean_and_error(np.exp(-rate * np.asarray(times)))
    return (1 - in_time) / (rate * in_time), error / (rate * in_time**2)


def predicted_returning_time(in_time, distance, rate, return_speed):
    """Return the mean time with resetting and a way back at this speed, and its standard error.

    From runs without resetting: for each particle, in_time is exp(-rate t) for its time t, and distance is
    its distance from the start, averaged over the moment of a first reset and counted as 0 if t comes first.
    """
    spent = (1 - np.asarray(in_time)) / rate + np.asarray(distance) / return_speed
    ratio = spent.mean() / np.mean(in_time)
    return ratio, mean_and_error(spent - ratio * in_time)[1] / np.mean(in_time)


def dragging_work(distance, duration, rate, diffusion):
    """Mean work, in units of kT, to drag a harmonic trap at a steady speed. The variance is twice this (Mazonka and Jarzynski, 1999)."""
    t = rate * duration
    lag = 0.5 - t / 6 if t < 1e-4 else (t + np.expm1(-t)) / t**2
    return rate * distance**2 / diffusion * lag


def stiffening_work(ratio, duration, rate, points=20001):
    """Mean work, in units of kT, to raise the stiffness of a harmonic trap steadily by this ratio.

    The variance V of the position, over its first value, follows dV/ds = 2 rate duration (1 - K V), with
    the stiffness K over its first value, and s from 0 to 1. The work is the integral of V dK / 2.
    """
    s, step = np.linspace(0, 1, points, retstep=True)
    stiffness = 1 + (ratio - 1) * s
    # Between points the stiffness is nearly constant, and the solution is known.
    middle = (stiffness[1:] + stiffness[:-1]) / 2
    decay = np.exp(-2 * rate * duration * middle * step)
    variance = np.ones(points)
    for i in range(points - 1):
        variance[i + 1] = 1 / middle[i] + (variance[i] - 1 / middle[i]) * decay[i]
    return (ratio - 1) / 2 * np.trapezoid(variance, s)


def free_energy_estimate(work):
    """Return the free-energy difference from work values by Jarzynski's equality, and its standard error, in units of kT.

    The error is too small if the few lowest values dominate the average.
    """
    work = np.asarray(work, dtype=float)
    lowest = work.min()
    mean, error = mean_and_error(np.exp(lowest - work))
    return lowest - np.log(mean), error / mean


def washboard_motion(height, tilt, period, diffusion, points=2000):
    """Drift speed and long-time diffusion constant in the potential height * cos(2 pi x / period) - tilt * x, in units of kT.

    These are the exact formulas of Reimann and others (2001), for any tilt except 0.
    """
    potential = height * np.cos(2 * np.pi * np.arange(points) / points)
    step = period / points
    # Weights that integrate exp(-tilt y) without error if the rest is constant over a step. The sum runs over
    # one period of y, whose two ends have the same potential.
    weight = np.exp(-tilt * step * np.arange(points)) * -np.expm1(-tilt * step) / tilt
    x, y = np.arange(points)[:, None], np.arange(points)
    before, after = (potential[(x + sign * y) % points] + potential[(x + sign * (y + 1)) % points] for sign in (-1, 1))
    plus = np.exp(potential[:, None] - before / 2) @ weight
    minus = np.exp(after / 2 - potential[:, None]) @ weight
    speed = -np.expm1(-tilt * period) * diffusion / plus.mean()
    return speed, diffusion * (plus**2 * minus).mean() / plus.mean() ** 3


def washboard_density(height, tilt, period, points=2000):
    """Steady density in one period of the potential height * cos(2 pi x / period) - tilt * x, in units of kT, at evenly spaced positions from 0."""
    x = np.arange(points) * period / points
    potential = height * np.cos(2 * np.pi * x / period)
    # exp(-U(x)) times the integral of exp(U) over the period after x
    ahead = np.arange(points)[:, None] + np.arange(points)
    density = np.exp(-potential) * (np.exp(potential[ahead % points] - tilt * x)).sum(axis=1)
    return x, density / (density.mean() * period)


def hopping_cost(energy):
    """Cost of precision of a particle that hops between places at random times, over its least value.

    The energy, in kT, is what each hop forwards releases. Hops back are exp(energy) times rarer.
    """
    return energy / 2 / np.tanh(energy / 2)


def coasting_cost(t, friction):
    """Cost of precision after a time t for a particle with inertia that is pulled steadily, over the least value without inertia."""
    return 1 + np.expm1(-friction * t) / (friction * t)


def trap_matrix(soft, stiff, angle):
    """Stiffness matrix of a 2-D harmonic trap whose soft axis makes this angle with the x axis."""
    c, s = np.cos(angle), np.sin(angle)
    turn = np.array([[c, -s], [s, c]])
    return turn @ np.diag([soft, stiff]) @ turn.T


def gyrator_covariance(stiffness, temperatures):
    """Steady covariance of the position in a 2-D harmonic trap in which x and y have their own temperatures."""
    (a, c), (_, b) = stiffness
    first, second = temperatures
    both = -c * (b * first + a * second) / ((a + b) * (a * b - c**2))
    return np.array([[(first - c * both) / a, both], [both, (second - c * both) / b]])


def gyrator_motion(stiffness, temperatures, diffusion):
    """Return the area that a particle sweeps out per unit of time on average, counterclockwise, how fast the variance
    of that area grows after a long time, and the entropy produced per unit of time in units of k.

    The mean is that of Filliger and Reimann (2007).
    """
    (a, c), (_, b) = stiffness
    first, second = temperatures
    mean = diffusion * c * (second - first) / (a + b)
    entropy = mean * c * (1 / first - 1 / second)
    return mean, 2 * diffusion * first * second / (a + b) + 2 * mean**2 / (diffusion * (a + b)), entropy


def filmed_area(stiffness, temperatures, diffusion, interval):
    """Mean area per unit of time between straight lines that join the positions seen at this interval."""
    rates, axes = np.linalg.eigh(diffusion * np.asarray(stiffness))
    later = axes @ np.diag(np.exp(-rates * interval)) @ axes.T @ gyrator_covariance(stiffness, temperatures)
    return (later[1, 0] - later[0, 1]) / (2 * interval)


def spread_entropy(variance):
    """Entropy, in natural units, of a normal distribution along one axis."""
    return np.log(2 * np.pi * np.e * variance) / 2


def density_entropy(density, width):
    """Entropy, in natural units, of a density given at the middle of bins of this width."""
    density = np.asarray(density)
    filled = density[density > 0]
    return -(filled * np.log(filled)).sum() * width


def sampled_entropy(values, edges):
    """Estimate the entropy of a density from samples, with equal bins, and return it with its standard error.

    The entropy of a histogram is too small by about (filled bins - 1) / (2 samples), which is added.
    """
    counts = np.histogram(values, edges)[0]
    counts = counts[counts > 0]
    share = counts / counts.sum()
    surprise = -np.log(share / (edges[1] - edges[0]))
    mean = (share * surprise).sum()
    error = np.sqrt((share * (surprise - mean) ** 2).sum() / counts.sum())
    return mean + (len(counts) - 1) / (2 * counts.sum()), error


def swimming_work(displacement, swum, dt, diffusion):
    """Work of the swimming force in one step, in units of kT, from the displacement and the part of it that swimming alone would give.

    The force is the speed divided by D, along the heading. Pushing against a wall that does not give way costs no work.
    """
    return (displacement * swum).sum(axis=1) / (diffusion * dt)


def turning_work(distance, run_length, circle):
    """Mean work, in units of kT, of the torque that keeps a swimmer turning over this distance, for a speed / rotational diffusion of run_length."""
    return distance * run_length / circle**2


def wall_slide(circle, run_length=np.inf, landing=0.0):
    """Mean distance that a swimmer slides along a flat wall it pushes on, until its heading is parallel to the wall.

    It swims in circles of this radius. landing is the angle between its heading and the straight way into the wall,
    in radians, negative if it first slides backwards. The heading also turns at random, with this run length.
    """
    lag = circle / run_length
    return circle * (np.cos(landing) - lag * (1 - np.sin(landing))) / (1 + lag**2)


def sorted_bits(kept, other):
    """Bits per swimmer learned about its kind, for an even mixture, from where it ends up.

    kept and other are the shares of each kind in its own box and in the box of the other kind. The rest is mixed evenly.
    """
    kept, other = np.asarray(kept, dtype=float), np.asarray(other, dtype=float)
    found = kept + other
    bits = found
    for share in (kept, other):
        with np.errstate(divide="ignore", invalid="ignore"):
            bits = bits + np.where(share > 0, share * np.log2(share / found), 0.0)
    return bits


def measured_width(error):
    """Standard deviation of a position that is known from one measurement, in units of its spread in the trap, as is the error."""
    return error / np.sqrt(1 + error**2)


def measured_information(error):
    """Mean information, in natural units, from measuring a position in a harmonic trap with this normally distributed error."""
    return -np.log(measured_width(error))


def best_final_width(error, duration):
    """Width at the end of the feedback that gains most within this duration, in relaxation times, from the results of Abreu and Seifert (2011)."""
    width = measured_width(error)
    return (width + np.sqrt(width**2 + duration * (duration + 2))) / (duration + 2)


def feedback_gain(error, duration, final=None):
    """Mean work gained, in units of kT, by the best feedback after a measurement in a harmonic trap, whose centre may stay where it ends.

    The best feedback holds the mean still and changes the width at a steady rate, up to the best final width or the one given.
    """
    width = measured_width(error)
    final = best_final_width(error, duration) if final is None else final
    waste = np.where(np.asarray(duration) > 0, (final - width) ** 2 / np.maximum(duration, 1e-300), 0.0)
    return (1 - final**2) / 2 + np.log(final / width) - waste


def best_cycle(error):
    """Return the duration of the most powerful cycle that ends in equilibrium, in relaxation times, and its power, in kT per relaxation time.

    It turns half of the information into work, and cycles of half this duration gain nothing.
    """
    duration = 2 * (1 - measured_width(error)) ** 2 / measured_information(error)
    return duration, measured_information(error) / 2 / duration


def bit_information(error):
    """Information, in natural units, from asking in which of two equal wells a particle is, if the answer is wrong with this chance."""
    error = np.asarray(error, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        left = np.where(error > 0, error * np.log(error), 0.0) + np.where(error < 1, (1 - error) * np.log(1 - error), 0.0)
    return np.log(2) + left


def transport_cost(start, end, x):
    """Return the mean square distance of the shortest way to turn one density into another, both given at evenly spaced x.

    In one dimension the shortest way keeps the order of the particles.
    """
    chance = (np.arange(20000) + 0.5) / 20000
    places = []
    for density in (start, end):
        total = np.concatenate(([0], np.cumsum((density[1:] + density[:-1]) / 2)))
        places.append(np.interp(chance, total / total[-1], x))
    return np.mean((places[1] - places[0]) ** 2)


def double_well_potential(x, barrier, a):
    """Double-well potential in units of kT, zero at the minima -a and a."""
    return barrier * ((x / a) ** 2 - 1) ** 2


def kramers_time(barrier, a, diffusion):
    """Mean time to cross between wells from Kramers' formula, for high barriers.

    The rate is sqrt(U''(well) |U''(top)|) exp(-barrier) D / (2 pi), with U in
    units of kT, U''(well) = 8 barrier / a^2 and U''(top) = -4 barrier / a^2.
    """
    return np.pi * a**2 / (2 * np.sqrt(2) * barrier * diffusion) * np.exp(barrier)


def crossing_time(barrier, a, diffusion, points=20001):
    """Exact mean time to first reach a from -a in the double well, for any barrier.

    This is the double integral of exp(U(y) - U(z)) / D over -a < y < a and z < y.
    """
    # Few particles climb the outer wall beyond this point.
    low = -a * np.sqrt(1 + np.sqrt(40 / barrier))
    z = np.linspace(low, a, points)
    u = double_well_potential(z, barrier, a)
    weight = np.exp(-u)
    dz = z[1] - z[0]
    below = np.concatenate(([0], np.cumsum((weight[1:] + weight[:-1]) / 2) * dz))
    outer = np.linspace(-a, a, points)
    inner = np.exp(double_well_potential(outer, barrier, a)) * np.interp(outer, z, below)
    return np.trapezoid(inner, outer) / diffusion


def spatial_factor(friction):
    """Kramers' factor for recrossing at the barrier top, for medium to high friction (in units of the well's frequency)."""
    top = np.sqrt(0.5)  # frequency at the top of the double well
    return np.sqrt(1 + (friction / (2 * top)) ** 2) - friction / (2 * top)


def energy_loss(barrier, friction):
    """Energy in kT lost to friction on one swing through a well from the barrier top (friction in units of the well's frequency)."""
    return 8 / 3 * np.sqrt(barrier) * np.sqrt(8 * barrier) * friction


def turnover_factor(barrier, friction):
    """Crossing rate over that of transition-state theory at any friction (Mel'nikov and Meshkov, 1986), for high barriers."""
    s = np.linspace(-200, 200, 400001)
    q = s**2 + 0.25

    def supply(loss):
        return np.exp(np.trapezoid(np.log(-np.expm1(-loss * q)) / q, s) / (2 * np.pi))

    loss = energy_loss(barrier, friction)
    return spatial_factor(friction) * supply(loss) ** 2 / supply(2 * loss)


def inertial_crossing_factor(barrier, friction, positions=80, speeds=500, width=0.3):
    """Crossing rate over that of transition-state theory for any barrier, from the equation for the density of x and v.

    The slowest decay of the density is that of the difference between the wells, at twice the crossing rate. The
    density is written as a sum of oscillator functions in x (positions of them, of this width) and in v (speeds).
    Neighbouring functions in v are coupled, which gives a chain of small matrices. Units: well at x = 1, frequency 1.
    """
    size = 2 * positions + 8
    up = np.diag(np.sqrt(np.arange(1, size) / 2), 1)
    x = width * (up + up.T)
    slope, force = (up - up.T) / width, 2 * barrier * (x @ x @ x - x)
    thermal_speed = 1 / np.sqrt(8 * barrier)
    # The difference between the wells changes sign if x and v do, which leaves every other function.
    sets = np.arange(1, 2 * positions, 2), np.arange(0, 2 * positions, 2)
    lower = [None] + [-np.sqrt(m) * thermal_speed * (slope + force)[np.ix_(sets[m % 2], sets[(m - 1) % 2])] for m in range(1, speeds)]
    upper = [-np.sqrt(m + 1) * thermal_speed * (slope - force)[np.ix_(sets[m % 2], sets[(m + 1) % 2])] for m in range(speeds - 1)]
    inverse = [None] * speeds
    carried = 0.0
    for m in range(speeds - 1, -1, -1):
        inverse[m] = np.linalg.inv(-friction * m * np.eye(positions) - carried)
        if m:
            carried = upper[m - 1] @ inverse[m] @ lower[m]
    # Applying the inverse again and again leaves the slowest decay.
    c = np.zeros((speeds, positions))
    c[0] = 1
    decay = 0.0
    for _ in range(200):
        c /= np.sqrt((c**2).sum())
        right = c.copy()
        for m in range(speeds - 1, 0, -1):
            right[m - 1] -= upper[m - 1] @ (inverse[m] @ right[m])
        new = np.empty_like(c)
        new[0] = inverse[0] @ right[0]
        for m in range(1, speeds):
            new[m] = inverse[m] @ (right[m] - lower[m] @ new[m - 1])
        last, decay = decay, -(c * new).sum() / (new**2).sum()
        c = new
        if abs(decay - last) < 1e-10 * decay:
            break
    return decay / 2 * 2 * np.pi * np.exp(barrier)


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
