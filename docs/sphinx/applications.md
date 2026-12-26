# Where this is used

The same few equations appear in physics, biology, engineering, finance and computing. This page links real uses to the studies on this site. The sources listed here were
mostly not read in full; [](references.md) says which.

| Field | Use | Study |
| --- | --- | --- |
| Physics | Evidence for atoms | [](free_diffusion.md) |
| Medicine, materials | Measuring the size of small particles | [](free_diffusion.md) |
| Cell biology | How molecules find their targets | [](first_passage.md), [](gate_width.md) |
| Chemistry | Reaction rates | [](double_well.md), [](kramers_turnover.md) |
| Biophysics | Pulling on single molecules | [](harmonic_trap.md), [](jarzynski.md) |
| Chemical engineering | Molecules in narrow pores | [](single_file.md) |
| Electronics | Thermal noise | [](harmonic_trap.md) |
| Finance | Pricing options | [](constant_drift.md) |
| Computing | Image generators | [](harmonic_trap.md), [](langevin.md) |
| Microbiology | Steering bacteria with walls (research) | [](guided_escape.md), [](guide_length.md) |

## Physics: evidence for atoms

[Einstein](#ref-einstein) showed in 1905 that the jiggling of small grains in water reveals the molecules that hit them. The [mean squared displacement](free_diffusion.md) gives $D$, and with the
[Einstein relation](model.md) and Stokes' friction for a sphere of radius $a$ in a fluid of viscosity $\eta$,

$$
D=\frac{kT}{6\pi\eta a} .
$$ (eq-stokes-einstein)

A measured $D$ therefore gives $k$, and with the gas constant also Avogadro's number. Perrin did such experiments from 1908 on. They helped to convince scientists who still doubted that atoms exist, and he received the Nobel Prize in Physics in 1926.

## Measuring small particles

Today {eq}`eq-stokes-einstein` is used the other way round: measure $D$, and find the size. In dynamic light scattering, laser light scattered by the particles flickers faster if they are small. It is a standard
method for proteins, viruses and other particles too small to see ([Stetefeld and others](#ref-stetefeld)). A sphere 100 nm across in water at 25 °C has $D\approx5\times10^{-12}\ \mathrm{m^2/s}$. For other shapes, the result is the size of a sphere that would diffuse equally fast.

## Cell biology: finding a target

**Diffusion is quick over short distances and slow over long ones,** because the time grows as $t\approx x^2/2D$. A small molecule with $D=5\times10^{-10}\ \mathrm{m^2/s}$ needs about 0.4 microseconds for 20 nm, roughly the gap between two nerve
cells at a synapse. For 1 cm it needs about 28 hours. This is one reason why large animals need blood flow.

**Small openings** are found by chance, as in [](gate_width.md). [Schuss, Singer and Holcman](#ref-schuss) apply the same mathematics to ions and molecules in small parts of cells.

**Finding a place on DNA.** Some proteins combine diffusion in the cell with sliding along the DNA ([Berg, Winter and von Hippel](#ref-berg-dna)). [Hammar and others](#ref-hammar) observed this in living bacteria.

## Chemistry: crossing a barrier

Many reactions need a random push over an energy barrier. [Kramers' formula](double_well.md) shows why they speed up so much with temperature: the barrier enters as $e^{-B}$, with $B$ in units of $kT$. [](kramers_turnover.md) shows what the friction of the solvent does.
[Hänggi, Talkner and Borkovec](#ref-hanggi) review the theory. Folding proteins are often described in the same way.

## Biophysics: pulling on single molecules

Optical tweezers hold a small bead with light, which acts as a [harmonic trap](harmonic_trap.md). The jiggling of the bead gives the stiffness $K$ of the trap, because $\langle x^2\rangle=kT/K$ along each axis. The trap can then measure forces on DNA, RNA and motor proteins ([Neuman and Block](#ref-neuman)). The [Jarzynski equality](jarzynski.md) turns such pulls into free energies.

## Chemical engineering: narrow pores

Zeolites are crystals with pores as wide as molecules, used as filters and catalysts. In some, molecules cannot pass each other, and spread as $\sqrt t$, as in [](single_file.md). [Hahn, Kärger and Kukla](#ref-hahn) measured this.

## Electronics: thermal noise

The charge $q$ on a capacitor $C$ with a resistor $R$ follows the equation of the [harmonic trap](harmonic_trap.md), with $R$ as the friction and $1/C$ as the stiffness. So its voltage $u=q/C$ is never quite zero:

$$
R\,\dot q=-\frac qC+\text{noise}\quad\Rightarrow\quad\langle u^2\rangle=\frac{kT}C .
$$ (eq-capacitor)

For 1 pF at 300 K this is about 64 microvolts. Such noise can limit sensitive electronics, for example image sensors. [Johnson](#ref-johnson) measured thermal noise in resistors, and [Nyquist](#ref-nyquist) explained it.

## Finance: pricing options

The model of [Black and Scholes](#ref-black) treats the logarithm of a share price $S$ as Brownian motion with a steady drift, as in [](constant_drift.md) but without a floor:

$$
\mathrm d\ln S=\left(\mu-\tfrac12\sigma^2\right)\mathrm dt+\sigma\,\mathrm dW .
$$ (eq-share-price)

This borrows the mathematics, not the physics. Real prices make large jumps far more often than this predicts, and calm and restless periods come in clusters ([Cont](#ref-cont)).

## Computing: image generators

Diffusion models learn from pictures that are slowly turned into noise ([Sohl-Dickstein and others](#ref-sohl), [Ho, Jain and Abbeel](#ref-ho)). In continuous time each pixel value then moves as in the [harmonic trap](harmonic_trap.md) ([Song and others](#ref-song)):

$$
\mathrm dx=-\tfrac12\beta x\,\mathrm dt+\sqrt\beta\,\mathrm dW .
$$ (eq-diffusion-model)

This is a trap with $\kappa=D=\beta/2$, so the picture is forgotten and only noise of variance 1 is left. The process can be run backwards if one knows how the density of noisy pictures changes from place to place. A neural network learns that, and then turns
fresh noise into a new picture.

## Microbiology: steering bacteria

Bacteria that swim along walls can be steered by the shape of the walls. [Galajda and others](#ref-galajda) gathered them on one side of a row of funnels. This is the closest real relative of [](guided_escape.md) and of the one-way ridges in
[](guide_length.md). The guided walls themselves exist only in the simulations here. Using tiny self-driven particles, for example to deliver drugs, is still mostly research ([Bechinger and others](#ref-bechinger)).
