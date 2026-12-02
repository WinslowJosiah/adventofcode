---
year: 2026
day: 2
title: "Fulminating Farmland"
slug: 2026/day/2
pub_date: "2026-12-02"
# concepts: []
---
## Part 1

We're tracking the movement of a robot along a rainbow-colored path, with rules
strikingly similar to [Candy Land](https://en.wikipedia.org/wiki/Candy_Land).
How far will the robot go?

The rainbow-colored path will follow an infinitely repeating six-color pattern,
which loops back to the start once it goes past the end. We _could_ keep track
of an index into this pattern using manual math, but I think [`itertools.cycle()`](https://docs.python.org/3/library/itertools.html#itertools.cycle)
from the standard library stands out as the [obvious](https://pep20.org/#obvious)
way to do it.

`itertools.cycle()` will take an iterable (such as `"roygbv"`) and turn it into
an infinitely repeating [iterator](https://docs.python.org/3/glossary.html#term-iterator)
of its items -- which is exactly the behavior we want the colors along the path
to have. We'll use `cycle()` to create our cycling `colors` pattern, from which
we'll search for each waypoint the robot will move to. (We'll also use [`next()`](https://docs.python.org/3/builtins/functions.html#next)
to skip the initial waypoint, because `colors` will represent the waypoints
_ahead of_ the robot.)

```py title="2026\day02\solution.py"
from itertools import cycle

COLORS = "roygbv"

class Solution(TextSolution):
    def part_1(self) -> int:
        program = self.input.strip()

        # These will be the colored waypoints ahead of us
        colors = cycle(COLORS)
        next(colors)  # Skip initial waypoint
        ...
```

At each instruction of the robot's program, we want to find the distance to the
next waypoint of that instruction's color, and add it to a running total. We can
find this distance with a simple yet carefully handled `next()` expression;
[`enumerate()`](https://docs.python.org/3/builtins/functions.html#enumerate)
will associate each subsequent color with a distance (which should start at _1_
instead of 0), and we want to find the _distance_ when the color next matches
the instruction.

```py title="2026\day02\solution.py"
...

class Solution(TextSolution):
    def part_1(self) -> int:
        ...
        total_distance = 0
        for instruction in program:
            # Move to the next matching color, and add the distance
            # NOTE We start checking from the waypoint in front of us,
            # so the distance should start at 1.
            total_distance += next(
                distance for distance, color in enumerate(colors, start=1)
                if color == instruction
            )
        return total_distance
```

I enjoyed writing these few lines; in my opinion, this approach ended up being
rather Pythonic and [beautiful](https://pep20.org/#beautiful).

## Part 2

Our goal now is to rearrange the robot's instructions to make it move the
_longest_ total distance. Other than that, the process of calculating this
distance is the same, so we can factor it out into its own function.

```py title="2026\day02\solution.py" ins={1,5,10,12-14}
from collections.abc import Sequence
...

class Solution(TextSolution):
    def _solve(self, program: Sequence[str]) -> int:
        ...  # Part 1 code from before

    def part_1(self) -> int:
        program = self.input.strip()
        return self._solve(program)

    def part_2(self) -> int:
        ...  # TODO Add prepare-reordered-program code
        return self._solve(program)

```

How do we order the instructions to make the robot move as far as possible? The
prompt helpfully steps through a short example, and we're going to use a few
basic ideas from that example to come up with the best order:

- At any time throughout the program, it would be best if the robot moved to
the **same color** it's already on (for example, `r` to `r`, or `o` to `o`). This
would take **6 steps** (a full loop), the longest possible distance between two
colors.
- If that's not possible, the next best color to move to would be the **previous
color** in the pattern (for example, `r` to `v`, or `o` to `r`). This would take
**5 steps**, the _second_ longest possible distance between two colors.
- If that's not possible, the next best color would be the **second-to-previous**
color (for example, `r` to `b`, or `o` to `v`). This would take **4 steps**, the
_third_ longest possible distance between two colors.
- If that's not possible, the next best color would be the **third-to-previous**
color (for example, `r` to `g`, or `o` to `b`). This would take **3 steps**, the
_fourth_ longest possible distance between two colors.
- etc.

So to maximize the robot's total distance, the best order for its instructions
is all `r`s first, then all `v`s second, then all `b`s third, then all `g`s
fourth, and so on going _backwards_ throughout the pattern of colors. We can
sort the robot's program this way by first building a list of colors in this
best order, then sorting using that list's [`index()`](https://docs.python.org/3/builtins/stdtypes.html#sequence.index)
method as a sorting key.

```py title="2026\day02\solution.py" ins={6-11}
...

class Solution(TextSolution):
    ...
    def part_2(self) -> int:
        # NOTE We want same colors grouped together to maximize full
        # loops, and we want the groups ordered going backwards around
        # the color cycle to maximize the distance between each group.
        # This starts at the first color (color #0) and goes backwards.
        color_order = [COLORS[-i] for i in range(len(COLORS))]
        program = sorted(self.input.strip(), key=color_order.index)
        return self._solve(program)
```

:::attention
Using `COLORS[-i]` in the way I did may _look_ like a bug. But in fact, it
_does_ give us the exact ordering we want; first `COLORS[0]` (`r`), then
`COLORS[-1]` (`v`), then `COLORS[-2]` (`b`), then `COLORS[-3]` (`g`), and so on.
This is the most succinct possible way I can think of to express this ordering,
though it is a bit of a hack.
:::

The robot is now well-equipped to move as far along the farmland as it can go --
and we barely had to change a thing from Part 1!
