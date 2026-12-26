# Circling swimmers

**Question.** Many swimmers, such as *E. coli* near a surface, go round in circles instead of swimming straight. Does the guided
rule still win for them?

## Model

The heading of the swimmer in {eq}`eq-abp` of [](self_propelled.md) also turns at a steady rate $\omega$:

$$
\dot{\mathbf r}=v\,(\cos\theta,\ \sin\theta)+\sqrt{2D}\,\boldsymbol\xi(t),\qquad
\dot\theta=\omega+\sqrt{2D_r}\,\xi_\theta(t).
$$ (eq-circling)

Without noise it moves on a circle of radius

$$
a=\frac v\omega .
$$

For $\omega>0$ it turns counterclockwise.

## Theory: free motion

The heading changes by $\omega t$ plus a normal random part, so the direction is forgotten as before but also oscillates:

$$
\langle\mathbf e(0)\cdot\mathbf e(t)\rangle=e^{-D_rt}\cos\omega t .
$$

The long-time diffusion constant is $D$ plus half the time integral of $v^2$ times this:

$$
D'=D+\frac{v^2}2\int_0^\infty e^{-D_rt}\cos\omega t\,\mathrm dt=D+\frac{v^2}{2}\,\frac{D_r}{D_r^2+\omega^2} .
$$ (eq-circling-d)

For $\omega=0$ this is {eq}`eq-active-d` in [](self_propelled.md). Faster circling always lowers it. The full mean squared
displacement is given by [van Teeffelen and Löwen](#ref-teeffelen), and the simulation agrees with it.

## Theory: push in a circular chamber

Take a chamber of radius $R$ and a swimmer without noise that pushes on its wall. Let $\psi$ be its position along the wall, as an
angle, and $\alpha=\theta-\psi$ the angle between its heading and the direction straight into the wall. The wall takes away the
part $v\cos\alpha$ of its motion, and the part along the wall is left:

$$
\dot\psi=\frac vR\sin\alpha,\qquad
\dot\alpha=\omega-\frac vR\sin\alpha .
$$ (eq-slide-circle)

**Below $\omega R/v=1$ it never leaves the wall.** The second equation has a steady solution

$$
\sin\alpha^*=\frac{\omega R}v=\frac Ra .
$$ (eq-steady)

It is stable for $0<\alpha^*<\pi/2$: if $\alpha$ is a little too large, $\dot\alpha<0$. The swimmer then slides around the wall
at the rate $\dot\psi=\omega$, always the same way, and makes one lap in the time $2\pi/\omega$. If $\omega R/v>1$, there is no steady solution. The heading turns
past the wall, and the swimmer leaves and circles inside.

**Mean escape time.** Use $R/v$ as the unit of time and write $q=\omega R/v$. The swimmer starts at the centre.

*Reaching the wall.* Its path is an arc of radius $1/q$, and the wall is a chord of length 1 away. An arc that turns by an angle
$\beta$ has the chord $(2/q)\sin(\beta/2)$. So

$$
\beta=2\alpha_0,\qquad \alpha_0=\arcsin\frac q2,\qquad t_0=\frac{2\alpha_0}q .
$$

The chord points halfway between the first and last heading, so the swimmer meets the wall at the angle $\alpha_0$.

*Sliding to the exit.* Adding the two equations in {eq}`eq-slide-circle` gives $\dot\psi+\dot\alpha=q$. The time to slide through an angle
$\Psi$, from $\alpha_0$ to nearly $\alpha^*$, is therefore

$$
t_1=\frac{\Psi+\alpha^*-\alpha_0}q .
$$

*Averaging.* The exit has the angle $\varepsilon$. A share $\varepsilon/2\pi$ of the swimmers reaches it directly. For the others $\Psi$ is
evenly spread from 0 to $2\pi-\varepsilon$, with mean $\pi-\varepsilon/2$. Together,

$$
T\,\frac vR=\frac{2\alpha_0}q+\left(1-\frac{\varepsilon}{2\pi}\right)\frac{\pi-\varepsilon/2+\arcsin q-\alpha_0}q,
\qquad q=\frac{\omega R}v<1 .
$$ (eq-circling-t)

The main part is $\pi/\omega$, half a lap. So faster circling helps until $q$ gets close to 1. With noise,
swimmers fall off the wall before that, and the best $q$ is lower.

**What is approximate.** The formula takes $\alpha$ to have settled when the swimmer reaches the exit. That fails for those that meet the wall just before the exit, and close to $q=1$,
where it settles slowly. There the formula is too long, by 4% at $q=0.9$.

[Upadhyaya and Akella](#ref-upadhyaya) found the best $q\approx0.8$ in simulations and explained why it lies below 1.
We worked out {eq}`eq-circling-t` here and have not found it in the papers read.

## Theory: push in a box

Against a flat wall nothing balances $\omega$, so $\dot\alpha=\omega$ and the swimmer always leaves.

1. It leaves when its heading is along the wall. From then on it moves on a circle that touches the wall there.
2. Say it leaves at a distance $d<a$ from the corner ahead. It has turned by $\beta$ when it hits the next wall, where $\sin\beta=d/a$, at a distance $a(1-\cos\beta)$ from the corner.
3. It slides along that wall until its heading is along it, while the heading turns by $\pi/2-\beta$. That covers

   $$
   \int_{0}^{\pi/2-\beta}a\cos\gamma\,\mathrm d\gamma=a\cos\beta .
   $$

4. So it leaves the next wall at a distance $a(1-\cos\beta)+a\cos\beta=a$ from the corner, whatever $d$ was.

If the wall has the length $L>a$, the distance left is $L-a$. The swimmer reaches the following wall only if this is less than $a$:

$$
a>\frac L2 .
$$ (eq-orbit)

If this holds for all walls, it goes around the box forever, and its heading makes one turn per lap. A lap again takes $2\pi/\omega$, and

$$
vT\approx\pi a+\text{a few lengths to reach the wall and settle}.
$$ (eq-lap)

The walls here are 3 and 4 long, so $a$ must be above 2. In smaller circles the swimmer ends up going around in one place, and only noise
moves it on.

The tests confirm {eq}`eq-orbit`: without noise, swimmers end up touching all four walls for $a=2.2$, two for $a=1.7$ and none for $a=1.4$. With almost no noise, $vT-\pi a$ was
3.4 to 4.5 for $a$ from 2.3 to 8.

## Result

![Circling swimmers](../../results/circling_swimmers.png)

*Left:* circular chamber, in units of $R/v$. The noise is that of Upadhyaya and Akella. *Middle and right:* box, with the gain
$G$ defined in {eq}`eq-gain` of [](guided_checks.md).

| Radius $a$ | Push, $vT$ | Guided, bounce elsewhere | Guided, 45° elsewhere | $G$ |
| --- | --- | --- | --- | --- |
| Straight | 46.8 | 11.8 | 7.8 | 3.8, 5.7 |
| 8 | 31.9 | 12.6 | 8.7 | 2.5, 3.7 |
| 4 | 20.3 | 11.9 | 14.2 | 1.7, 1.4 |
| 2.5 | 18.4 | 13.7 | 15.8 | 1.3, 1.2 |
| 2 | 19.7 | 15.5 | 18.8 | 1.3, 1.0 |
| 1 | 46.3 | 26.0 | 27.8 | 1.8, 1.7 |
| 0.5 | 74.6 | 54.1 | 53.8 | 1.1, 1.1 |

- **Circling rescues push.** Its weakness was that swimmers get stuck at the walls. Circling carries them around the walls to the exit, and
  makes push 2.5 times faster.
- **So little is left for the guided rule to improve.** Its gain falls from 5.7 to about 1.3 when the circle is about as large as the box.
- **Small circles are slow under every rule**, because swimmers no longer follow the walls. This starts near $a=2$, as {eq}`eq-orbit` says.
- **The box behaves like the circular chamber** in this respect: both have a best circling rate, set by the size of the chamber.
- **Noise matters.** At $a=2.5$, push takes 18.4, against 11.4 with almost no noise.

Half the step and another seed changed the times by up to 16% and the gains by up to about 15%, or 21% at $a=0.5$, where the rules differ
too little to rank them.

## Run it

```sh
uv run python -m cases.circling_swimmers
```

Code: {src}`cases/circling_swimmers.py`. Reading: [Upadhyaya and Akella](#ref-upadhyaya), [Iyaniwura and others](#ref-iyaniwura),
[van Teeffelen and Löwen](#ref-teeffelen), [Lauga and others](#ref-lauga).
