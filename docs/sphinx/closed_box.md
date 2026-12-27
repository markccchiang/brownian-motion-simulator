# Closed box

**Question.** How does the density even out between two walls?

## Model

Particles start at $x_0$ between reflecting walls at $0$ and $L$ (here $x$ is measured from the left wall):

$$
\frac{\partial p}{\partial t} = D\frac{\partial^2p}{\partial x^2}, \qquad
\left.\frac{\partial p}{\partial x}\right|_{x=0,\,L}=0, \qquad p(x,0)=\delta(x-x_0).
$$

## Theory

**Separate the variables.** With $p=X(x)\,\Theta(t)$, the walls allow only cosine waves that fit the box:

$$
X_n = \cos(k_nx), \qquad k_n=\frac{n\pi}{L}, \qquad \Theta_n = e^{-Dk_n^2t}, \qquad n=0,1,2,\dots
$$

**Match the start.** Expanding $\delta(x-x_0)$ in these waves gives

$$
p(x,t) = \frac1L\left[1+2\sum_{n=1}^\infty \cos(k_nx_0)\cos(k_nx)\,e^{-Dk_n^2t}\right].
$$ (eq-box)

**Slowest wave.** Short waves die out first. The longest one, $n=1$, sets the time to even out:

$$
\tau = \frac{1}{Dk_1^2} = \frac{L^2}{\pi^2D} \approx 182 \quad\text{for } L=3,\ D=0.005 .
$$

The cosine waves are orthogonal, so averaging one wave over the particles isolates its decay:

$$
\left\langle\cos\frac{\pi x}{L}\right\rangle(t) = \cos\frac{\pi x_0}{L}\;e^{-t/\tau}.
$$

This is a sharper test than the density, because it uses every particle and needs no bins.

## Result

![Closed box](../../results/closed_box.png)

The density follows {eq}`eq-box` until it is uniform, and the slowest wave decays exponentially.
After one time constant its average is $0.181\pm0.005$, against 0.184 in theory.

## Run it

```sh
uv run python -m cases.closed_box
```

Code: {src}`cases/closed_box.py`. Reading: [Berg](#ref-berg), [Gardiner](#ref-gardiner).
