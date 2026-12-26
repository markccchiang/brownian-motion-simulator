# Model and notation

## Brownian motion

A small particle in a fluid is kicked at random by the molecules around it. When friction is strong,
its inertia can be ignored, and its position $\mathbf r$ follows the overdamped Langevin equation

$$
\dot{\mathbf r} = \frac{\mathbf F(\mathbf r)}{\gamma} + \sqrt{2D}\,\boldsymbol\xi(t),
$$ (eq-overdamped)

where $\mathbf F$ is a force, $\gamma$ the friction coefficient and $D$ the diffusion constant.
Each component of the noise $\boldsymbol\xi$ is independent, with

$$
\langle \xi_i(t)\rangle = 0, \qquad \langle \xi_i(t)\,\xi_j(t')\rangle = \delta_{ij}\,\delta(t-t').
$$

The Einstein relation ties the size of the kicks to the friction and the temperature:

$$
D = \frac{kT}{\gamma}.
$$ (eq-einstein)

## The density

Instead of one path, we can follow the probability density $p(\mathbf r,t)$ of finding the particle at
$\mathbf r$. It obeys the Smoluchowski equation (a Fokker–Planck equation):

$$
\frac{\partial p}{\partial t} = -\nabla\cdot\mathbf J, \qquad
\mathbf J = \frac{\mathbf F}{\gamma}\,p - D\nabla p .
$$ (eq-smoluchowski)

$\mathbf J$ is the flux: a drift with the force, and a spread from high to low density. Two kinds of
boundary appear in the studies:

- **Reflecting wall:** nothing passes, so $\mathbf n\cdot\mathbf J = 0$, with $\mathbf n$ normal to the wall.
- **Absorbing boundary:** particles are removed on contact, so $p = 0$.

## Mean escape times

Let $T(\mathbf r)$ be the mean time to reach an absorbing boundary from $\mathbf r$. In a small time
$\mathrm dt$ the particle moves to a new place and has $\mathrm dt$ less to go. Averaging over that move gives

$$
D\nabla^2 T + \frac{\mathbf F}{\gamma}\cdot\nabla T = -1,
$$ (eq-backward)

with $T=0$ on an absorbing boundary and $\mathbf n\cdot\nabla T=0$ on a reflecting wall. This is the starting
point for [](gate_width.md) and [](double_well.md).

## Symbols

| Symbol | Meaning | In the code |
| --- | --- | --- |
| $D$ | Diffusion constant | `diffusion` |
| $\Delta t$ | Time step | `dt` |
| $\sigma=\sqrt{2D\,\Delta t}$ | Standard deviation of a step along one axis | `sigma` |
| $v$ | Drift or swimming speed | `velocity`, `speed` |
| $\theta$, $D_r$ | Heading, and its rotational diffusion constant ("turning rate") | `heading`, `turning` |
| $\ell=v/D_r$ | Run length, also called persistence length | `run_length` |
| $L$, $H$, $A$ | Depth, height and area of a chamber | `LENGTH`, `HEIGHT` |
| $w$ | Width of a gate or exit | `width` |
| $T$ | Mean escape time | `escape_time` |

Quantities have no units. The default is $D=0.005$. Studies in chambers of other
shapes use other values, which their pages give.

## The box

The box spans $-2\le x\le 4$ and $-2\le y\le 2$. A wall at $x=1$ splits it into two chambers, joined by a
gate centred on $y=0$. Most studies use the right chamber, with depth $L=3$, height $H=4$ and a gate
of width $w=0.4$.
