[Home](../README.md) | Details: [Sorting](sorting.md) | [Summary of all studies](summary.md)

# Which sorter when

Eight [sorting studies](sorting.md) tried boxes that separate swimmers that circle clockwise from those that circle counterclockwise. This page puts their results side by side. Everything here comes from simulations with ideal walls, and none of it has been reviewed by others.

**In short: if you can take the sorted swimmers away, use two boxes in a row with guided walls and exits in the corners. If the device has to stay closed, use push walls with holes in the corners, and keep it fairly empty.**

## Choose a design

| Your case | Use | Expect |
| --- | --- | --- |
| Sorted swimmers can be taken away | **Open sorter:** two boxes in a row, guided walls, exits in the corners | 99.6% pure without collisions, 98.8% at 50% covered |
| Nothing can be taken away, few swimmers | **Closed device:** three boxes, push walls, plain holes in the corners | Above 99.9% for circles of 2.5 after a distance of 100, without collisions |
| Nothing can be taken away, 30% covered | The same, with circles of 2.5 | 96 to 98% |
| Nothing can be taken away, 50% covered | Closed device with a guided middle box and bouncing collecting boxes | 85 to 98%, not settled |
| Circles of 2 or more, half the height of the box | Closed device with push walls and holes in the corners, or a higher box | 99.7% or more for circles from 2.5 to 8, without collisions. The open sorter falls to 94% at 2 and 79% at 4 |
| Circles smaller than 0.5 | Open sorter | 99.0% at 0.25, against 94.9% for the closed device |
| Circles of mixed sizes | Open sorter with a third box, or a box about 8 times as high as the median radius | 98.6% with three boxes, even with a large spread of 1 |
| Least work per bit | It depends on the speed and run length, see [below](#what-it-costs) | 450 to 1000 kT per bit |

Lengths are in units in which a box is 4 high, and exits are 0.4 wide. "Covered" is the share of the floor that swimmers take up: of the first box in the open sorter, and of all three boxes in the closed device. So the two are not quite the same crowd.

![Which sorter when](../results/sorting_choice.png)

The bars in the middle picture run from the purity of a device that started mixed to that of one that started sorted. The final value should lie between them.

## The two designs

| | Open sorter | Closed device |
| --- | --- | --- |
| How it works | Each kind gathers at its own exit and goes on to a second box, which checks it again | Swimmers slide along the walls like on a belt, out of the wrong box and into their own |
| Wall rules | Push on the wall with the exits, turned away by the others | Push on all walls |
| Doors between boxes | Plain holes do as well as one-way doors, at 16% more time. Only tried without collisions | Plain holes |
| Who is lost | About 11% take a wrong exit on the way and are taken out | Nobody. About 3% are in the middle box at any time |
| Mistakes | Stay | Are corrected |
| In a crowd | Hardly suffers | Suffers much, because the belt is blocked |
| Best filling | 30 to 40% covered | As few as possible for purity. The most is sorted at about 30%, for holes at 1 |
| Details | [Better sorting](sorting.md#better-sorting), [in a crowd](sorting.md#sorting-in-a-crowd), [mixed sizes](sorting.md#sorting-circles-of-mixed-sizes) | [Leaky doors](sorting.md#sorting-with-leaky-doors), [in a crowd](sorting.md#leaky-doors-in-a-crowd), [why it sorts](sorting.md#why-a-closed-device-sorts) |

## How long a closed device takes

The purity of the collected swimmers, from an even mixture and without collisions. This was measured for this page:

| Middle box, collecting boxes, holes, radius of the circle | After 50 | 100 | 200 | 400 | 800 |
| --- | --- | --- | --- | --- | --- |
| Push, push, at 1, 2.5 | 97.7% | 98.9% | 99.4% | 99.3% | 99.4% |
| Push, push, corners, 2.5 | 97.9% | 99.9% | above 99.9% | above 99.9% | above 99.9% |
| Push, push, corners, 1 | 71.5% | 83.0% | 93.6% | 99.0% | above 99.9% |
| Guided, bounce, corners, 1 | 72.2% | 81.7% | 88.8% | 92.1% | 92.6% |

- **Wide circles sort sooner.** With holes in the corners, circles of 1 end up as pure as those of 2.5 but need several times the distance.
- **For circles of 1, the open sorter is faster.** Swimmers need a mean distance of 31 to get through it.
- **A crowd makes it much slower.** At 50% covered, a distance of 800 was not enough.

## What it costs

The work that swimmers spend, per bit of sorting, all with two boxes:

| Design | Bits per swimmer | Work per bit |
| --- | --- | --- |
| Guided, corners, circle 1, usual speed and run length (25) | 0.86 | 1500 kT |
| The same with a run length of 10 | 0.81 | 1000 kT |
| The same, slower, with the speed and run length chosen for at least 0.5 bits | 0.52 | 450 kT |
| Push, exits at 1, circle 2.5, one-way doors | 0.60 | 630 kT |
| Push, exits at 1, circle 2.5, plain holes | 0.73 | 710 kT |

- **Cleaner sorting costs more per bit,** and all of these are hundreds of times the least possible work of 0.69 kT per bit.
- **A closed device has to keep paying** to stay sorted. The work with holes in the corners was not measured.

More in [what sorting costs](sorting.md#what-sorting-costs).

## What to avoid

- **A single box.** At best about 9 in 10 are right. The second box brings most of the gain, and a third one is worth it only for wide or very mixed circles.
- **Walls that bounce everywhere.** They hardly sort at all: 68% after two boxes in a row, and 50 to 51% in a closed device.
- **Guided walls in all boxes of a closed device.** They end at 68% without collisions. Guided collecting boxes empty the right box sooner than the wrong one.
- **Push in the collecting boxes with a guided middle box,** which gives 55%.
- **Exits away from the corners.** The corners were purer in all comparisons with the same walls and circles, and more so in a crowd.

## What has not been tried

- Closed devices with holes in the corners at 10 or 20% covered, and long enough runs at 50%.
- The open sorter with plain holes in a crowd.
- Mixed circle sizes in a closed device. Without collisions swimmers don't affect each other. So with push and holes in the corners, circles between 0.5 and 8 should give at least 99.6% in any mixture that is the same for both kinds.
- Real walls, which mix these rules. [Imperfect walls](active-motion.md#imperfect-walls) were only tried for escape from one box.

**How exact this is.** With half the step and another seed, the purities of closed devices in the table above changed by up to 2 points in the first 200 and by up to 0.3 at 400. The other numbers come from the studies, which say how exact each one is.

To make the figure and the table again, which takes about two minutes:

```sh
uv run python -m cases.sorting_choice
```

---

[Home](../README.md) | Details: [Sorting](sorting.md) | [Summary of all studies](summary.md)
