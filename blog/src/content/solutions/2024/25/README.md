---
year: 2024
day: 25
title: "Code Chronicle"
slug: 2024/day/25
# pub_date: "2026-01-01"
# concepts: []
---
## Part 1

Uh-oh! We're locked out of the Chief Historian's office! Now in order to find
out which of the many locks on this floor go with which keys, we need to parse
hundreds of lock/key schematics, and to do _that_ we need to convert them to
tumbler-pin heights, and then once we've done _that_ we need to check that each
pair of lock/key pins fits within the available space of the...

Relax. Let's be careful and check what is _actually_ required of us.

So we have hundreds of ASCII-art schematics of locks and keys. We're asked to
count how many pairs of locks and keys fit together. The puzzle prompt tells us
how to do this in terms of the heights of their pins (as well as how to
distinguish locks from keys)... but keep in mind that the most important thing
here is to _get the answer_, not necessarily to follow an algorithm to the
letter.

In fact, several terse Python solutions to this puzzle (including
[this solution from `u/4HbQ`](https://reddit.com/comments/1hlu4ht/comment/m3p50x5))
rely on an observation that most programmers would notice but few would see as
important: the schematics are _pictures_ of the locks and keys, and a lock and a
key fit together _if their pictures fit together_. Take the pairs of locks and
keys from the sample input, for example:

> - Lock `0,5,3,4,3` and key `5,0,2,1,3`: _overlap_ in the last column.
> - Lock `0,5,3,4,3` and key `4,3,4,0,2`: _overlap_ in the second column.
> - Lock `0,5,3,4,3` and key `3,0,2,0,1`: all columns _fit_!
> - Lock `1,2,0,5,3` and key `5,0,2,1,3`: _overlap_ in the first column.
> - Lock `1,2,0,5,3` and key `4,3,4,0,2`: all columns _fit_!
> - Lock `1,2,0,5,3` and key `3,0,2,0,1`: all columns _fit_!

If we literally take the _pictures_ of these locks and keys and try to draw them
both in the same space, we notice something that seems almost obvious: the pairs
that overlap are _the ones where the pictures overlap_, and the pairs that fit
are _the ones where the pictures don't overlap_.

```text
Lock   Key
05343 50213   overlap
----- -----   -------
##### .....    LLLLL
.#### #....    KLLLL
.#### #....    KLLLL
.#### #...# -> KLLL*
.#.#. #.#.#    KLKLK
.#... #.###    KLKKK
..... #####    KKKKK

Lock   Key
05343 43402   overlap
----- -----   -------
##### .....    LLLLL
.#### .....    .LLLL
.#### #.#..    KL*LL
.#### ###.. -> K**LL
.#.#. ###.#    K*KLK
.#... ###.#    K*K.K
..... #####    KKKKK

Lock   Key
05343 30201     fit
----- -----   -------
##### .....    LLLLL
.#### .....    .LLLL
.#### .....    .LLLL
.#### #.... -> KLLLL
.#.#. #.#..    KLKL.
.#... #.#.#    KLK.K
..... #####    KKKKK

Lock   Key
12053 50213   overlap
----- -----   -------
##### .....    LLLLL
##.## #....    *L.LL
.#.## #....    KL.LL
...## #...# -> K..L*
...#. #.#.#    K.KLK
...#. #.###    K.K*K
..... #####    KKKKK

Lock   Key
12053 43402     fit
----- -----   -------
##### .....    LLLLL
##.## .....    LL.LL
.#.## #.#..    KLKLL
...## ###.. -> KKKLL
...#. ###.#    KKKLK
...#. ###.#    KKKLK
..... #####    KKKKK

Lock   Key
12053 30201     fit
----- -----   -------
##### .....    LLLLL
##.## .....    LL.LL
.#.## .....    .L.LL
...## #.... -> K..LL
...#. #.#..    K.KL.
...#. #.#.#    K.K.K
..... #####    KKKKK
```

How do we translate this intuition about the pictures to a programmatic
approach? When parsing each schematic, we could represent it as a `set` of its
filled coordinates (i.e. `#` characters); then, checking whether a `lock` fits
together with a `key` would be equivalent to checking that their [intersection](https://docs.python.org/3/builtins/stdtypes.html#set.intersection)
is empty (i.e. checking that `not (lock & key)` is true).

```py title="2024\day25\solution.py"
def parse_schematic(schematic: str) -> set[tuple[int, int]]:
    return {
        (r, c)
        for r, row in enumerate(schematic.splitlines())
        for c, char in enumerate(row)
        if char == "#"
    }
```

This is all well and good, but we're still left with the question of how we
distinguish a lock from a key (for when we try all pairs of them together).
Although a better question would be: do we _have_ to distinguish locks from
keys? As it turns out, we can completely _ignore_ the distinction between locks
and keys and still get a correct result.

To see this, recall that the puzzle prompt describes the common features among
locks and keys: locks have the _top_ row filled, and keys have the _bottom_ row
filled. And so whenever we visualize the overlap (or calculate the intersection)
of two locks or two keys, we will see that they overlap in their shared filled
row -- which, even by our simple criterion, would mean they _don't_ fit
together.

```text
lockA lockB
05343 12053   overlap
----- -----   -------
##### #####    *****
.#### ##.##    B*A**
.#### .#.##    .*A**
.#### ...## -> .*A**
.#.#. ...#.    .*.*.
.#... ...#.    .*.B.
..... .....    .....

 keyA  keyB
50213 43402   overlap
----- -----   -------
..... .....    .....
#.... .....    A....
#.... #.#..    *.B..
#...# ###.. -> *BB.A
#.#.# ###.#    *B*.*
#.### ###.#    *B*A*
##### #####    *****
```

So once our parsing step is done (which only involves running each
double-newline-separated schematic through our schematic-parsing function)...

```py title="2024\day25\solution.py"
...

class Solution(StrSplitSolution):
    separator = "\n\n"

    def part_1(self) -> int:
        schematics = [parse_schematic(block) for block in self.input]
        ...
```

...we're left with only _one_ thing to accomplish: counting the number of pairs
of schematics that have _no_ overlap between them. [`itertools.combinations`](https://docs.python.org/3/library/itertools.html#itertools.combinations)
can give us all our schematic pairs `s1` and `s2`, `not (s1 & s2)` can tell us
whether the schematic pair has no overlap (i.e. an empty intersection), and
`sum` can be used to count all the true results to give us our answer.

```py title="2024\day25\solution.py" ins={1,9-15}
from itertools import combinations
...

class Solution(StrSplitSolution):
    separator = "\n\n"

    def part_1(self) -> int:
        schematics = [parse_schematic(block) for block in self.input]
        # Count schematic pairs where the filled cells don't overlap
        # NOTE Lock pins and key pins grow towards each other from
        # opposite ends, so a lock/key pair fits if their filled cells
        # don't overlap. Also, lock/lock and key/key pairs do overlap in
        # their shared filled top/bottom row, so they're never counted.
        return sum(not (s1 & s2) for s1, s2 in combinations(schematics, 2))
```

I know this approach goes somewhat off-spec, but I just found it too slick not
to adapt and share.

## Part 2

And thus concludes Advent of Code 2024! This was the 10th anniversary of Advent
of Code, and while it had only been my _second_ year at the time, I thought the
sentiment was sweet all the same.

But at this point, I might just have to go back through the catalog and complete
all the puzzles in all the years I missed! (I heard I missed the boat on a _lot_
of puzzles I would've liked.) My [solutions](/solutions) to the old AoC puzzles
will be published as I complete them, so check back if you're interested in how
I tackle them.

Happy holidays!
