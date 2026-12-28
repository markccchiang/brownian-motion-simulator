[Home](../README.md) | Previous: [Two-chamber video](video.md) | Next: [Summary](summary.md)

# Studies

What each study found is in the [summary](summary.md). The last column says whether the simulation is compared with a theoretical formula, in full or in part. The other
studies explore questions for which we have none. Their tests compare them with each other and with special cases.

| Study | What it shows | Script | Compared with a formula |
| --- | --- | --- | --- |
| [Free diffusion](free-motion.md#free-diffusion) | Mean squared displacement grows as `4 D t` | `cases.free_diffusion` | Yes |
| [Langevin motion with inertia](free-motion.md#langevin-motion-with-inertia) | Ballistic motion becomes diffusive | `cases.langevin` | Yes |
| [Single-file diffusion](free-motion.md#single-file-diffusion) | Particles that cannot pass each other spread as `sqrt(t)` | `cases.single_file` | Yes |
| [First passage](walls-and-gates.md#first-passage) | Survival near an absorbing boundary | `cases.first_passage` | Yes |
| [Closed box](walls-and-gates.md#closed-box) | Density evens out between walls | `cases.closed_box` | Yes |
| [Gate width](walls-and-gates.md#gate-width) | Escape time from a chamber through a gate | `cases.gate_width` | Yes |
| [Constant drift](forces.md#constant-drift) | Falling particles settle to an exponential | `cases.constant_drift` | Yes |
| [Harmonic trap](forces.md#harmonic-trap) | Spread settles to `kT / k` | `cases.harmonic_trap` | Yes |
| [Double well](forces.md#double-well) | Time to cross a barrier, and Kramers' formula | `cases.double_well` | Yes |
| [Barrier crossing with inertia](forces.md#barrier-crossing-with-inertia) | Crossing is fastest at medium friction | `cases.kramers_turnover` | Yes |
| [Jarzynski equality](forces.md#jarzynski-equality) | The free-energy difference from the work of fast pulls | `cases.jarzynski` | Yes |
| [Tilted washboard](forces.md#tilted-washboard) | Bumps on a slope can make particles spread many times faster | `cases.washboard` | Yes |
| [Entropy and information](forces.md#entropy-and-information) | How entropy grows, and the work needed to erase one bit | `cases.entropy` | Yes |
| [Information engine](forces.md#information-engine) | How much work a measurement can pay for | `cases.information_engine` | Yes |
| [The price of precision](forces.md#the-price-of-precision) | How much energy a regular motion needs, without and with inertia | `cases.precision` | Yes |
| [Seeing irreversibility](forces.md#seeing-irreversibility) | A particle with two temperatures that circles, and how long it takes to see it | `cases.gyrator` | Yes |
| [Self-propelled particles](active-motion.md#self-propelled-particles) | How swimming changes spreading and escape | `cases.self_propelled` | Yes |
| [Best turning rate](active-motion.md#best-turning-rate) | Which turning rate gives the fastest escape, for two wall rules | `cases.turning_rate` | No |
| [Wall sliding](active-motion.md#wall-sliding) | How walls trap swimmers and guide them to the gate | `cases.wall_sliding` | No |
| [Guided escape and gate width](active-motion.md#guided-escape-and-gate-width) | How much guiding walls speed up escape | `cases.guided_escape` | No |
| [Chamber size and shape](active-motion.md#chamber-size-and-shape) | How escape time grows with the chamber | `cases.chamber_size` | No |
| [Best run length](active-motion.md#best-run-length) | Why the best turning rate is not proportional to speed | `cases.run_length` | No |
| [Circular chamber](active-motion.md#circular-chamber) | Swimmers in a circle, against published results, and a guiding arc | `cases.circular_chamber` | Yes |
| [Walls between push and bounce](active-motion.md#walls-between-push-and-bounce) | Walls that swimmers leave at a set angle, as real ones do | `cases.wall_angles` | No |
| [Checks on the guided rule](active-motion.md#checks-on-the-guided-rule) | Swimmer size, exit position, speed and tumbling | `cases.guided_checks` | No |
| [Without the step size error](active-motion.md#without-the-step-size-error) | Escape times and gains continued to infinitely small steps | `cases.zero_step` | Yes |
| [From box to circle](active-motion.md#from-box-to-circle) | Why the guided rule wins in a box but not in a circle | `cases.box_to_circle` | Yes |
| [Imperfect walls](active-motion.md#imperfect-walls) | How much of the gain survives when walls hold or turn away swimmers only some of the time | `cases.imperfect_walls` | No |
| [Circling swimmers](active-motion.md#circling-swimmers) | How swimmers that turn steadily find the exit, against published results, and how much of the gain is left | `cases.circling_swimmers` | Yes |
| [Sorting by turning direction](sorting.md#sorting-by-turning-direction) | How an exit off centre separates swimmers that turn left from those that turn right | `cases.sorting_swimmers` | No |
| [Better sorting](sorting.md#better-sorting) | How cleanly several boxes in a row, or two exits, sort them | `cases.sorting_chain` | No |
| [Crowded swimmers](crowds.md#crowded-swimmers) | How much of the gain is left when swimmers block each other | `cases.crowded_swimmers` | No |
| [Why crowds help](crowds.md#why-crowds-help) | Why swimmers leave faster in a crowd, by switching off its effects one by one | `cases.crowd_causes` | No |
| [How long the guiding wall must be](crowds.md#how-long-the-guiding-wall-must-be) | Why the guiding wall has to reach the corners, and one-way ridges that make it better | `cases.guide_length` | No |
| [What holds guided swimmers back](crowds.md#what-holds-guided-swimmers-back) | Where guided swimmers lose time in a crowd, and which abilities would help | `cases.crowd_delays` | No |
| [Sorting in a crowd](sorting.md#sorting-in-a-crowd) | Whether boxes in a row still sort swimmers that block each other | `cases.sorting_crowd` | No |
| [Sorting circles of mixed sizes](sorting.md#sorting-circles-of-mixed-sizes) | How well boxes in a row sort swimmers whose circles differ in size | `cases.sorting_sizes` | No |
| [Sorting with leaky doors](sorting.md#sorting-with-leaky-doors) | Why boxes in a row sort without one-way doors, and a closed device that keeps itself sorted | `cases.sorting_leaks` | No |
| [Leaky doors in a crowd](sorting.md#leaky-doors-in-a-crowd) | Whether a closed device with plain holes still sorts swimmers that block each other | `cases.sorting_holes` | No |
| [Why a closed device sorts](sorting.md#why-a-closed-device-sorts) | Why push walls correct sorting mistakes and guided ones do not, and better designs | `cases.sorting_why` | Yes |
| [What sorting costs](sorting.md#what-sorting-costs) | The entropy removed by sorting, against the work that swimmers spend | `cases.sorting_cost` | No |
| [Stochastic resetting](resetting.md#stochastic-resetting) | How starting over at random times shortens a search, on a line and for swimmers in the box | `cases.resetting` | Yes |
| [Resetting with a real trip back](resetting.md#resetting-with-a-real-trip-back) | How much of the gain is left if going back takes time | `cases.resetting_returns` | Yes |
| [What resetting costs](resetting.md#what-resetting-costs) | The work needed to start over, on a line, in a trap and for swimmers | `cases.resetting_cost` | Yes |

## Running a study

Run them from the project folder, for example:

```sh
uv run python -m cases.free_diffusion
```

`cases.gate_width`, `cases.double_well`, `cases.self_propelled`, `cases.turning_rate`,
`cases.wall_sliding`, `cases.guided_escape`, `cases.chamber_size`, `cases.run_length`,
`cases.circular_chamber`, `cases.wall_angles`, `cases.imperfect_walls`, `cases.circling_swimmers`, `cases.sorting_swimmers`, `cases.sorting_chain`, `cases.guide_length`, `cases.resetting`, `cases.resetting_returns`, `cases.single_file`, `cases.washboard`, `cases.precision`, `cases.gyrator` and `cases.kramers_turnover` use several CPU cores and take up to about
90 seconds. `cases.guided_checks`, `cases.sorting_sizes` and `cases.sorting_leaks` take up to three minutes, `cases.box_to_circle` and `cases.crowd_causes` up to four and `cases.crowded_swimmers` and `cases.sorting_crowd` up to five. `cases.sorting_holes` takes longest, about 17 minutes, and `cases.sorting_why` about six. `cases.crowd_delays`, `cases.sorting_cost` and `cases.sorting_choice`, which makes the figure of [which sorter when](which-sorter.md), take about two minutes, `cases.zero_step` about two and a half, and `cases.jarzynski` and `cases.entropy` about 40 seconds. `cases.information_engine` and `cases.resetting_cost` take about 25 seconds. The others take a few seconds.

All studies accept `--particles`, `--diffusion`, `--seed` and `--output-dir`. Add
`--help` to see the rest.

## Results

Each study saves a plot and CSV files in `results/`, replacing those of the last run.
The CSV files start with the parameters and seed used, and list standard errors for
averaged results.

## Units and time steps

A particle with diffusion constant `D` moves by a normally distributed amount with
standard deviation `sigma = sqrt(2 D dt)` along each axis in a time step `dt`. The
default `D = 0.005` with `dt = 1` gives the video's `sigma = 0.1`.

Finite time steps cause errors in some studies. Where they matter, the study's section
says how large they are.

---

[Home](../README.md) | Previous: [Two-chamber video](video.md) | Next: [Summary](summary.md)
