# Information engine

**Question.** How much work can be gained by measuring where a particle is, if the measurement has errors?

## Model

An engine in surroundings at a single temperature cannot gain work, unless something is known about the particle. Two engines are tested. Both measure a particle in equilibrium, change its potential to suit the result, and bring it back to its first shape.

1. **Trap engine.** The particle sits in a [harmonic trap](harmonic_trap.md). Lengths are in units of its spread $\sqrt{k_BT/k}$, times in units of the relaxation time and energies in units of $k_BT$, so $U=\tfrac12x^2$ and $D=1$. The measured position is $y=x+\epsilon n$, with
   a normal random number $n$ and the error $\epsilon$.
2. **One-bit engine.** The particle sits in the double well of the page [](entropy.md). The measurement only says left or right, and is wrong with chance $q$.

## Theory

**Information.** For a particle at $x$ and the result $y$,

$$
I=\ln\frac{p(y|x)}{p(y)} .
$$ (eq-information)

Its mean is the mutual information of $x$ and $y$. For the trap, $y$ is normal with variance $1+\epsilon^2$. For the double well, $I$ is $\ln 2(1-q)$ if the answer is right and $\ln2q$ if it is wrong. The means are

$$
\langle I\rangle_\text{trap}=\tfrac12\ln\!\left(1+\frac1{\epsilon^2}\right), \qquad
\langle I\rangle_\text{bit}=\ln2+q\ln q+(1-q)\ln(1-q) .
$$ (eq-mean-information)

**Jarzynski's equality with information.** If the potential is changed in a way that depends on $y$, and has the same free energy at the end, the work $W$ done on the particle obeys

$$
\left\langle e^{-W-I}\right\rangle=1 \quad\Rightarrow\quad -\langle W\rangle\le\langle I\rangle
$$ (eq-sagawa)

([Sagawa and Ueda, 2010](#ref-sagawa); the inequality is from [2008](#ref-sagawa-2008)). *Why:* write the average over $y$ and over all paths with this $y$. The factor $e^{-I}=p(y)/p(y|x)$ replaces the chance of the result, given the position, by $p(y)$.
What is left is an average over $y$ in which the changes of the potential no longer know the position. For each $y$, the usual [Jarzynski equality](jarzynski.md) then gives 1.

**The best trap engine.** After the measurement, the particle is normally distributed around $y/(1+\epsilon^2)$ with the smaller spread

$$
w=\frac{\epsilon}{\sqrt{1+\epsilon^2}} , \qquad \langle I\rangle=-\ln w .
$$ (eq-known-width)

The trap jumps to this centre and stays there. A cloud whose spread $s$ changes in time needs the stiffness

$$
k(t)=\frac1{s^2}-\frac{\dot s}{s} ,
$$ (eq-engine-stiffness)

since $\dot s=-ks+1/s$. [Abreu and Seifert (2011)](#ref-abreu) showed that $s$ should grow at a steady rate, as steady motion wastes least. From $w$ to a final spread $s_1$ in the time $\tau$, the mean work gained is

$$
-\langle W\rangle=\frac{1-s_1^2}{2}+\ln\frac{s_1}{w}-\frac{(s_1-w)^2}{\tau} .
$$ (eq-engine-gain)

The first two terms are what the change of energy and entropy allows, and the last is the waste. The most is gained with

$$
s_1=\frac{w+\sqrt{w^2+\tau(\tau+2)}}{\tau+2} .
$$ (eq-engine-width)

For $\tau\to\infty$ this gives $s_1=1$ and a gain of $-\ln w=\langle I\rangle$: all of the information becomes work. For $\tau=0$ the trap is only moved, and the gain is $1/2(1+\epsilon^2)$. That is at most $\tfrac12$. In their paper the trap returns to its first place, which costs a little more.

**Power.** If $s_1=1$, the particle is in equilibrium at the end, and the next cycle does not depend on the one before. By {eq}`eq-engine-gain` each cycle gains $\langle I\rangle-(1-w)^2/\tau$. The power, which is this divided by $\tau$, is largest for

$$
\tau^*=\frac{2(1-w)^2}{\langle I\rangle}, \qquad -\langle W\rangle=\tfrac12\langle I\rangle .
$$ (eq-engine-power)

So half of the information becomes work at the greatest power, for any error. Cycles shorter than $\tau^*/2$ cost work. Abreu and Seifert only estimated the power, since for other cycles each one depends on those before. We have not searched for {eq}`eq-engine-power` elsewhere.

**The one-bit engine** runs the erasing cycle backwards. With the side of the answer on the right,

$$
\frac U{k_BT}=10\left(\frac{x^4}{a^4}-2b\,\frac{x^2}{a^2}\right)-\tfrac12\ln\!\left(\frac{1-q}q\right)f\,\frac xa, \qquad (b,f):\ (1,0)\to(1,1)\to(0,1)\to(0,0)\to(1,0) .
$$

With this tilt, the wells at $\pm a$ differ by $\ln[(1-q)/q]$ in energy, so that about a share $q$ of the particles is on the wrong side in equilibrium, just as after the measurement. A slow cycle then wastes little when the barrier falls. The cycle is not the best possible.

## Solving it

- **The trap** changes in 500 small jumps, which cost the work. Between them the exact solution for a fixed stiffness is used. For fast cycles that end in equilibrium, $k$ from {eq}`eq-engine-stiffness` is negative for a while, so the trap becomes a hill.
- **The double well** uses steps of $0.001\,a^2/D$, as in [](entropy.md).

## Result

![Information engine](../../results/information_engine.png)

- **The gain follows** {eq}`eq-engine-gain`. All 49 values are within 0.010 $k_BT$ of theory, and within 2.5 standard errors. With $\epsilon=0.5$ and $\tau=100$ it is 0.805 ± 0.003, against 0.802 in theory and $\langle I\rangle=0.805$.
- **Haste.** For $\epsilon=0.5$, {eq}`eq-engine-power` gives the greatest power, 0.53 $k_BT$ per relaxation time, at $\tau^*=0.76$. Six cycles in a row, run as a test, agree with this.
- **The equality** {eq}`eq-sagawa` holds within 0.2% at every error for $\tau=10$. The double well gives between 0.97 and 1.04, with standard errors of up to 0.02.
- **One bit.** Within $50\,a^2/D$ the engine gains 0.571 ± 0.004 $k_BT$ if 0.1% of the answers are wrong, and loses 0.075 ± 0.003 if 40% are. Within $5\,a^2/D$ it always loses.

**Rare particles.** If the trap is only moved, the mean of $e^{-W}$ is $1+1/\epsilon^2$, and that of $e^{-W-I}$ is 1. The simulation gives only 0.549 ± 0.011 for the second at $\epsilon=0.2$. Integrating over $x$ and $y$ gives 1, but only 0.576 comes from measurement errors
within 4 standard deviations. The rest comes from particles that a run of 100 000 hardly ever contains. The variance of $e^{-W-I}$ is infinite for $\epsilon\le1$, and that of $e^{-W}$ for $\epsilon<2.06$, so the listed errors mean little there.

**How exact this is.** Using 500 jumps lowers the gain by up to about 0.005 $k_BT$, judged from runs with 250 and 1000. Half the time step in the double well changes the gain by less than 2 standard errors.

## Why the second law survives

The answer must be stored, and the memory cleared before the next cycle. In a memory with two equal wells, clearing a sure answer costs at least $k_BT\ln2$ by [Landauer's](#ref-landauer) principle, which is all that it can gain. In our simulations, erasing a bit within $50\,a^2/D$ costs 0.788 $k_BT$, and using it
within the same time gains 0.571 at most. So the pair loses 0.22 $k_BT$ per cycle. The cost of measuring is not simulated.

Other memories can be cheaper to clear, but then measuring costs more. [Sagawa and Ueda (2009)](#ref-sagawa-2009) showed that only the sum has a limit: measuring and clearing together cost at least $k_BT\langle I\rangle$.

[Toyabe and others](#ref-toyabe) and [Paneru and others](#ref-paneru) built engines of this kind with small particles.

## Run it

```sh
uv run python -m cases.information_engine
```

Code: {src}`cases/information_engine.py`.
