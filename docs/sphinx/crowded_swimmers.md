# Crowded swimmers

**Question.** In all studies so far, swimmers pass through each other. The guided rule brings many of them to the same wall. Does it still win
when they block each other?

## Model

Swimmers are disks of radius $R$ that follow {eq}`eq-abp` in [](self_propelled.md), with walls as in [](guided_checks.md). There are $N$ of
them in the chamber of area $A$, and they cover the share

$$
\phi=\frac{N\pi R^2}{A} .
$$ (eq-coverage)

**Collisions.** Disks cannot overlap. After each step, two disks at a distance $d<2R$ are moved apart along the line between them, each
by half the overlap:

$$
\Delta\mathbf r_1=-\Delta\mathbf r_2=\left(R-\frac d2\right)\frac{\mathbf r_1-\mathbf r_2}{d} .
$$ (eq-push-apart)

This can create new overlaps, so it is repeated up to eight times. Collisions do not turn the heading, and there is no friction or attraction.

**A constant crowd.** If swimmers left for good, the crowd would thin out during the run. So each one that leaves is put back at a random free place, with a
random heading. If $J$ swimmers leave per unit of time, each of them escapes at the rate $J/N$, and the mean escape time is

$$
T=\frac NJ .
$$ (eq-little)

For swimmers that don't meet, this is the same mean time as before, since each return is a fresh start. The tests check this. The first fifth of each run is
left out, while the crowd settles.

## Theory: an exit packed full

How many swimmers can leave at most? Disks can be packed to cover at most the share $\phi_\text{max}=\pi/\sqrt{12}=0.907$, which is
$\phi_\text{max}/\pi R^2$ disks per area. If they pass an exit of width $w$ at their own speed $v$, then

$$
J_\text{full}=\frac{\phi_\text{max}}{\pi R^2}\,w\,v .
$$

With {eq}`eq-coverage` and {eq}`eq-little`, the radius drops out:

$$
vT_\text{full}=\frac{\phi A}{\phi_\text{max}\,w} .
$$ (eq-full)

This is an estimate, not a strict limit. Swimmers behind can push those in front, which then move faster than $v$. Swimmers nearly as wide as the exit
cannot fill it either.

## Result

![Crowded swimmers](../../results/crowded_swimmers.png)

For $R=0.1$, $w=0.4$ and $A=12$, with each rule at the better of two run lengths:

| $\phi$ | Push, $vT$ | Guided, bounce elsewhere | Guided, 45° elsewhere | $vT_\text{full}$ | $G$ |
| --- | --- | --- | --- | --- | --- |
| Don't meet | 65.8 | 13.8 | 8.6 | | 4.8, 7.6 |
| 0.1 | 65.2 | 16.5 | 10.6 | 3.3 | 3.9, 6.2 |
| 0.2 | 54.9 | 15.5 | 11.4 | 6.6 | 3.5, 4.8 |
| 0.35 | 50.9 | 16.3 | 11.8 | 11.6 | 3.1, 4.3 |
| 0.5 | 41.5 | 16.1 | 12.8 | 16.5 | 2.6, 3.3 |

- **The guided rule still wins in a crowd.** Its gain {eq}`eq-gain` falls from 7.6 to about 3.
- **It nearly fills the exit.** From about $\phi=0.35$ on, the faster guided rule is close to {eq}`eq-full`. Then the exit sets the time, and no wall
  rule could do much better.
- **Push gets faster in a crowd**, probably because swimmers knock each other off the walls. This was not tested separately.
- **No lasting blockage** was seen, even for $R=0.18$, where swimmers leave one at a time.

**How exact this is.** With half the step and another seed, the faster guided rule took up to 13% longer, and 27% at $\phi=0.35$, where a different run length was chosen.
In dense crowds the gains given are therefore a little too high. The slow single rules changed by up to 36%, because few of their swimmers leave.

Crowding of swimmers at walls is known ([Yang and others](#ref-yang)), and so is clogging of narrow openings
([Caprini and others](#ref-clogging), and [Brun-Cosme-Bruny and others](#ref-brun) in experiments with algae). We have not found a comparison
of wall rules in a crowd.

## Run it

```sh
uv run python -m cases.crowded_swimmers
```

Code: {src}`cases/crowded_swimmers.py`.
