[Home](../README.md) | Previous: [Crowds](crowds.md) | Next: [Resetting](resetting.md)

# Sorting

Boxes that separate swimmers that circle clockwise from those that circle counterclockwise. The wall rules are explained [here](active-motion.md#the-wall-rules). To choose between the designs, see [which sorter when](which-sorter.md).

## Sorting by turning direction

```sh
uv run python -m cases.sorting_swimmers     # uses most CPU cores for about a minute
```

If the exit is not in the middle, swimmers that circle counterclockwise and clockwise are no longer equal. Can a plain
box sort them? The exit is on the left wall, and here its centre is 1 above the middle, halfway to the upper corner.
All swimmers have a run length of 25.

![Sorting by turning direction](../results/sorting_swimmers.png)

`v` times the mean escape time, with the ratio of the two:

| Rule | Radius of the circle | Counterclockwise | Clockwise | Clockwise / counterclockwise |
| --- | --- | --- | --- | --- |
| Push | 2.5 | 14.8 ± 0.2 | 39.3 ± 0.8 | 2.66 ± 0.07 |
| Push | 1 | 46.4 ± 1.1 | 89.6 ± 2.1 | 1.93 ± 0.06 |
| Bounce | 1 | 60.8 ± 1.3 | 60.9 ± 1.3 | 1.00 ± 0.03 |
| Lines up | 2.5 | 27.5 ± 0.6 | 86.5 ± 1.9 | 3.14 ± 0.10 |
| Guided, bounce elsewhere | 2.5 | 22.3 ± 0.5 | 12.4 ± 0.2 | 0.56 ± 0.02 |
| Guided, bounce elsewhere | 1 | 94.2 ± 2.1 | 16.6 ± 0.3 | 0.18 ± 0.01 |
| Guided, 45° elsewhere | 1 | 81.2 ± 1.9 | 19.4 ± 0.4 | 0.24 ± 0.01 |

**The wall rule decides which kind leaves first.** With push and lining up it is the counterclockwise swimmers, with the
guided rules the clockwise ones. Bounce hardly sorts at all. With the exit in the middle there is no difference, as there must not
be.

**Why push favours one kind.** Counterclockwise swimmers go around the box counterclockwise, so they come down the
exit wall from the upper corner. Without noise they leave the wall at a distance of one circle radius from that corner. The exit is close to it, so they
reach it. Clockwise swimmers come up from the lower corner and often leave the wall too early. Without noise, only the
counterclockwise ones can get out this way if the radius is between 2 and 2.8, and the tests confirm it.

**Why the guided rule favours the other.** A counterclockwise swimmer that pushes on the exit wall ends up heading
down. At the lower corner the bottom wall turns it back up, and its circling brings it back to the exit wall. So it is caught there. With the
exit closed and a radius of 1, 40% of the counterclockwise swimmers were in the lower 1 x 1 corner and 2% in the upper one, against
8% each if spread evenly. For clockwise ones it is the upper corner, next to the exit.

**A large ratio does not mean clean sorting.** Start with equal numbers, use the guided rule and a radius of 1. Once half of
the faster kind is out, 78% of those outside are of that kind, although the mean times differ almost sixfold, because slower
swimmers that start near the exit leave early too. The rest inside gets purer with time: 87% are of the slower kind once 90% of the faster one has left.
Moving the exit into the corner gives a ratio of 18, and 88% outside.

Half the step and another seed changed the times by up to 16%, the ratios by up to 14%, the shares outside by up to 4 points and
those inside by up to 8. Run lengths of 10 and 100 gave the same pattern. A longer run length mostly
sorts better. Swimmers don't affect each other here. The [next study](#better-sorting) sorts much more cleanly, with several boxes in a row or two exits.

## Better sorting

```sh
uv run python -m cases.sorting_chain     # uses most CPU cores for about 25 seconds
```

One box sorts swimmers only roughly. Here are two ways to do better. In both, a swimmer that leaves goes on into another box of the same kind, through a door in the wall opposite the next exit, and cannot
come back. The run length is 25, and the mixture starts with equal numbers.

![Better sorting](../results/sorting_chain.png)

**Several boxes in a row.** The share of the right kind among those through all boxes, once half of the faster kind is through:

| Rule, height of the exit, radius of the circle | 1 box | 2 boxes | 3 boxes | 4 boxes |
| --- | --- | --- | --- | --- |
| Push, 1, 2.5 | 65.3% | 80.6% | 89.1% | 94.0% |
| Guided, 1, 1 | 76.1% | 97.4% | 99.8% | above 99.9% |
| Guided, in the corner, 1 | 88.5% | 99.7% | above 99.9% | above 99.9% |

- **Two boxes turn rough sorting into clean sorting.** If one waits until 90% of the faster kind is through, two boxes still give 92.2% and 98.6% with the guided rule.
- **It costs time, not swimmers.** With the exit at 1, the second box makes it take 1.5 to 1.8 times as long.
- **Where swimmers enter helps.** In the first box, some of the slower kind start next to the exit and leave at once. In the next box, all start on the far side. If they were spread evenly again before
  each box, two boxes would give 91.8% instead of 97.4%.
- **It needs the right moment.** The slower kind gets out in the end too, so someone has to stop in time.

**Two exits.** With the guided rule, the two kinds gather in opposite corners of the exit wall. So give each its own exit there. Each exit then leads to its own row of boxes. "Kept" is the share of a kind that always took its
own exit:

| Rule, height of the exits, radius of the circle | Pure, 1 box | Pure, 2 boxes | Pure, 3 boxes | Kept, 2 boxes |
| --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 90.2% | 99.4% | above 99.9% | 88% |
| Guided, 1, 1 | 81.3% | 98.6% | 99.9% | 77% |
| Push, 1, 2.5 | 82.5% | 97.2% | 99.7% | 72% |
| Lines up, 1, 2.5 | 71.5% | 85.2% | 93.1% | 50% |
| Bounce, in the corners, 1 | 55.5% | 68.3% | 79.7% | 38% |

- **No timing is needed.** All swimmers leave, and the exit tells them apart. Such a sorter could run all the time.
- **It works for many circles.** With the guided rule and exits in the corners, two boxes give above 98% for radii from 0.25 to 1.5. It gets worse for larger circles: 94% at 2 and 79% at 4, the height of the box.
- **Most wrong turns happen in the first box,** where 10% take the wrong exit. In the second box, 2% of those that went right do so.

**How exact this is.** Chance moves the purities a little. For the guided rule with exits in the corners and two boxes, 16 more runs gave 99.58% ± 0.01%, so the 99.4% above is a little low, and later studies give 99.6 or 99.7%. With half the step and another seed, the purities with the guided rule changed by less than 2 points and the others by up to 3, and times were up to 9% shorter. A run length of 10 or 100 gives the same pattern: two boxes
with two exits in the corners then give 99.1% and 99.7% for a radius of 1.
Doors that let swimmers through only one way are assumed. Rows of funnels do something like it for bacteria (Galajda and others, 2007), and [leaky doors](#sorting-with-leaky-doors) turn out to work as well. All circles have the same size; [mixed sizes](#sorting-circles-of-mixed-sizes) are treated later. Swimmers don't affect each other here; [sorting in a crowd](#sorting-in-a-crowd) lets them collide.

## Sorting in a crowd

```sh
uv run python -m cases.sorting_crowd     # uses most CPU cores for almost five minutes
```

In [better sorting](#better-sorting) swimmers never met. A real sorter would be crowded, and the guided rule brings many swimmers to the same corners. Does it still sort well?

Here a sorter runs all the time. Swimmers are disks of radius 0.1 that block each other, as in [crowded swimmers](crowds.md#crowded-swimmers). The first box has two exits and a constant crowd, half of each kind: a swimmer that leaves is replaced. Each exit leads to
its own row of boxes with one-way doors between them. A swimmer that takes the wrong exit in a later box is taken out.

![Sorting in a crowd](../results/sorting_crowd.png)

With the guided rule, exits in the corners and circles of radius 1. "Kept" is the share of a kind that took its own exit in both boxes. "Delivered" is the number of swimmers sorted right by two boxes while one swims a distance of 1:

| Floor of the first box covered | Pure, 1 box | Pure, 2 boxes | Kept, 2 boxes | Floor of a second box covered | Delivered |
| --- | --- | --- | --- | --- | --- |
| Swimmers that don't meet | 93.6% | 99.7% | 92% | | |
| 10% | 92.1% | 99.6% | 90% | 3% | 1.5 |
| 20% | 90.7% | 99.8% | 88% | 6% | 3.0 |
| 30% | 89.7% | 99.5% | 89% | 9% | 4.3 |
| 40% | 85.7% | 99.5% | 83% | 11% | 4.8 |
| 50% | 77.1% | 98.8% | 75% | 14% | 5.1 |

- **Two boxes still sort cleanly.** A crowd spoils the first box, but two boxes give about 99.5% up to 40% covered, and 98.8% at 50%. Three boxes give 99.9% or more.
- **The second box is much emptier,** because each row gets only half of the swimmers, and they start on the far side from both exits. At 50% covered, 97% of those that went right in the first box do so again, almost as many as without
  collisions (98%). So a crowd harms mostly the first box.
- **About 30 to 40% covered is a good choice.** Up to 30%, a fuller box delivers more in proportion. From 40% to 50% it delivers only 6% more, and loses more swimmers to the wrong exit.
- **Where the exits are matters more in a crowd.** At 50% covered, two boxes give 91.7% with exits at 1 instead of in the corners, and 87.8% with push. Push delivers a little more, 5.8.
- **It is mainly the number of collisions that counts, not with whom.** If swimmers at 50% covered collide only with their own kind, one box gives 92.5%, and 93.5% if only with the other kind. That is close to the 91.3% of a box half as full, where they collide with all.
- **Circles of 0.5 and 2** give 98.2% and 95.4% with two boxes at 50% covered.

**How exact this is.** With half the step and another seed, two boxes with the guided rule and exits in the corners gave the same purity, 98.8% at 50% covered and 99.5% at 30%. One box did worse at 50%, with 73.1% instead of 77.1%. With exits at 1 and with push, two boxes gave 90.6% and 84.8%, 1 and 3 points less. Sorters kept up to 5 points less and delivered up to 10% less. A run length of 10 or 100 gives 98.0% and 99.3% for two boxes at 50% covered.
Swimmers only push each other apart. They don't stick, turn each other or stir the fluid. Doors let swimmers through only one way, and a crowd behind a door does not hold up those that come in. The [one-exit design](#better-sorting), which needs timing, was not tested in a crowd.

## Sorting circles of mixed sizes

```sh
uv run python -m cases.sorting_sizes     # uses most CPU cores for almost three minutes
```

In the sorting studies so far, all swimmers swim in circles of the same size. Real ones differ. Here the radii are spread around a median, equally for both kinds. The spread is the standard deviation of the logarithm of the radius: with a spread of 0.5, two thirds of the radii lie
between 0.6 and 1.65 times the median, and with 1 between 0.37 and 2.7 times. For *E. coli*, Lauga and others (2006) quote radii of 10 to 50 µm from earlier work. If that covers most cells, the spread is about 0.4, but this is only a rough guess.

The walls are guided, with two exits in the corners, as in [better sorting](#better-sorting).

![Sorting circles of mixed sizes](../results/sorting_sizes.png)

The purity for a median radius of 1 and swimmers that don't meet:

| Spread | 1 box | 2 boxes | 3 boxes | Kept, 2 boxes |
| --- | --- | --- | --- | --- |
| 0, all the same | 89.9% | 99.7% | above 99.9% | 88% |
| 0.25 | 89.4% | 99.3% | above 99.9% | 87% |
| 0.5 | 87.3% | 98.5% | 99.7% | 84% |
| 1 | 83.4% | 96.0% | 98.6% | 77% |
| 1.5 | 79.7% | 92.9% | 97.4% | 71% |

- **Moderate differences do little harm.** Up to a spread of 0.5, two boxes give 98.5% or more. With large differences a third box helps.
- **Wide circles spoil it.** With a spread of 1, a quarter of the swimmers have circles wider than 2, half the height of the box. They make up 80% of the wrong ones after two boxes. Their path is too straight for the walls to tell which way they turn.
- **One curve predicts all mixtures.** Swimmers that don't meet are sorted one by one, so a mixture is the average over its sizes. With shares measured for 17 single sizes, this predicts the purities of all ten mixtures within 0.7 points.
- **A larger box helps.** Circles that are too small do less harm than those that are too wide, so it is better to make the box about 8 times as high as the median radius, which here means a median of 0.5. Two boxes then give 99.3% instead of 98.5% with a spread of 0.5, and 97.8% instead of 96.0% with 1.
- **If one kind has wider circles,** the exits differ. With circles of 0.5 for one kind and 2 for the other, two boxes give 95.2% behind the exits of the small circles, where the wide ones stray, and 99.4% behind the others. This follows from the single sizes.

In a [crowd](#sorting-in-a-crowd), two boxes, median 1:

| Spread | Swimmers that don't meet | 30% covered | 50% covered |
| --- | --- | --- | --- |
| 0 | 99.7% | 99.6% | 98.6% |
| 0.5 | 98.5% | 99.0% | 97.8% |
| 1 | 96.0% | 96.5% | 95.0% |

**A crowd adds little to the harm.** Three boxes give 98.4% or more in all these cases.

**How exact this is.** With half the step and another seed, the purity of mixtures after two boxes changed by 0.9 points for a spread of 1.5, by up to 0.2 for smaller spreads, and by up to 0.4 in a crowd. One box did up to 4 points worse at 50% covered. The smallest circles, of 0.0625, came out up to 4 points purer, and swimmers left the first box up to 16% sooner. The single sizes still predicted the mixtures within 0.8 points. Runs twice as long in a crowd gave the same purities within 0.4 points for two boxes and a spread of 1.
Here a swimmer keeps its radius for life, and all swim at the same speed. In a crowd they also have the same body size, although for bacteria longer cells swim in wider circles.

## Sorting with leaky doors

```sh
uv run python -m cases.sorting_leaks     # uses most CPU cores for almost three minutes
```

The sorters so far join their boxes by doors that let nobody back. Real doors leak. Here a door works like a funnel: it is as wide as the exit (0.4) on the way in, and a narrower hole on the way back. The leak is the ratio of the two widths, so 0 is a one-way door and 1 a plain hole. As a rough
guide, Galajda and others (2007) found three times as many bacteria behind a wall of funnels as in front of it. For swimmers that are spread evenly on each side, that would be a leak of about 1/3. Swimmers don't meet.

![Sorting with leaky doors](../results/sorting_leaks.png)

Two boxes with two exits each. Swimmers are taken away once they are through, as in [better sorting](#better-sorting):

| Rule, height of the exits, radius of the circle | Pure, one-way doors | Pure, leak 0.25 | Pure, plain holes | Time, one-way doors | Time, plain holes |
| --- | --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 99.6% | 99.6% | 99.6% | 31.4 | 36.4 |
| Guided, 1, 1 | 98.3% | 98.2% | 98.4% | 23.5 | 25.9 |
| Push, 1, 2.5 | 97.3% | 98.0% | 99.0% | 30.9 | 40.8 |

- **One-way doors are not needed.** Even with plain holes, the purity is as good or better. Leaks only cost time: 10 to 16% with the guided rule, and 32% with push.
- **Push gets better with leaks.** They give swimmers a second chance: with plain holes, 68% of those that first took the wrong exit come out at the right end after all, against 10% with the guided rule and exits in the corners.

**What if nothing takes the sorted swimmers away?** In a closed device, a box behind each exit collects them, and they can leak back from there for ever. The purity of the collected swimmers after each has swum 100 and 1000:

| Rule, height of the exits | One-way doors | Leak 0.25 | Plain holes |
| --- | --- | --- | --- |
| Guided, in the corners | 90%, 90% | 90%, 87% | 89%, 77% |
| Guided, 1 | 83%, 83% | 80%, 62% | 73%, 42% |
| Push, 1 | 83%, 83% | 98%, 99% | **99%, 99%** |

- **Push walls sort by themselves.** Three boxes with plain holes, without doors or timing, reach 99% and stay there. About 85% of the swimmers are then in the collecting boxes, and the rest in the middle.
- **Leaks correct mistakes with push, but undo the sorting with the guided rule.** With push and plain holes, swimmers switch from the wrong box to the right one about 100 times as often as the other way. With the guided rule and exits at 1 they switch to the wrong box more often, so in the end more than half are wrong. So a
  guided device has to be emptied in time.
- **It works for a range of circles.** With push and plain holes, the purity is 98 to 99% for radii from 1.5 to 8, but 96% for 1 and 75% for 0.5.
- **It needs walls that swimmers slide along.** If all walls just bounce and there is no diffusion, swimmers stay spread evenly, and plain holes cannot sort them. The tests check this.

**How exact this is.** With half the step and another seed, the purities with two boxes changed by up to 0.3 points, and times were up to 8% shorter. In the closed device the purity changed by up to 0.3 points with push, and by up to 3 with the guided rule. With run lengths of 10 and 100, two boxes with plain holes gave 96.6 to 99.7%, and the closed device with push 97.9% and 99.5%.
Why push corrects mistakes is worked out in [why a closed device sorts](#why-a-closed-device-sorts). Swimmers that block each other are treated in [leaky doors in a crowd](#leaky-doors-in-a-crowd).

## Leaky doors in a crowd

```sh
uv run python -m cases.sorting_holes     # uses most CPU cores for about 17 minutes
```

In the closed device of [leaky doors](#sorting-with-leaky-doors), three boxes joined by plain holes, push walls keep swimmers sorted at 99%. But those swimmers pass through each other. Does it still work when they block and push each other, also through the holes?

The device is the same: a middle box with two holes, each leading to a box that collects one kind. Swimmers are disks of radius 0.1, and the holes are 0.4 wide. Half of the swimmers circle each way. "Covered" is the share of the floor of all three boxes. One run starts with mixed swimmers and one with sorted ones.
Where both end up at the same purity, the device has settled.

![Leaky doors in a crowd](../results/sorting_holes.png)

Push, holes at 1, circles of radius 2.5, after each has swum 600. The rates count how often a swimmer switches from one collecting box to the other while it swims 1000. The bits say [how much is sorted](#what-sorting-costs) in one device:

| Floor covered | Purity | In the collecting boxes | Mistakes made | Mistakes corrected | Bits per device |
| --- | --- | --- | --- | --- | --- |
| Swimmers that don't meet | 99.2% ± 0.2% | 88% | 0.2 | 21 | |
| 10% | 98.0% ± 0.6% | 83% | 0.4 | 14 | 81 |
| 20% | 95.8% ± 0.8% | 78% | 0.4 | 8.4 | 133 |
| 30% | 92.5% ± 1.2% | 73% | 0.4 | 4.8 | 155 |
| 40% | 86.1% ± 1.4% | 69% | 0.4 | 2.5 | 132 |
| 50% | 76.6% ± 1.5% | 67% | 0.4 | 1.3 | 82 |

- **Plain holes still sort in a crowd, but less cleanly.** The purity settles by itself, from mixed and from sorted swimmers alike.
- **A crowd slows the corrections.** From 10% to 50% covered, swimmers get into the wrong box about equally often. But those in the wrong box find their way back ten times less often.
- **About 30% covered sorts the most.** A fuller device holds more swimmers, but they are so much less pure that less is sorted in all.
- **Collisions with the own kind do more harm.** At 50% covered, the purity is 89.3% if swimmers collide only with their own kind, and 97.4% if only with the other. The likely reason is that the right box is full of their own kind, which presses them out.
- **It is not the holes that are blocked.** If swimmers on two sides of a hole don't collide, the purity is the same, 76.4%. Holes of 0.25 and 0.6 give 92.6% and 93.1% at 30% covered, the same as 0.4 within the errors.
- **Collisions alone don't sort.** With walls that bounce, 50 to 51% is all that is left.

**Guided walls are slow, but a crowd helps them.** With holes in the corners and circles of radius 1, the purity after a distance of 600 and 2400:

| Floor covered | From mixed, 600 | From mixed, 2400 | From sorted, 600 | From sorted, 2400 |
| --- | --- | --- | --- | --- |
| Swimmers that don't meet | 67% | 69% | 94% | 87% |
| 30% | 74% | 86% | 98% | 95% |
| 50% | 69% | 84% | 99% | 98% |

These runs have not settled, so only a range is known. At 50% covered the range lies above the 77% of push, so **in a dense crowd guided walls end up cleaner than push, if there is enough time.** At 30% the range includes the 92.5% of push, and it is open which is better.
Swimmers in the right box hardly leave it in a crowd: at 50% covered they switch to the wrong one 0.01 times per distance of 1000, against 0.06 without collisions. [Why a closed device sorts](#why-a-closed-device-sorts) looks at the steps behind these numbers, and finds better devices.

**How exact this is.** The size of the steps matters in a crowd. To need fewer steps, swimmers that overlap are moved as far apart as they overlapped, as if they had bounced off each other. With half the step and other seeds, push gave 74.8% and 76.2% at 50% covered, 91.7% at 30% and 97.7% at 10%. Guided walls at 50% covered gave 70.5% from mixed and 98.6% from sorted after a distance
of 600, instead of 69.2% and 98.7%. Five pairs of runs with other seeds scattered by 1.4 points at 50% covered, as the errors say. With run lengths of 10 and 100, push gave 89.7% and 95.3% at 30% covered.
A crowded run has only one to three devices, so small effects would not be seen. Swimmers only push each other: they don't stick, turn each other or stir the fluid.

## Why a closed device sorts

```sh
uv run python -m cases.sorting_why     # uses most CPU cores for about six minutes
```

With push walls, three boxes joined by plain holes [keep themselves sorted](#sorting-with-leaky-doors). With the guided rule they do not. Why? And can the answer give a better device?

A swimmer that ends up in the wrong box is corrected in two steps: it has to leave, and the middle box then has to send it to the other side. The purity follows from how often each step happens, for the right box and for the wrong one. Here a swimmer counts as having changed boxes once it is
0.5 away from the hole, so that wandering back and forth in a hole does not count.

![Why a closed device sorts](../results/sorting_why.png)

Swimmers that don't meet, and a run length of 25. "Leaves" is per distance of 1000 swum in that box:

| Rule, height of the holes, radius of the circle | Leaves the right box | Leaves the wrong box | From the right box to the wrong one | From the wrong box to the right one | Purity in the end |
| --- | --- | --- | --- | --- | --- |
| Push, 1, 2.5 | 15.6 | 88 | 4.8% | 94% | 99.1% |
| Push, in the corners, 2.5 | 5.0 | 190 ± 30 | 0.4% | 93% | above 99.9% |
| Push, in the corners, 1 | 0.8 | 10 | 0.9% | 90% | 99.9% |
| Guided, in the corners, 1 | 3.3 | 0.7 | 9.0% | 92% | 68% ± 2% |

The two "from" columns are for those that have left: the others go back to the box they came from.

- **Push walls work like a conveyor belt.** All swimmers of one kind slide around a box in the same direction. This takes them out of the wrong box sooner, and in the middle box to their own hole first. Both steps help.
- **With the guided rule, the two steps work against each other.** The middle box sorts just as well, but it sends each kind to the other side. There, swimmers leave the *right* box about five times sooner than the wrong one, because the wall opposite the hole still guides them.

**How far the belt reaches.** A swimmer pushes on a wall until it has turned so far that it heads along it. From a corner it slides a distance `a` in that time, the radius of its circle, and a little less with random turning. (The first [sorting study](#sorting-by-turning-direction) used this for swimmers without noise.) So it reaches a hole only if that is closer to the corner than about `a`.
With holes at 1 the distance is 0.8 in the wrong box and 2.8 in the right one:

| Radius of the circle | Leaves the right box | Leaves the wrong box | Purity, holes at 1 | Purity, holes in the corners |
| --- | --- | --- | --- | --- |
| 0.25 | 5.4 | 6.4 | 59% | 94.9% |
| 0.5 | 6.4 | 9.9 | 75% | 99.6% |
| 1 | 7.5 | 28 | 95.7% | 99.9% |
| 1.5 | 10 | 68 | 98.9% | above 99.9% |
| 2.5 | 16 | 88 | 99.1% | above 99.9% |
| 4 | 20 | 70 | 98.4% | 99.9% |
| 8 | 17 | 41 | 97.9% | 99.7% |

The first two columns are for holes at 1. Circles much smaller than 0.8 leave both boxes about equally often, as expected, and the change is gradual. In the corners, the hole of the wrong box is right where swimmers start to slide, so it works for all circles.

**A test: swap the rules.** With holes in the corners and circles of 1, the middle box and the collecting boxes get different rules:

| Middle box | Collecting boxes push | Collecting boxes guided | Collecting boxes bounce |
| --- | --- | --- | --- |
| Push | 99.9% | 97.2% | 88.1% |
| Guided | 55% | 68% | 92.6% |

If the collecting boxes just bounce, swimmers leave both about equally often, and only the middle box sorts. That repairs the guided device. Push in the collecting boxes helps a push middle box and ruins a guided one, as the picture says.

**In a crowd,** holes in the corners, after a distance of 800. The range is from mixed to sorted swimmers at the start:

| Middle box, collecting boxes, radius of the circle | 30% covered | 50% covered |
| --- | --- | --- |
| Push, push, 2.5 | 96 to 98% | 82 to 89% |
| Push, push, 1 | 93 to 99% | 78 to 89% |
| Guided, bounce, 1 | 91 to 99% | **85 to 98%** |

- **At 50% covered, all three beat the old design,** push with holes at 1, which gives 76.6% [in the same crowd](#leaky-doors-in-a-crowd). At 30%, where the old one gives 92.5%, only push with circles of 2.5 is clearly better. The others had not settled.
- **The crowd blocks the belt.** At 50% covered, pushing swimmers leave the wrong box about 3 times per 1000 instead of about 190.
- **For a dense crowd, a guided middle box with bouncing collecting boxes is the best so far.** The runs had not settled, but only 1% of those that leave the right box end up in the wrong one, and the rates point to about 98%.

**How exact this is.** With half the step and other seeds, the purities without collisions agreed within about 1 point, or 2 points where they are below 70%. In the crowd, half the step gave the same purities within 3 points at the same distance. With run lengths of 10 and 100, push with holes in the corners and circles of 2.5 gave 99.8% and above 99.9%, and guided with bouncing collecting boxes 89.5% and 94.1%.
The formula for the slide is exact and tested. That the slide decides which hole is reached is an estimate: swimmers also start to slide away from the corners, and diffusion moves them. Why guided swimmers that leave the right box in a crowd nearly always go back is not explained.

## What sorting costs

```sh
uv run python -m cases.sorting_cost     # uses most CPU cores for about two minutes
```

Sorting lowers an [entropy](forces.md#entropy-and-information), and that cannot be free. In an even mixture, the kind of a swimmer is one unknown bit. If a share `k` of each kind ends up in its own box and `o` in the box of the other kind, sorting has told us

```
bits per swimmer = (k + o) (1 - H),     H = -P log2(P) - (1 - P) log2(1 - P),     P = k / (k + o)
```

`P` is the purity. Swimmers that are taken out stay mixed and count as 0. The least work for this is `kT ln 2 = 0.69 kT` per bit.

**What the swimmers spend.** The force that drives a swimmer through the fluid does the work `v / D` times the distance moved along its heading, in units of `kT`. That is 16 per unit of length here. Pushing against a wall without moving
costs nothing. The torque that makes it swim in circles of radius `a` spends another `L / a^2` per unit of length, with the run length `L`.

![What sorting costs](../results/sorting_cost.png)

One-way doors, a run length of 25, and all work in `kT` per swimmer, also for those that are taken out:

| Rule, height of the exits, radius of the circle | Boxes | Bits | Swimming | Turning | Work per bit | Times the least |
| --- | --- | --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 1 | 0.55 | 292 | 491 | 1420 ± 40 | 2100 |
| | 2 | 0.86 | 477 | 805 | 1500 ± 20 | 2200 |
| | 3 | 0.87 | 623 | 1056 | 1940 ± 20 | 2800 |
| Guided, 1, 1 | 2 | 0.69 | 330 | 595 | 1340 ± 20 | 1900 |
| Push, 1, 2.5 | 1 | 0.34 | 103 | 47 | 440 ± 20 | 630 |
| | 2 | 0.60 | 264 | 116 | 630 ± 10 | 920 |
| | 3 | 0.62 | 393 | 171 | 920 ± 10 | 1300 |

- **Sorting costs hundreds to thousands of times the least possible.** Of 73 settings, the cheapest takes 470 times as much. Nearly all the work goes into swimming about, not into sorting.
- **Push is the cheapest device here,** at less than half the work per bit of the guided rule. Its swimmers spend much of their time pressed against walls, which costs nothing, and their wider circles need less work.
  But it sorts fewer of them.
- **A third box hardly pays.** It adds 0.01 to 0.05 bits, and a third to a half more work.
- **Plain holes cost more work.** With two boxes, the work per bit is 11 to 15% higher than with one-way doors.
- **A medium run length is cheapest:** 5 to 10 with the guided rule, and 25 with push. With short runs, sorting is poor. With long runs, it takes a strong torque to turn steadily.
- **Slow swimmers sort more cheaply, up to a point.** The work per bit is lowest at about 1/4 of the usual speed. Below that, diffusion blurs the sorting.
- **Good sorting costs more per bit.** The cheapest of the 30 settings for each rule with two boxes, one-way doors, run lengths from 2.5 to 100 and speeds from 1/8 to 4 times the usual one:

| At least | Guided, exits in the corners | Push |
| --- | --- | --- |
| 0.5 bits | 450 | 630 |
| 0.7 bits | 670 | 1130 |
| 0.8 bits | 1000 | 1660 |

So with one-way doors, the guided rule is the cheaper one if good sorting is wanted and the run length and speed can be chosen. With plain holes, push does about as well: 0.73 bits for 710 per bit, at the usual speed. Other speeds were not tried with plain holes.

**A closed device goes on paying.** With push and plain holes, the [device that sorts itself](#sorting-with-leaky-doors) holds 0.8 bits per swimmer after about 1000 kT. It then holds no more, but spends another 13 kT for each unit of length. It is
like a refrigerator that has to keep running. Behind one-way doors, the sorted swimmers would stay sorted without any work.

**How exact this is.** With half the step and another seed, the work per bit was up to 13% lower in the 18 settings tested, and the bits changed by up to 0.05. For push walls, the work agrees with an exact relation between the work and the places and headings of the swimmers.

**What is counted.** How to define the entropy that swimmers make is debated. Here a heading stays the same if time runs backwards, as Shankar and Marchetti (2018) suggest for bacteria and active colloids. If headings are reversed as well, a
free swimmer makes no entropy at all in this model. The work here is that of the force and the torque alone. Real swimmers need far more: for *E. coli*, only about 2% of the power of its motors drives it forward (Chattopadhyay and others, 2006). The walls that turn swimmers
are assumed to do so for free.

Not found in a short search: this cost for circling swimmers. Sandford, Seeto and Grosberg (2018) worked out the cost of sorting by devices that make mistakes.

---

[Home](../README.md) | Previous: [Crowds](crowds.md) | Next: [Resetting](resetting.md)
