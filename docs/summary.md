[Home](../README.md) | Previous: [Studies](studies.md) | Next: [Free motion](free-motion.md)

# What the studies found

One finding for each of the 44 studies, and what it rests on. "Formula" means that the simulation was compared with a theoretical result. The others explore questions for which we have none, and rest on repeats with
smaller steps and other random numbers, and on tests against special cases. None of this has been reviewed by others.

## In short

- **The simulation can be trusted for simple cases.** It agrees with the formulas for diffusion, traps, barriers, work and entropy.
- **Walls decide how fast swimmers find an exit.** They guide swimmers and trap them. If only the wall with the exit holds swimmers, they get out about 3.5 to 5.5 times faster than with the best rule for all walls, for an exit in the middle of a flat wall. With one curved wall, one rule for all of it can be better.
- **The gain is smaller for real conditions:** about 3 times in a dense crowd, less if the other walls sometimes trap swimmers, and little for swimmers that circle strongly.
- **Boxes can sort swimmers by the way they turn.** Two boxes with exits in the corners give 99% purity or better, if the circles are alike and not too wide. The swimmers spend hundreds to thousands of times the least work for it.

## Textbook studies

| Study | Finding | Rests on |
| --- | --- | --- |
| [Free diffusion](free-motion.md#free-diffusion) | The diffusion constant comes out as 0.00498 ± 0.00004, for an input of 0.005 | Formula |
| [Langevin motion with inertia](free-motion.md#langevin-motion-with-inertia) | Particles move ballistically at first and diffuse later | Formula, within 2 standard errors at both ends |
| [Single-file diffusion](free-motion.md#single-file-diffusion) | Particles that cannot pass each other spread as `sqrt(t)`, and never forget how they started | Formula |
| [First passage](walls-and-gates.md#first-passage) | Looking only at the ends of steps misses arrivals. A correction for the path in between repairs this | Formula |
| [Closed box](walls-and-gates.md#closed-box) | The density evens out, and its longest wave fades last | Formula |
| [Gate width](walls-and-gates.md#gate-width) | A gate half as wide delays escape only by about a quarter. Coarse steps make escape too slow | Formula, 1 to 12% too long at the smallest step |
| [Constant drift](forces.md#constant-drift) | Falling particles settle to an exponential, as air does | Formula |
| [Harmonic trap](forces.md#harmonic-trap) | The spread settles where kicks and spring balance | Formula |
| [Double well](forces.md#double-well) | The time to cross a barrier grows exponentially with its height. Kramers' formula is still 8% off at 6 kT | Formula |
| [Barrier crossing with inertia](forces.md#barrier-crossing-with-inertia) | Crossing is fastest at medium friction | Formula, within 2.4 standard errors |
| [Jarzynski equality](forces.md#jarzynski-equality) | Fast pulls give the exact free energy, unless they waste too much work | Formula |
| [Tilted washboard](forces.md#tilted-washboard) | Near the critical tilt, bumps make particles spread up to 10 times faster at the heights tried | Formula, within 2.5 standard errors |
| [Entropy and information](forces.md#entropy-and-information) | A single path can lose entropy, but rarely. Erasing a bit needs `kT ln 2` of work, and more if done fast | Formula |
| [Information engine](forces.md#information-engine) | Knowing where a particle is can pay for work, up to `kT` times the information, but only if it is used slowly | Formula, within 2.5 standard errors |
| [The price of precision](forces.md#the-price-of-precision) | A relative error `e` costs at least `2 kT / e^2` of energy, and bumps make it dearer. With inertia, short trips are cheaper | Formula, within 2.9 standard errors; no exception found to a published conjecture |
| [Seeing irreversibility](forces.md#seeing-irreversibility) | A particle that is hotter along one axis circles for ever. Being sure of it costs entropy, at least `8 k` for two standard deviations, and a least time | Formula, within 3.7 standard errors |

## Swimmers leaving a chamber

| Study | Finding | Rests on |
| --- | --- | --- |
| [Self-propelled particles](active-motion.md#self-propelled-particles) | Swimming speeds up escape by up to 3.5 times, but far less than an effective diffusion constant predicts if runs are long | Formula for free motion |
| [Best turning rate](active-motion.md#best-turning-rate) | There is a best turning rate if swimmers push on walls, but none if they bounce | Simulation; known from others |
| [Wall sliding](active-motion.md#wall-sliding) | The wall with the exit guides swimmers, and the other walls trap them | Simulation; both effects are known |
| [Guided escape](active-motion.md#guided-escape-and-gate-width) | Holding swimmers only at the exit wall is fastest at every exit width tried | Simulation |
| [Chamber size and shape](active-motion.md#chamber-size-and-shape) | The lead of the guided rule grows with the chamber | Simulation |
| [Best run length](active-motion.md#best-run-length) | For fast swimmers that push, the best run length is about 2.4, a little less than the depth of the box | Simulation |
| [Circular chamber](active-motion.md#circular-chamber) | The best run is about the diameter long, as published. A guiding arc helps, if it is not too long | Formula and published results |
| [Walls between push and bounce](active-motion.md#walls-between-push-and-bounce) | The large gain in a box needs an exit wall that swimmers push on | Simulation |
| [Checks on the guided rule](active-motion.md#checks-on-the-guided-rule) | The gain survives swimmer size, speed and tumbling, but shrinks if the exit is near a corner | Simulation |
| [Without the step size error](active-motion.md#without-the-step-size-error) | With infinitely small steps, the guided rules are 3.5 and 5.4 times faster than the best single rule | Formula for diffusing particles; simulation for swimmers |
| [From box to circle](active-motion.md#from-box-to-circle) | With little diffusion, the flat wall around the exit makes the difference, not the corners | Simulation; a formula explains part of it |
| [Imperfect walls](active-motion.md#imperfect-walls) | The exit wall may fail often, but the other walls must hardly ever trap swimmers | Simulation |
| [Circling swimmers](active-motion.md#circling-swimmers) | Swimmers that circle widely find the exit by sliding along the walls, almost without guiding | Formula for free motion and for the disk without noise |

## Crowds

| Study | Finding | Rests on |
| --- | --- | --- |
| [Crowded swimmers](crowds.md#crowded-swimmers) | The guided rule still wins, by about 3 times when half the floor is covered | Simulation; steps not fully small enough |
| [Why crowds help](crowds.md#why-crowds-help) | Swimmers under single rules leave faster in a crowd, mainly because its pressure shoves them out | Simulation; for push only partly explained |
| [How long the guiding wall must be](crowds.md#how-long-the-guiding-wall-must-be) | The guiding wall has to reach the corners. One-way ridges on it help single swimmers | Simulation; large errors at 50% covered |
| [What holds guided swimmers back](crowds.md#what-holds-guided-swimmers-back) | They lose their time in the queue before the exit wall | Simulation |

## Sorting

[Which sorter when](which-sorter.md) compares the designs and says which one suits which case.

| Study | Finding | Rests on |
| --- | --- | --- |
| [Sorting by turning direction](sorting.md#sorting-by-turning-direction) | An exit off centre lets one kind out sooner, and the wall rule decides which | Simulation |
| [Better sorting](sorting.md#better-sorting) | Two boxes with two exits each sort at 99.6% purity without any timing | Simulation |
| [Sorting in a crowd](sorting.md#sorting-in-a-crowd) | Two boxes still give about 99.5% up to 40% covered, and 98.8% at 50% | Simulation |
| [Sorting circles of mixed sizes](sorting.md#sorting-circles-of-mixed-sizes) | Moderate differences do little harm. Circles wider than half the box spoil it most | Simulation; predicted from single sizes |
| [Sorting with leaky doors](sorting.md#sorting-with-leaky-doors) | Plain holes sort as well as one-way doors. With push walls, a closed device sorts itself | Simulation; explained in a [later study](sorting.md#why-a-closed-device-sorts) |
| [Leaky doors in a crowd](sorting.md#leaky-doors-in-a-crowd) | Plain holes still sort, but with push walls the purity falls from 98% at 10% covered to 77% at 50%. In a dense crowd, guided walls are slower but cleaner | Simulation; guided runs had not settled |
| [Why a closed device sorts](sorting.md#why-a-closed-device-sorts) | Push walls carry swimmers along to their own hole, like a belt that reaches about one circle radius. With holes in the corners, that gives above 99.9% without collisions | Formula for the reach; simulation for the rest |
| [What sorting costs](sorting.md#what-sorting-costs) | Swimmers spend hundreds to thousands of times the least work | Simulation; depends on how entropy is defined |

## Resetting

| Study | Finding | Rests on |
| --- | --- | --- |
| [Stochastic resetting](resetting.md#stochastic-resetting) | Starting over frees swimmers that are stuck at walls, up to 7 times faster. It slows guided ones | Formula |
| [Resetting with a real trip back](resetting.md#resetting-with-a-real-trip-back) | It still helps badly stuck swimmers if they have to swim back | Formula |
| [What resetting costs](resetting.md#what-resetting-costs) | On a line, 10 to 30 kT buy nearly all of the gain. For trapped swimmers, starting over saves energy only if they burn as much at walls as elsewhere | Formula on the line and in a trap; simulation for swimmers |

## How far to trust it

- **Step size.** With finite steps, most escape times come out somewhat too long: typically 5 to 15% in the box. In dense crowds, times changed by up to about 40% between runs with different steps. Comparisons between rules changed less, and their order mostly stayed the same. Each study says how much. For the main cases, steps were [continued to 0](active-motion.md#without-the-step-size-error).
- **Ideal walls and swimmers.** Swimmers are points or disks in two dimensions. They don't stick, stir the fluid or turn each other. Walls follow simple rules, and real ones mix them.
- **New or not.** Many effects are known. The [comparison with published work](active-motion.md#comparison-with-published-work) says which ones we did not find elsewhere, after a short search.

## Still open

- In a crowd, why do guided swimmers that leave the right box nearly always go back to it?
- What explains the rest of the faster escape of pushing swimmers in a crowd?
- What would escape times in crowds be for infinitely small steps?

---

[Home](../README.md) | Previous: [Studies](studies.md) | Next: [Free motion](free-motion.md)
