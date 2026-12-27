# Entropy and information

**Question.** How is the random motion of a particle connected with entropy, and with information?

## Model

For a particle with density $p(x,t)$, the entropy is

$$
S=-\int p\ln p\,\mathrm dx .
$$ (eq-entropy)

This is [Shannon's](#ref-shannon) formula, and measures how little is known about the place of the particle. It is given in natural units, that is, in units of $k_B$. Dividing by $\ln2$ gives bits. Only differences have a meaning of their own, as $S$
depends on the unit of length.

Four cases are tested:

1. **Spreading** from a point, freely and in a [closed box](closed_box.md) of length $L$.
2. **A [harmonic trap](harmonic_trap.md)** that pulls a wide cloud together.
3. **A steady drift** down a [tilted washboard](washboard.md).
4. **Erasing a bit** that is stored in a double well.

## Theory

**Spreading.** The density of a free particle is normal with variance $V=2Dt$, which gives

$$
S=\tfrac12\ln(2\pi eV)=\tfrac12\ln(4\pi eDt)
$$ (eq-spread-entropy)

along each axis. If $V$ grows by a factor of four, the particle spreads twice as far and $S$ grows by $\ln2$, or one bit. In a closed box the density becomes even, and $S$ stops at $\ln L$.

For any density that obeys the diffusion equation, inserting $\partial_tp=D\,\partial_x^2p$ and integrating by parts gives

$$
\frac{\mathrm dS}{\mathrm dt}=D\int\frac{(\partial_xp)^2}{p}\,\mathrm dx\ \ge0 .
$$ (eq-de-bruijn)

The integral is the Fisher information, and this relation is known as de Bruijn's identity ([Stam, 1959](#ref-stam)).

**With a force** $F$, the current is $j=D(Fp/k_BT-\partial_xp)$, and $\partial_tp=-\partial_xj$. The same steps now give

$$
\frac{\mathrm dS}{\mathrm dt}=\underbrace{\int\frac{j^2}{Dp}\,\mathrm dx}_{\text{total}\,\ge\,0}-\underbrace{\frac1{k_BT}\int Fj\,\mathrm dx}_{\text{surroundings}} .
$$ (eq-entropy-balance)

The last integral is the heat given off per unit of time. Divided by the temperature, it is the entropy that the surroundings gain. So the entropy of the particle can fall, but the sum of both cannot.

**The trap** has the variance $V_\text{eq}=D/\kappa$ in equilibrium. A cloud that starts with $V_0$ changes the two entropies by

$$
\Delta S=\tfrac12\ln\frac{V}{V_0}, \qquad \Delta S_\text{surroundings}=\frac{V_0-V}{2V_\text{eq}} .
$$ (eq-trap-entropy)

For $V_0=4V_\text{eq}$ they become $-\ln2$ and $\tfrac32$ in the end, and the sum is 0.807.

**Along one path.** [Seifert (2005)](#ref-seifert) gave each path its own entropy, by taking $-\ln p$ at the place of the particle. For the potential $U=k_BT\,[A\cos(2\pi x/L)-fx]$ with the steady density $p_s$, a path from $x_0$ to $x_t$ makes the entropy

$$
s=\frac{U(x_0)-U(x_t)}{k_BT}+\ln\frac{p_s(x_0)}{p_s(x_t)} .
$$ (eq-path-entropy)

The steady density repeats with the period $L$. It is

$$
p_s(x)\propto e^{-U(x)/k_BT}\int_x^{x+L}e^{U(y)/k_BT}\,\mathrm dy .
$$

By {eq}`eq-path-entropy`, $e^s$ is the chance of a path divided by the chance of the same path run backwards. Adding up over all paths with the same $s$ gives

$$
\frac{P(s)}{P(-s)}=e^s \quad\Rightarrow\quad \langle e^{-s}\rangle=1 .
$$ (eq-fluctuation)

The mean is $\langle s\rangle=fvt$, with the drift speed $v$. Without bumps, $v=Df$ and $s$ is normal with variance $2\langle s\rangle$, so the share of paths that lose entropy is

$$
P(s<0)=\tfrac12\operatorname{erfc}\!\left(\tfrac12\sqrt{\langle s\rangle}\right) .
$$ (eq-share-negative)

**Erasing a bit.** The particle starts in equilibrium in the double well $U=B\,(x^2/a^2-1)^2$ with $B=10\,k_BT$, so it is on the left or on the right with equal chance. That is one bit. Four equal parts of the cycle lower the barrier, tilt the potential
to the right, raise the barrier and remove the tilt:

$$
\frac{U}{k_BT}=10\left(\frac{x^4}{a^4}-2b\,\frac{x^2}{a^2}\right)-5f\,\frac xa, \qquad (b,f):\ (1,0)\to(0,0)\to(0,1)\to(1,1)\to(1,0) .
$$

In the end the particle is on the right. It has half the space it had at first, so its entropy is lower by $\ln2$, while its mean energy is the same. By {eq}`eq-entropy-balance` the surroundings gain at least $\ln2$. This is
[Landauer's](#ref-landauer) principle, $\langle W\rangle\ge k_BT\ln2$.

The work of single paths obeys an exact rule. The potential returns to its start, so the argument on the page [](jarzynski.md) shows that the density weighted by $e^{-W/k_BT}$ also returns to the starting equilibrium. Half of that is on the right:

$$
\left\langle e^{-W/k_BT}\right\rangle_\text{only paths that end on the right}=\tfrac12 .
$$ (eq-erase)

The average adds up the paths that end on the right and divides by the number of all paths. It holds at any speed. [Bérut and others](#ref-berut) tested a relation of this kind in an experiment.

**The cost of haste.** To move a density $p_0$ to $p_\tau$ within a time $\tau$, even the best possible potential wastes work. If all particles end in equilibrium on the right,

$$
\frac{\langle W\rangle}{k_BT}\ \ge\ \ln2+\frac1{D\tau}\int_0^1\left[x_0(u)-x_\tau(u)\right]^2\mathrm du ,
$$ (eq-haste)

where $x_0(u)$ is the place with a share $u$ of the particles to its left at the start, and $x_\tau(u)$ the same at the end ([Aurell and others](#ref-aurell); [Proesmans and others](#ref-proesmans)). *Why:* a particle moved by a distance $\ell$ in a time
$\tau$ goes at the speed $\ell/\tau$ against the friction $k_BT/D$, which costs $k_BT\,\ell^2/D\tau$. In one dimension the total is smallest if the particles keep their order. Here the integral is $1.75\,a^2$. If the particles may
end anywhere on the right, the waste is at least $\langle x_0^2\rangle/2D\tau=0.49\,a^2/D\tau$.

## Solving it

- **Entropy from samples.** With shares $n_i/N$ in bins of width $\Delta$, $S\approx-\sum(n_i/N)\ln(n_i/N\Delta)$. This is too small on average, by about $(K-1)/2N$ for $K$ filled bins, which is added (the Miller–Madow correction).
- **The box and the trap** need no steps. Free paths are folded at the walls, and the trap has an exact solution.
- **The washboard and the double well** use steps of $0.001$ in units of $L^2/D$ and $a^2/D$. As in [](jarzynski.md), the potential changes in small jumps, which cost the work, and the particles move in between.

## Result

![Entropy and information](../../results/entropy.png)

- **Spreading** follows {eq}`eq-spread-entropy`, and levels off at $\ln L$ in the box. All 26 values are within 0.003 of theory, and within 2.7 standard errors.
- **The trap** lowers the entropy of the particle by one bit. The surroundings gain more, and the sum grows by 0.81.
- **Paths that lose entropy** are 39.9% of all after a time of $0.1\,L^2/D$, and 12.6% after $L^2/D$. Their numbers follow {eq}`eq-fluctuation`. Without bumps the shares agree with {eq}`eq-share-negative`, for example 2.31% against 2.28% for $\langle s\rangle=8$.
- **Erasing a bit** costs 4.89 $k_BT$ within a time of $a^2/D$, and 0.736 $k_BT$ within $100\,a^2/D$. The waste above $\ln2$ is about $4.5\,a^2/D\tau$, which is 2.6 times the least in {eq}`eq-haste`.
- **Fast cycles still show $\ln2$.** With {eq}`eq-erase`, cycles of $5\,a^2/D$ give 0.695 ± 0.009, against 0.693.
- **Very slow cycles forget again.** At $100\,a^2/D$, 0.2% end on the wrong side, more than at $50\,a^2/D$, because particles hop back over the barrier while the tilt is removed. A barrier of $14\,k_BT$ lowers this to 0.1% or less. A cycle that erases a share $r$
  of the bits needs only $\ln2+r\ln r+(1-r)\ln(1-r)$.

**How exact this is.** Half the step size and a new seed change the mean work by at most 0.013 $k_BT$. With 4 million washboard paths at a time of $0.2\,L^2/D$, $\langle e^{-s}\rangle$ is 0.999 ± 0.002. At longer times this average depends on a few rare paths,
and the listed error is too small: at $L^2/D$, two runs gave 0.90 ± 0.05 and 0.82 ± 0.02 instead of 1.

## Information as a resource

The principle also works the other way round. Knowing on which side a particle is allows one to gain up to $k_BT\ln2$ of work. [Toyabe and others](#ref-toyabe) turned information into energy in this way, with a small particle on a staircase of potentials.
[](information_engine.md) simulates two engines of this kind.

An even mixture of two kinds of particles holds one bit per particle. At 99% purity 0.08 bits are left, so [sorting](sorting_swimmers.md) also lowers an entropy. [](sorting_cost.md) compares this with the work of the swimmers.

## Run it

```sh
uv run python -m cases.entropy
```

Code: {src}`cases/entropy.py`.
