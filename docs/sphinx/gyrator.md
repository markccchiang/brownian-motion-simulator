# Seeing irreversibility

**Question.** A particle that feels two temperatures circles in its trap for ever. How long does one have to watch to see that?

## Model

This is the Brownian gyrator of [Filliger and Reimann](#ref-filliger). A particle without inertia moves in a harmonic trap $U=\tfrac12\,\mathbf r^{\mathsf T}K\,\mathbf r$ with

$$
K=\begin{pmatrix}a&c\\c&b\end{pmatrix}.
$$

Its noise has the temperature $T_1$ along $x$ and $T_2$ along $y$:

$$
\dot x=-D\,(ax+cy)+\sqrt{2DT_1}\,\xi_1,\qquad
\dot y=-D\,(cx+by)+\sqrt{2DT_2}\,\xi_2 .
$$ (eq-gyrator)

Energies and temperatures are in units of the $k_BT$ along $x$, so $T_1=1$, and $D$ is the diffusion constant along $x$. The trap has the stiffness $k_1=4$ along its soft axis and $k_2=16$ along its stiff one. The soft axis makes the angle $\alpha$ with the $x$ axis, so $c=\tfrac12(k_1-k_2)\sin2\alpha$ and $a+b=k_1+k_2$.

**What is measured** is the area swept out by the line from the centre to the particle, positive if counterclockwise:

$$
\mathcal A_t=\frac12\int_0^t(x\,dy-y\,dx) .
$$ (eq-gyrator-area)

## Theory

**The steady spread.** Setting the rates of change of $\langle x^2\rangle$, $\langle y^2\rangle$ and $\langle xy\rangle$ to 0 gives

$$
a\langle x^2\rangle+c\langle xy\rangle=T_1,\qquad b\langle y^2\rangle+c\langle xy\rangle=T_2,\qquad (a+b)\langle xy\rangle+c\left(\langle x^2\rangle+\langle y^2\rangle\right)=0 .
$$ (eq-gyrator-moments)

Eliminating the first two from the third,

$$
\langle xy\rangle=-\frac{c\,(bT_1+aT_2)}{(a+b)(ab-c^2)} .
$$ (eq-gyrator-correlation)

**The mean circling.** The noise adds nothing to the mean of {eq}`eq-gyrator-area`, so $\langle\dot{\mathcal A}\rangle=\tfrac D2\left[(a-b)\langle xy\rangle+c\langle y^2\rangle-c\langle x^2\rangle\right]$. The last equation of {eq}`eq-gyrator-moments` turns this into $D\left(a\langle xy\rangle+c\langle y^2\rangle\right)$, and with {eq}`eq-gyrator-correlation`

$$
\omega\equiv\langle\dot{\mathcal A}\rangle=\frac{D\,c\,(T_2-T_1)}{a+b} .
$$ (eq-gyrator-mean)

This is the published torque times $D/2$. It vanishes for equal temperatures, for a round trap, and if the axes of the trap are along $x$ and $y$.

**Heat and entropy.** The particle takes in the heat $dQ_y=(cx+by)\circ dy$ from the hot side. In the steady state $\langle y\circ dy\rangle=0$, and $\langle x\circ dy\rangle=\omega\,dt$ because $xy$ does not grow on average. So $\langle\dot Q_y\rangle=c\,\omega$, all of it goes to the cold side, and the entropy produced per unit of time is

$$
\sigma=c\,\omega\left(\frac1{T_1}-\frac1{T_2}\right)=\frac{D\,c^2\,(T_2-T_1)^2}{(a+b)\,T_1T_2} .
$$ (eq-gyrator-entropy)

**One coordinate shows nothing.** $x(t)$ alone is a steady Gaussian process, so all its properties follow from $\langle x(t)\,x(t+s)\rangle$. That is the same for $s$ and $-s$, so its film looks alike in both directions. $\langle x(t)\,y(t+s)\rangle$ is not.

**Forwards and backwards.** For the total entropy $s$ produced along a path in the steady state, including the change of $-\ln p(\mathbf r)$, at any time ([Seifert](#ref-seifert))

$$
\frac{P(s)}{P(-s)}=e^{s},\qquad\text{so that}\qquad\langle e^{-s}\rangle=1 .
$$ (eq-gyrator-balance)

**The spread of the area.** Let $\lambda(k)=\lim\tfrac1t\ln\langle e^{-k\mathcal A_t}\rangle$. The weight of a path is Gaussian, so this follows from the determinant of a $2\times2$ matrix for each frequency $f$. In that matrix $k$ appears only in the off-diagonal term that is odd in $f$, where it replaces

$$
z=c\left(\frac1{T_1}-\frac1{T_2}\right)
$$

by $z-2k$. The determinant is proportional to $(f^2+\lambda_1^2)(f^2+\lambda_2^2)$, and $\lambda(k)=\tfrac12\left[R-(\lambda_1+\lambda_2)\right]$, with $R=D\,(a+b)$, the sum of the two rates of the trap. The product $\lambda_1\lambda_2$ does not depend on $k$, and $\lambda_1^2+\lambda_2^2$ changes by $D^2T_1T_2\left[z^2-(z-2k)^2\right]$. Together,

$$
\lambda(k)=\frac12\left[R-\sqrt{R^2+4D^2T_1T_2\,k\,(z-k)}\right].
$$ (eq-gyrator-cumulants)

$-\lambda'(0)$ is {eq}`eq-gyrator-mean` again. The second derivative gives the growth of the variance:

$$
V\equiv\lim_{t\to\infty}\frac{\operatorname{Var}\mathcal A_t}t=\frac{2DT_1T_2}{a+b}+\frac{2\omega^2}{R} .
$$ (eq-gyrator-variance)

The general method is that of [du Buisson and others](#ref-dubuisson). A caution: for strong driving, $\langle e^{-k\mathcal A_t}\rangle$ becomes infinite after a finite time for some $k$, also between 0 and $z$. Then {eq}`eq-gyrator-cumulants` holds only close to $k=0$, which is enough for {eq}`eq-gyrator-variance`.

**How long to watch.** By {eq}`eq-gyrator-entropy`, the first term of $V$ is $2\omega^2/\sigma$. So the mean area is $n$ standard deviations from 0 after the time

$$
t_n=\frac{n^2V}{\omega^2}=2n^2\left(\frac1\sigma+\frac1R\right).
$$ (eq-gyrator-time)

The entropy produced by then is

$$
\sigma t_n=2n^2\left(1+\frac\sigma R\right)\ge2n^2 ,
$$ (eq-gyrator-price)

which is the limit {eq}`eq-price` of [](precision.md), reached close to equilibrium. And however strong the driving is, $t_n\ge2n^2/R$.

**With a slow camera.** Straight lines between positions seen at the interval $h$ enclose on average

$$
\omega_h=\frac{G_{21}-G_{12}}{2h},\qquad G=e^{-DKh}\,\langle\mathbf r\,\mathbf r^{\mathsf T}\rangle
$$ (eq-gyrator-film)

per unit of time. This goes to $\omega$ for $h\to0$ and to 0 for large $h$.

## Simulation

Each step takes the force at the middle of the step, $\mathbf r'=\mathbf r-Dh\,K\,(\mathbf r+\mathbf r')/2+\text{noise}$, which can be solved for $\mathbf r'$. Then the spread {eq}`eq-gyrator-moments` is exact for any $h$. The area is a little too small, as in {eq}`eq-gyrator-film`. Steps are 0.004 of the shortest relaxation time $1/(Dk_2)$, and each setting has 8000 particles.

## Result

![Seeing irreversibility](../../results/gyrator.png)

$\alpha=45°$ if not given. Rates are per time of 1000:

| $T_2/T_1$ | $\alpha$ | $1000\,\omega$ | Theory | $1000\,\langle\dot Q_y\rangle$ | Theory | $1000\,V$ | Theory | $t_2$ | $\sigma t_2$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | 0.004 ± 0.004 | 0 | -0.02 ± 0.03 | 0 | 0.48 ± 0.01 | 0.50 | | |
| 1.5 | | -0.754 ± 0.005 | -0.75 | 4.52 ± 0.03 | 4.5 | 0.70 ± 0.02 | 0.76 | 5413 | 8.1 |
| 2 | | -1.492 ± 0.006 | -1.5 | 8.94 ± 0.04 | 9 | 1.04 ± 0.03 | 1.05 | 1858 | 8.4 |
| 4 | | -4.494 ± 0.010 | -4.5 | 26.97 ± 0.06 | 27 | 2.47 ± 0.06 | 2.41 | 475 | 9.6 |
| 8 | | -10.495 ± 0.016 | -10.5 | 62.97 ± 0.10 | 63 | 6.2 ± 0.2 | 6.21 | 225 | 12.4 |
| 16 | | -22.46 ± 0.03 | -22.5 | 134.8 ± 0.2 | 135 | 18.1 ± 0.5 | 18.1 | 143 | 18.1 |
| 4 | 0° | -0.006 ± 0.009 | 0 | 0.02 ± 0.01 | 0 | 2.05 ± 0.05 | 2.00 | | |
| 4 | 22.5° | -3.150 ± 0.009 | -3.182 | 13.35 ± 0.04 | 13.5 | 2.06 ± 0.07 | 2.20 | 870 | 8.8 |

- **Seeing the arrow of time costs entropy,** at least $2n^2$, or 8 for two standard deviations. Weak driving comes close to this but takes very long.
- **Strong driving has a least time,** here $2n^2/R=80$ for $n=2$.
- **Forwards and backwards.** After a time of 50 with $T_2/T_1=4$, {eq}`eq-gyrator-balance` holds for all values of $s$ up to 2.7, and $\langle e^{-s}\rangle=0.97\pm0.03$. With 48,000 more paths for each of three other settings it lay between 0.995 ± 0.006 and 1.001 ± 0.002.
- **A slow camera misses the circling.** With frames 0.78, 6.25, 12.5 and 25 apart, the film shows 96%, 73%, 55% and 31% of the area, as {eq}`eq-gyrator-film` says.

**How exact this is.** The largest differences in the table are at 22.5°, 3.5 standard errors for the area and 3.7 for the heat, which are tied to each other. They were chance: 24 more runs gave 0.9999 ± 0.0012 times the area of the theory. With these steps the area is 0.2% too small, and so is its variance. For the variance, 40 separate runs each for three settings with steps five times as long agreed within 2 standard errors with the exact value for such steps, which is 1.1 to 1.2% below {eq}`eq-gyrator-variance`. The formula {eq}`eq-gyrator-cumulants` agrees with a direct solution of the equations for $\langle e^{-k\mathcal A_t}\rangle$ to 12 digits wherever that is finite.

**What is known and what is not.** [Argun and others](#ref-argun) measured the torque and the heat with a bead, and [Chiang and others](#ref-chiang) the circling and the heat in a circuit. [Du Buisson and others](#ref-dubuisson) suggested the area and its spread as a test of irreversibility. We did not find {eq}`eq-gyrator-time` in this simple form, but the search was short, and it follows from known methods.

## Run it

```sh
uv run python -m cases.gyrator
```

Code: {src}`cases/gyrator.py`.
