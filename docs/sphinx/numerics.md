# How the programs work

## Time steps

Most programs replace the Langevin equation by small steps (the Euler–Maruyama method). A few studies use more exact steps, or none, and their pages say so.

$$
\mathbf r_{n+1} = \mathbf r_n + \frac{\mathbf F(\mathbf r_n)}{\gamma}\,\Delta t + \sigma\,\mathbf N_n,
\qquad \sigma = \sqrt{2D\,\Delta t},
$$ (eq-euler)

where each component of $\mathbf N_n$ is a fresh random number from the standard normal distribution.
Without forces or walls this is exact for any $\Delta t$. Otherwise it carries an error that shrinks with
the step. Where it matters, the page of the study or its {src}`notes <docs/studies.md>` say how large it is.

## Reflecting walls

A particle that ends a step beyond a wall is mirrored back inside. For a wall at $x=a$,

$$
x \to 2a - x .
$$

At the dividing wall, the program finds the height $y^*$ at which the straight path from
$(x_0,y_0)$ to $(x_1,y_1)$ meets the wall at $x=x_w$,

$$
y^* = y_0 + \frac{x_w-x_0}{x_1-x_0}\,(y_1-y_0),
$$

and lets the particle through only if $y^*$ lies inside the gate.

## Swimming

Self-propelled particles also move by $v\,\Delta t$ along their heading. Half of the random turn comes
before the move and half after it:

$$
\begin{aligned}
\theta_{n+1/2} &= \theta_n + \sqrt{D_r\,\Delta t}\;N, \\
\mathbf r_{n+1} &= \mathbf r_n + v\,\Delta t\,(\cos\theta_{n+1/2},\ \sin\theta_{n+1/2}) + \sigma\,\mathbf N, \\
\theta_{n+1} &= \theta_{n+1/2} + \sqrt{D_r\,\Delta t}\;N' .
\end{aligned}
$$

The two half turns have a total variance of $2D_r\,\Delta t$, as they should.

## Error bars

For $n$ independent particles with values $x_i$, the programs report the mean and its standard error,

$$
\bar x = \frac1n\sum_i x_i, \qquad
s_{\bar x} = \sqrt{\frac{1}{n(n-1)}\sum_i (x_i-\bar x)^2} .
$$ (eq-error)

Error bars cover this statistical error only, not the error from the time step.

Escape times are often close to exponentially distributed, with a standard deviation about equal to the
mean. The relative error is then about $1/\sqrt n$: about 2% for 2,500 particles.

The code is in {src}`simulation.py` (motion and walls) and {src}`analysis.py` (formulas and errors).
