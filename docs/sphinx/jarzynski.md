# Jarzynski equality

**Question.** Pulling a particle fast wastes energy. Can the energy of a slow, perfect pull still be found from fast ones?

## Model

A particle sits in a harmonic trap with centre $\lambda$ and stiffness $k$, as in [](harmonic_trap.md), and starts in equilibrium. The trap then changes steadily over a time $\tau$, in one of two ways:

- **Dragging:** the centre moves by a distance $L$.
- **Stiffening:** the stiffness rises from $k_0$ to $k_1=4k_0$.

The relaxation rate is $\kappa=k/\gamma$, with $\kappa=\kappa_0$ at the start. Changing the trap while the particle is at $x$ costs work:

$$
W=\int_0^\tau\frac{\partial U}{\partial t}\,\mathrm dt, \qquad U=\tfrac12k\,(x-\lambda)^2 .
$$ (eq-work)

The kicks are random, so each pull costs a different $W$.

## Theory

**The free-energy difference** $\Delta F$ is the work of an infinitely slow pull. From $Z=\int e^{-U/k_BT}\,\mathrm dx=\sqrt{2\pi k_BT/k}$ and $F=-k_BT\ln Z$,

$$
\Delta F_\text{drag}=0, \qquad \Delta F_\text{stiffen}=\frac{k_BT}2\ln\frac{k_1}{k_0} .
$$

A faster pull costs more on average, $\langle W\rangle\ge\Delta F$. This is the second law.

**Jarzynski's equality** ([1997](#ref-jarzynski)) turns this into an exact statement at any speed:

$$
\left\langle e^{-W/k_BT}\right\rangle=e^{-\Delta F/k_BT} .
$$ (eq-jarzynski)

*Why it holds.* Change the trap in jumps from $U_i$ to $U_{i+1}$, and let the particle move in between. Suppose that before a jump, the density weighted by $e^{-W/k_BT}$ is
$e^{-U_i(x)/k_BT}/Z_0$. This is true at the start. The jump adds the work $U_{i+1}(x)-U_i(x)$, which turns the weighted density into $e^{-U_{i+1}(x)/k_BT}/Z_0$. That
has the shape of the equilibrium in the new trap, so moving in it changes nothing, and the statement also holds before the next jump. At the end, integrating over $x$ gives $Z_1/Z_0=e^{-\Delta F/k_BT}$. This works for any number of jumps.

**Dragging.** The mean lag $\ell$ of the particle behind the centre follows $\dot\ell=L/\tau-\kappa\ell$, and the mean work is $\int k\,\ell\,(L/\tau)\,\mathrm dt$:

$$
\frac{\langle W\rangle}{k_BT}=\frac{L^2}{D\,\tau^2}\left[\tau-\frac{1-e^{-\kappa\tau}}{\kappa}\right].
$$ (eq-drag-work)

$W$ is linear in the random kicks, so it is normally distributed. For a normal distribution, {eq}`eq-jarzynski` reads $\Delta F=\langle W\rangle-\operatorname{Var}W/2k_BT$. With $\Delta F=0$ this fixes the variance:

$$
\operatorname{Var}W=2k_BT\,\langle W\rangle .
$$

[Mazonka and Jarzynski](#ref-mazonka) solved this model.

**Stiffening.** The variance $V$ of the position follows $\dot V=2D-2\kappa(t)V$, and the mean work is $\langle W\rangle=\int\tfrac12\dot kV\,\mathrm dt$. The program integrates this numerically.

**Crooks' theorem** ([1999](#ref-crooks)) compares a pull with its reverse, here loosening the trap from $k_1$ to $k_0$:

$$
\frac{P_\text{forward}(W)}{P_\text{reverse}(-W)}=e^{(W-\Delta F)/k_BT} .
$$ (eq-crooks)

Multiplying by $P_\text{reverse}(-W)\,e^{-W/k_BT}$ and integrating gives {eq}`eq-jarzynski`. The two distributions cross at $W=\Delta F$.

## Solving it

Between jumps the trap stays the same, and the position after a time $\Delta t$ is known exactly from {eq}`eq-trap`: a normal distribution with mean $\lambda+(x-\lambda)e^{-\kappa\Delta t}$ and variance
$(D/\kappa)(1-e^{-2\kappa\Delta t})$. So there is no error from finite steps in {eq}`eq-jarzynski` or {eq}`eq-crooks`. The number of jumps, 300, only has a small effect on the mean work.

## Result

![Jarzynski equality](../../results/jarzynski.png)

With a million pulls for each duration:

- **The work follows the theory.** Mean values agree with {eq}`eq-drag-work` within 1.6 standard errors, and the distribution is normal.
- **Fast pulls give the exact free energy.** Stiffening within a tenth of the relaxation time costs 1.367 kT on average. The equality gives 0.6927 ± 0.0007, against $\tfrac12\ln4=0.6931$.
- **Crooks' theorem holds** over the whole range of work with enough pulls.
- **The equality fails in practice if much work is wasted.** The average of $e^{-W/k_BT}$ depends on rare pulls that cost little. With too few pulls these are missing, and the estimate is too high. Dragging in one relaxation time
  wastes 6.6 kT on average. Then 1000 pulls still give 0.62 ± 0.03 kT instead of 0. At 10 relaxation times, 1.6 kT are wasted, and 100 pulls give 0.07.

The number of pulls needed grows roughly exponentially with the wasted work ([Jarzynski, 2006](#ref-jarzynski-rare)). [Gore and others](#ref-gore) worked out the error of the estimate. [Liphardt and others](#ref-liphardt) tested the equality by
stretching single RNA molecules.

## Run it

```sh
uv run python -m cases.jarzynski
```

Code: {src}`cases/jarzynski.py`.
