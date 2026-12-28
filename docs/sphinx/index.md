# Brownian motion simulator

The mathematics behind each study: the model, the derivation of its formulas, how the program
solves it, and what came out. Every page has the same layout, so you can read them in any order.
If the subject is new to you, start with [](model.md) and then [](free_diffusion.md). [](applications.md) shows what Brownian motion is good for.

The main finding of each study is in the {src}`summary <docs/summary.md>` on GitHub, and the full tables, checks and commands in the
{src}`study notes <docs/studies.md>`. The sorting designs are compared in {src}`which sorter when <docs/which-sorter.md>`.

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
information_engine
precision
gyrator
:::

:::{toctree}
:caption: Swimmers leaving a chamber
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
zero_step
box_to_circle
imperfect_walls
circling_swimmers
:::

:::{toctree}
:caption: Crowds
:maxdepth: 1

crowded_swimmers
crowd_causes
guide_length
crowd_delays
:::

:::{toctree}
:caption: Sorting
:maxdepth: 1

sorting_swimmers
sorting_chain
sorting_crowd
sorting_sizes
sorting_leaks
sorting_holes
sorting_why
sorting_cost
:::

:::{toctree}
:caption: Resetting
:maxdepth: 1

resetting
resetting_returns
resetting_cost
:::

:::{toctree}
:caption: Appendix
:maxdepth: 1

references
:::
