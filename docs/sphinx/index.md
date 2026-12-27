# Brownian motion simulator

The mathematics behind each study: the model, the derivation of its formulas, how the program
solves it, and what came out. Every page has the same layout, so you can read them in any order.
If the subject is new to you, start with [](model.md) and then [](free_diffusion.md). [](applications.md) shows what Brownian motion is good for.

The full tables, checks and commands are in the
{src}`study notes <docs/studies.md>` on GitHub.

:::{toctree}
:caption: Basics
:maxdepth: 1

model
numerics
applications
:::

:::{toctree}
:caption: Textbook studies
:maxdepth: 1

free_diffusion
langevin
single_file
first_passage
closed_box
gate_width
constant_drift
harmonic_trap
double_well
kramers_turnover
jarzynski
washboard
entropy
:::

:::{toctree}
:caption: Self-propelled particles
:maxdepth: 1

self_propelled
turning_rate
wall_sliding
guided_escape
chamber_size
run_length
circular_chamber
wall_angles
guided_checks
box_to_circle
imperfect_walls
circling_swimmers
sorting_swimmers
sorting_chain
crowded_swimmers
crowd_causes
guide_length
crowd_delays
sorting_crowd
sorting_sizes
sorting_leaks
sorting_cost
resetting
resetting_returns
:::

:::{toctree}
:caption: Appendix
:maxdepth: 1

references
:::
