# What sorting costs

**Question.** Sorting lowers an entropy. How much work do the swimmers spend on it, compared with the least that is needed?

## Model

The sorters of [](sorting_chain.md) and [](sorting_leaks.md), with an even mixture of clockwise and counterclockwise swimmers that do not meet. A swimmer moves with

$$
\dot{\mathbf r}=v\,\mathbf e+\boldsymbol\xi, \qquad \dot\theta=\pm\omega+\eta, \qquad \omega=\frac va ,
$$ (eq-cost-motion)

where $\mathbf e=(\cos\theta,\sin\theta)$ is its heading, $\boldsymbol\xi$ and $\eta$ are random kicks with the diffusion constants $D$ and $D_r$, and $a$ is the radius of its circle. The run length is $L=v/D_r$.

## Theory

**What sorting achieves.** Before sorting, the kind of a swimmer is one unknown bit. Let a share $k$ of each kind end up in its own box, and a share $o$ in the box of the other kind. In either box, the purity is $P=k/(k+o)$, and the entropy that is left is

$$
H(P)=-P\log_2P-(1-P)\log_2(1-P) .
$$ (eq-left)

The other swimmers, a share $1-k-o$, are still mixed evenly, with 1 bit each. So the entropy per swimmer has fallen by

$$
I=(k+o)\left[1-H(P)\right]\ \text{bits}.
$$ (eq-bits)

This is the information that the place of a swimmer gives about its kind. By the second law, sorting needs at least the work

$$
W_\text{least}=k_BT\,\ln2\cdot I .
$$ (eq-least-sorting)

**What the swimmers spend on swimming.** In a fluid with friction $\gamma=k_BT/D$, swimming at the speed $v$ needs the force $\gamma v$ along the heading. Its work is

$$
\frac{W_s}{k_BT}=\frac vD\int\mathbf e\cdot\mathrm d\mathbf r .
$$ (eq-swim-work)

A free swimmer spends $v^2/D$ per unit of time, or $v/D=16$ per unit of length swum. One that is pressed against a wall does not move forward, and spends nothing.

**On turning.** In the same way, steady turning needs the torque $\omega k_BT/D_r$, which does the work

$$
\frac{W_t}{k_BT}=\frac{\omega^2}{D_r}\,t=\frac{L}{a^2}\,vt .
$$ (eq-turn-work)

Small circles are expensive: for $L=25$ and $a=1$, turning costs 25 per unit of length, more than swimming. The part of the walls that turn swimmers around is not counted.

**From work to entropy.** The work ends up as heat in the fluid, so $W/T$ is the entropy that the swimmers make, apart from the small change of their own. Whether this is *the* entropy production of a swimmer is debated. It is if the heading stays the same
when time runs backwards. If the heading is reversed too, then without steady turning and at strong friction the result is zero ([Shankar and Marchetti](#ref-shankar)). They suggest the first choice for bacteria and active colloids, whose heading is a
property of their body. [Szamel](#ref-szamel) uses it as well.

**An exact check.** If walls do not turn swimmers (the push rule), then $\mathbf e$ changes only by {eq}`eq-cost-motion`. For counterclockwise swimmers, with $\mathbf e'$ at a right angle to the left of $\mathbf e$, averaging gives

$$
\frac{\mathrm d}{\mathrm dt}\langle\mathbf e\cdot\mathbf r\rangle=\langle\mathbf e\cdot\dot{\mathbf r}\rangle-D_r\langle\mathbf e\cdot\mathbf r\rangle+\omega\langle\mathbf e'\cdot\mathbf r\rangle .
$$ (eq-work-check)

In a closed box the left side vanishes after some time. So the work $\frac vD\langle\mathbf e\cdot\dot{\mathbf r}\rangle$ follows from the places and headings alone. The tests confirm this.

## Solving it

In each step, {eq}`eq-swim-work` adds $\frac vD\,\mathbf e\cdot\Delta\mathbf r$, where $\Delta\mathbf r$ is the displacement after the walls have acted, and $\mathbf e$ the heading halfway through the step. {eq}`eq-turn-work` is exact on average. All swimmers count, also those that are taken out.

Dividing all speeds by a number, at the same $L$ and $a$, is the same as multiplying $D$ by it. This is how slower swimmers are simulated.

## Result

![What sorting costs](../../results/sorting_cost.png)

One-way doors and $L=25$, with work in units of $k_BT$ per swimmer:

| Rule | $c$ | $a$ | Boxes | $I$ | $W_s$ | $W_t$ | $(W_s+W_t)/I$ | $(W_s+W_t)/W_\text{least}$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Guided, bounce elsewhere | 1.8 | 1 | 1 | 0.55 | 292 | 491 | 1420 ± 40 | 2100 |
| Guided, bounce elsewhere | 1.8 | 1 | 2 | 0.86 | 477 | 805 | 1500 ± 20 | 2200 |
| Guided, bounce elsewhere | 1.8 | 1 | 3 | 0.87 | 623 | 1056 | 1940 ± 20 | 2800 |
| Guided, bounce elsewhere | 1 | 1 | 2 | 0.69 | 330 | 595 | 1340 ± 20 | 1900 |
| Push | 1 | 2.5 | 1 | 0.34 | 103 | 47 | 440 ± 20 | 630 |
| Push | 1 | 2.5 | 2 | 0.60 | 264 | 116 | 640 ± 10 | 920 |
| Push | 1 | 2.5 | 3 | 0.62 | 393 | 171 | 920 ± 10 | 1300 |

- **Far above the least.** All 73 settings cost at least 470 times $W_\text{least}$. The swimmers wander about until they happen to find an exit, and pay $v/D+L/a^2$ for each unit of length on the way.
- **Push is cheapest here,** because its swimmers spend much of their time pressed against walls, and their circles are wider. Their swimming costs 0.57 of what free swimmers would spend, against 0.93 for the guided rule with exits in the corners.
- **There is a best run length.** Sorting is poor for small $L$, and {eq}`eq-turn-work` grows with $L$. The cheapest of five values with two boxes is 5 to 10 for guided swimmers (990 and 1000 per bit), and 25 for push (640).
- **There is a best speed.** Swimming costs less if it is slow, but diffusion then blurs the sorting. Of six speeds, a quarter of the usual one is best, with 1040 per bit for the guided rule and 400 for push.
- **Good sorting costs more per bit.** If $L$ and the speed can be chosen and at least 0.8 bits are wanted, the guided rule needs 1000 per bit and push 1660, with one-way doors. With plain holes and the usual speed, push reaches 0.73 bits for 710 per bit.
- **A closed device goes on paying.** With push and plain holes it holds 0.8 bits after about 1000 $k_BT$, and then spends 13 per unit of length only to stay as it is. A state that is not in equilibrium has to be kept up.

With strong diffusion, at 1/8 of the usual speed, swimmers with the guided rule spend slightly *more* than free ones. Walls that have just turned a swimmer also push it ahead.

**How exact this is.** With half the step and another seed, the work per bit was up to 13% lower in the 18 settings tested, and $I$ changed by up to 0.05. The order of the devices stayed the same.

**What is left open.** Real swimmers need far more than {eq}`eq-swim-work`. In *E. coli*, about 2% of the power of the motors drives the cell forward ([Chattopadhyay and others](#ref-chattopadhyay)). Swimmers do not meet here, so the cost in a crowd is not known.

We have not found this cost elsewhere, but the search was short. [Sandford, Seeto and Grosberg](#ref-sandford) worked out what sorting costs for devices that make mistakes.

## Run it

```sh
uv run python -m cases.sorting_cost
```

Code: {src}`cases/sorting_cost.py`.
