# Free diffusion

**Question.** How far does a Brownian particle get in a time $t$?

## Model

No force and no walls, in two dimensions:

$$
\dot{\mathbf r} = \sqrt{2D}\,\boldsymbol\xi(t), \qquad \mathbf r(0)=\mathbf 0 .
$$

## Theory

The position is a sum of independent random kicks. Along one axis,

$$
\langle x^2(t)\rangle = 2D\int_0^t\!\!\int_0^t \langle\xi(s)\,\xi(s')\rangle\,\mathrm ds\,\mathrm ds' = 2Dt .
$$

Each axis contributes the same amount, so in two dimensions the mean squared displacement is

$$
\langle r^2(t)\rangle = 4Dt .
$$ (eq-free-msd)

A sum of normally distributed kicks is itself normal. The density along $x$ is therefore

$$
p(x,t) = \frac{1}{\sqrt{4\pi Dt}}\,\exp\!\left(-\frac{x^2}{4Dt}\right),
$$

which solves the diffusion equation $\partial_t p = D\,\partial_x^2 p$.

## Measuring $D$

The program fits a line through the origin to the measured mean squared displacements $M(t_i)$. Least
squares gives

$$
\hat D = \frac14\,\frac{\sum_i t_i\,M(t_i)}{\sum_i t_i^2} .
$$

Points along one path are correlated, so the scatter around the line would understate the error. The
program instead repeats the fit for 20 separate groups of particles and uses the spread between them.

## Result

![Free diffusion](../../results/free_diffusion.png)

With 5,000 particles the fit gives $\hat D = 0.00498 \pm 0.00004$, against the input 0.005. The final
positions follow the Gaussian.

## Run it

```sh
uv run python -m cases.free_diffusion
```

Code: {src}`cases/free_diffusion.py`. Reading: [Berg](#ref-berg), [Reif](#ref-reif).
