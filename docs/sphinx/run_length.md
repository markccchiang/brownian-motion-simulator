# Best run length

**Question.** Under push, why does the best turning rate rise only as $v^{0.6}$?

## Theory: scaling

**Rescale the lengths.** Measure lengths in units of the depth $L$, and times in units of $L/v$. Then {eq}`eq-abp` in [](self_propelled.md)
becomes

$$
\dot{\mathbf r} = \mathbf e+\sqrt{\frac{2}{\mathrm{Pe}}}\;\boldsymbol\xi, \qquad
\dot\theta=\sqrt{\frac{2L}{\ell}}\;\xi_\theta, \qquad
\mathrm{Pe}=\frac{vL}{D}, \quad \ell=\frac{v}{D_r} .
$$

The Péclet number $\mathrm{Pe}$ compares swimming with diffusion. For a chamber of fixed shape, the escape time can
depend only on these two numbers:

$$
\frac{vT}{L} = f\!\left(\mathrm{Pe},\ \frac{\ell}{L}\right).
$$ (eq-scaling)

**Fast swimmers.** For large $\mathrm{Pe}$ diffusion drops out, and $vT/L$ depends on $\ell/L$ alone. The best value
of $\ell/L$ is then a fixed number, so

$$
\ell^*=\text{constant} \quad\Longleftrightarrow\quad D_r^*\propto v .
$$

A power below 1 must therefore come from ordinary diffusion.

**A check.** {eq}`eq-scaling` also says that doubling all lengths at fixed $D$ and $\ell/L$ is the same as doubling
the speed, with times 4 times longer. The tests check this.

## Result

![Best run length](../../results/run_length.png)

| $v$ | $\mathrm{Pe}$ | Best $D_r$ | Best run length $\ell^*$ |
| --- | --- | --- | --- |
| 0.02 | 12 | 0.019 | 1.0 |
| 0.08 | 48 | 0.044 | 1.8 |
| 0.32 | 192 | 0.143 | 2.2 |
| 0.64 | 384 | 0.252 | 2.5 |
| 1.28 | 768 | 0.526 | 2.4 |

**The best run length levels off at about 2.4,** a little less than the depth of 3. So $v^{0.6}$ is not a law of its
own. It describes the range where diffusion still shortens the best run. The curves of $vT$ for the fastest swimmers
fall on top of each other, as {eq}`eq-scaling` requires.

The minimum is shallow. A repeat with half the step also levels off, at 2.2 to 2.6, but single values shift by up to
about 17%.

## Run it

```sh
uv run python -m cases.run_length
```

Code: {src}`cases/run_length.py`.
