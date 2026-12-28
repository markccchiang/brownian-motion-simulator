# Why a closed device sorts

**Question.** In [](sorting_leaks.md), three boxes joined by plain holes keep swimmers sorted if the walls let them slide (push), but not with the guided rule. Why, and does the answer give a better device?

## Model

The closed device of [](sorting_leaks.md): a middle box with two holes of width $w=0.4$ at the heights $\pm c$, each leading to a collecting box. The boxes reach from $-Y$ to $Y$, with $Y=2$. Swimmers move at the speed $v$, turn at the rate $\pm\omega=\pm v/a$, and their heading diffuses with $D_r=v/L$ and $L=25$.
In a crowd they are disks that block each other, as in [](sorting_holes.md).

The middle box and the collecting boxes can now have different rules. The right box of a kind is the one to which the rule of the middle box sends it.

**When a swimmer has changed boxes.** Diffusion takes swimmers back and forth through a hole many times. So a change counts only once the swimmer is 0.5 away from the hole in the new box.

## Theory

**Two steps.** Let $\lambda_r$ and $\lambda_w$ be the rates at which swimmers leave the right and the wrong collecting box, and $q_r$ and $q_w$ the probabilities that they reach the *other* collecting box next, and not the one they came from. The rates of switching in {eq}`eq-switching` of [](sorting_leaks.md) are then $k_a=\lambda_rq_r$ and $k_b=\lambda_wq_w$, so that

$$
\frac{P}{1-P}=\frac{\lambda_w}{\lambda_r}\cdot\frac{q_w}{q_r} .
$$ (eq-why-odds)

The first factor belongs to the collecting boxes, the second to the middle box.

**How far a swimmer slides.** Take a swimmer that pushes on a flat wall. Let $\theta$ be the angle between its heading and the straight way into the wall, which grows at the rate $\omega$. It moves along the wall at the speed $v\sin\theta$, and leaves when it heads along the wall, at $\theta=\pi/2$. Without diffusion, one that starts at $\theta_0$ slides

$$
\ell=\int_{\theta_0}^{\pi/2}\frac{v\sin\theta}{\omega}\,d\theta=a\cos\theta_0 .
$$ (eq-why-slide)

So in the end it has always moved in the same direction, whatever its heading at the start, and never farther than $a$. [](sorting_swimmers.md) used this for one box without noise.

**With random turning,** the mean slide $\ell(\theta)$ from the angle $\theta$ on solves

$$
D_r\,\ell''+\omega\,\ell'+v\sin\theta=0,\qquad \ell\!\left(\tfrac{\pi}{2}\right)=0 ,
$$ (eq-why-ode)

without terms that grow without limit for $\theta\to-\infty$. The solution has the form $A\cos\theta+B\sin\theta+C$. Inserting it gives $B=AD_r/\omega=Aa/L$ from the terms with $\cos\theta$, and $A=a/(1+a^2/L^2)$ from those with $\sin\theta$. The condition at $\pi/2$ gives $C=-B$. So

$$
\ell(\theta_0)=\frac{a}{1+a^2/L^2}\left[\cos\theta_0-\frac aL\,(1-\sin\theta_0)\right].
$$ (eq-why-mean-slide)

**From corner to corner.** A swimmer that slides into a corner is held there until it heads straight into the next wall, $\theta_0=0$. Then it slides along that wall, on average by

$$
\ell_0=\frac{a\,(1-a/L)}{1+a^2/L^2},
$$ (eq-why-corner)

which is $a$ for $L\to\infty$. It can reach a hole on this wall only if that is closer to the corner than about $\ell_0$. With push, this distance to the near edge of the hole is

$$
d_w=Y-c-\frac w2\quad\text{(wrong box)},\qquad d_r=Y+c-\frac w2\quad\text{(right box)} .
$$ (eq-why-distances)

This follows from the direction of the slide. Counterclockwise swimmers go around each box counterclockwise. In the middle box they come down the wall with the holes, and meet the upper hole first, $d_w$ from the corner. That is their right box. In the collecting boxes, the wall with the hole is on the other side, and they go up along it.
In the upper box they have to slide $d_r$ from the lower corner to its hole, but only $d_w$ in the lower one.

For $c=1$, $d_w=0.8$ and $d_r=2.8$. So sorting is expected to fail for circles much smaller than 0.8, where the slide reaches neither hole, and to get a little worse above about 3.3, where $\ell_0>d_r$. For $c=1.8$, $d_w=0$: the hole of the wrong box starts at the corner.

This is an estimate. Swimmers also meet the wall away from the corners and slide on from there, and diffusion moves them.

**The guided rule** lets swimmers slide only on the wall with the holes in the middle box and on the wall opposite the hole in the collecting boxes. A counterclockwise swimmer goes down both. In the middle box it ends up near the lower corner, so its right box is the lower one. There, sliding down the far wall takes it towards the height of its hole, and in the upper box away from it.
So $\lambda_r>\lambda_w$, and the two factors of {eq}`eq-why-odds` work against each other.

## Result

![Why a closed device sorts](../../results/sorting_why.png)

**The two steps,** without collisions. Rates are per distance swum, times 1000:

| Rule | $c$ | $a$ | $1000\,\lambda_r/v$ | $1000\,\lambda_w/v$ | $q_r$ | $q_w$ | $P$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Push | 1 | 2.5 | 15.6 ± 0.1 | 88 ± 3 | 4.8% | 94% | 99.11% ± 0.04% |
| Push | 1.8 | 2.5 | 4.96 ± 0.05 | 190 ± 30 | 0.4% | 93% | 99.99% |
| Push | 1.8 | 1 | 0.76 ± 0.02 | 10.4 ± 0.5 | 0.9% | 90% | 99.93% ± 0.02% |
| Guided, bounce elsewhere | 1.8 | 1 | 3.30 ± 0.05 | 0.68 ± 0.03 | 9.0% | 92% | 68% ± 2% |

- **With push, both factors help.** For $c=1$ they are about 5.6 and 20.
- **With the guided rule they fight.** The middle box sorts by a factor of about 10, but the collecting boxes undo a factor of about 5.

**Size of the circles,** push:

| $a$ | $\ell_0$ | $1000\,\lambda_r/v$, $c=1$ | $1000\,\lambda_w/v$, $c=1$ | $P$, $c=1$ | $P$, $c=1.8$ |
| --- | --- | --- | --- | --- | --- |
| 0.25 | 0.25 | 5.4 | 6.4 | 59% | 94.9% |
| 0.5 | 0.49 | 6.4 | 9.9 | 75% | 99.6% |
| 0.75 | 0.73 | 6.9 | 17 | 90% | 99.9% |
| 1 | 0.96 | 7.5 | 28 | 95.7% | 99.9% |
| 1.5 | 1.40 | 10 | 68 | 98.9% | above 99.9% |
| 2.5 | 2.23 | 16 | 88 | 99.1% | above 99.9% |
| 4 | 3.28 | 20 | 70 | 98.4% | 99.9% |
| 8 | 4.93 | 17 | 41 | 97.9% | 99.7% |

- **The reach explains when it works.** $\lambda_w$ rises steeply where $\ell_0$ passes $d_w=0.8$, though not at one sharp size. Below it, both boxes are left about equally often.
- **Holes in the corners work for all these circles,** since $d_w=0$.

**Swapped rules,** $c=1.8$, $a=1$, $P$:

| Middle box | Collecting: push | Collecting: guided | Collecting: bounce |
| --- | --- | --- | --- |
| Push | 99.9% | 97.2% | 88.1% |
| Guided, bounce elsewhere | 55% | 68% | 92.6% |

- **With bounce in the collecting boxes, only the middle box sorts.** Then $\lambda_r\approx\lambda_w$: 10.4 and 10.6 with a push middle box, 10.1 and 11.8 with a guided one. This repairs the guided device.
- **Push in the collecting boxes** helps a push middle box and ruins a guided one, because it always empties the lower box of counterclockwise swimmers first.

**In a crowd,** $c=1.8$, after a distance of 800. $P$ from mixed and from sorted swimmers at the start:

| Middle, collecting | $a$ | $\phi=0.3$ | $\phi=0.5$ | $1000\,\lambda_r/v$, $\phi=0.5$ | $1000\,\lambda_w/v$ | $q_r$ | $q_w$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Push, push | 2.5 | 96%, 98% | 82%, 89% | 1.8 | 3.3 | 13% | 64% |
| Push, push | 1 | 93%, 99% | 78%, 89% | 1.5 | 3.2 | 12% | 51% |
| Guided, bounce | 1 | 91%, 99% | 85%, 98% | 2.7 | 1.7 | 1.1% | 97% |

- **At $\phi=0.5$ all three beat push with $c=1$,** which gives 76.6% in [](sorting_holes.md). At $\phi=0.3$, where that gives 92.5%, only push with $a=2.5$ is clearly better. The others had not settled.
- **A crowd blocks the sliding.** For push, $\lambda_w$ falls from about 190 to 3.
- **At $\phi=0.5$, guided with bouncing collecting boxes is the best so far.** It had not settled, but {eq}`eq-why-odds` with the measured rates gives 98%.

**How exact this is.** The formula {eq}`eq-why-mean-slide` is tested against simulated swimmers on a flat wall. With half the step and other seeds, $P$ without collisions agreed within about 1 point, or 2 points where it is below 70%. In the crowd, half the step gave the same $P$ within 3 points at the same distance. With run lengths of 10 and 100, push with $c=1.8$ and $a=2.5$ gave 99.8% and above 99.9%, the guided rule 67% and 66%, and guided with bouncing collecting boxes 89.5% and 94.1%.

**What is left open.** The rates are estimated from the slide, not derived. In a crowd, guided swimmers that leave the right box go back to it even more often than without collisions, 99% instead of 91%, and why is not explained.

We have not found this explanation elsewhere, but the search was short. That such particles circulate along walls is known, and [Kant and others](#ref-kant) use it to sort grains.

## Run it

```sh
uv run python -m cases.sorting_why
```

Code: {src}`cases/sorting_why.py`.
