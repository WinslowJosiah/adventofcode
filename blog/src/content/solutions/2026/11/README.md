---
year: 2026
day: 11
title: "Sprawling Warehouse"
slug: 2026/day/11
pub_date: "2026-12-15"
# concepts: []
---
## Part 1

We're simulating an extremely simple computer, with only two instructions (and
two forms of optional conditions after them). The program we give it looks a lot
like Python, as a matter of fact;[^more-like-ruby] with [a small modification](https://docs.python.org/3/faq/programming.html#id23)
to the optional condition parts, one _could_ use a function like [`exec()`](https://docs.python.org/3/builtins/functions.html#exec)
to run the puzzle input as code. But using `exec()` to run untrusted code is a
_very_ bad idea, so let's come up with a different way to represent and execute
these instructions.

[^more-like-ruby]: Although I've been told it looks more like Ruby; I saw a few
Ruby solutions that used `eval` to run the input as Ruby code directly.

- The two kinds of instructions are very similar to each other: one involves
_adding_ the accumulator to a value, and the other involves _subtracting_ the
accumulator from a value. This means we can think of each instruction as doing
`acc = x + sign * acc`, where `x` is some integer value, and `sign` is either
`1` or `-1` depending on whether we're adding or subtracting.
- The two forms of conditions are also very similar to each other: one checks if
the accumulator is _less_ than a value, and the other checks if it's _greater_
than a value. This means we can think of the conditions as checking whether
`acc condition threshold`, where `threshold` is some integer value, and
`condition` is either `<` or `>`.

This suggests that we could represent each instruction with four related values:
`sign` and `x` for applying the instruction to an accumulator, and `condition`
and `threshold` for checking its condition for an accumulator. We can easily
create a class to hold these values -- I chose to use a [`typing.NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple),
-- and create some methods that handle both tasks. (Note that, in the case of an
instruction _without_ a condition, I give `condition` the [obvious](https://pep20.org/#obvious)
value of `None`.)

```py title="2026\day11\solution.py"
from typing import Literal, NamedTuple

# NOTE Instructions are modeled such that acc turns to x + sign * acc if
# the condition applies to acc.
class Instruction(NamedTuple):
    sign: Literal[1, -1]
    x: int
    condition: Literal["<", ">"] | None
    threshold: int

    def do(self, acc: int) -> int:
        """Apply this instruction to a value."""
        return self.x + self.sign * acc

    def applies_to(self, acc: int) -> bool:
        """
        Return whether this instruction's condition applies to `acc`.
        """
        match self.condition:
            case "<":
                return acc < self.threshold
            case ">":
                return acc > self.threshold
            case None:
                return True
    ...
```

As it stands, this class does almost everything we need; the only thing it's
missing is a way to parse a line of text and turn it into an `Instruction`. But
it's easy to add a method for this -- which we'll decorate with [`@classmethod`](https://docs.python.org/3/builtins/functions.html#classmethod),
so we can call it on the class like `Instruction.parse(...)`.

Most of the necessary parsing work can be done with [regular expressions](https://docs.python.org/3/howto/regex.html)
using the standard-library [`re`](https://docs.python.org/3/library/re.html)
module; you can test the regular expression I've written for this puzzle
[here on regex101](https://regex101.com/r/EhVA45/1).

```py title="2026\day11\solution.py" ins={1,4-6,10-21} ins=", Self"
import re
from typing import Literal, NamedTuple, Self

INSTRUCTION_REGEX = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$",
)

class Instruction(NamedTuple):
    ...
    @classmethod
    def parse(cls, line: str) -> Self:
        match = INSTRUCTION_REGEX.match(line)
        assert match is not None
        x_add, x_sub, condition, threshold = match.groups()
        assert condition in ("<", ">", None)
        return cls(
            sign=1 if x_add else -1,
            x=int(x_add or x_sub),
            condition=condition,
            threshold=int(threshold) if threshold is not None else 0,
        )
    ...
```

Running the computer's program then becomes a straightforward matter of starting
the accumulator with the item number 2026, and then doing each instruction where
the condition applies to the current accumulator value.

```py title="2026\day11\solution.py"
ITEM_NUMBER = 2026
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        instructions = [Instruction.parse(line) for line in self.input]
        acc = ITEM_NUMBER
        for inst in instructions:
            if inst.applies_to(acc):
                acc = inst.do(acc)
        return acc
```

This part almost felt like a more limited version of [2024 Day 17](/solutions/2024/day/17)
(which also had us simulating a program on a computer with very few kinds of
instructions). I like it. I get a kick out of this type of puzzle for some
reason.

## Part 2

It seems that we're using this computer all wrong: we weren't supposed to put
the item number 2026 _into_ the program, but we were supposed to come up with
all possible items numbers that would bring 2026 _out_ from the program! In
other words, we're effectively doing these instructions _backwards_ from output
to all possible inputs.

This makes it a good day to use a [`range`](https://docs.python.org/3/library/stdtypes.html#typesseq-range).
The instructions are such that entire ranges of integers will get transformed at
a time, and the only operations involved are simple additions, subtractions, and
maybe splitting a range into a transformed and non-transformed part. In this
way, it almost reminds me of [2023 Day 5](/solutions/2023/day/5), which also
involved doing this kind of transformation to many ranges.

In fact, because our ultimate answer will be the number of integers in all of
these ranges, it also reminds me of [2025 Day 5](/solutions/2025/day/5), where
Part 2 asked us this same question of several pre-defined ranges. There is of
course a naive way of totaling the lengths of many ranges --
`sum(len(r) for r in ranges)` -- but the key that day was to _merge_ overlapping
ranges together to prevent the overcounting that would otherwise happen. So
here, I've taken the liberty of pulling the range-merging part out of my
solution for that day and cleaning it up a bit.

```py title="2026\day11\solution.py" ins={1}
from operator import attrgetter

def merge_ranges(ranges: list[range]) -> list[range]:
    merged: list[range] = []
    for r in sorted(ranges, key=attrgetter("start")):
        if not r:  # Skip empty ranges
            continue
        if merged and r.start <= merged[-1].stop:
            merged[-1] = range(merged[-1].start, max(merged[-1].stop, r.stop))
        else:
            merged.append(r)
    return merged
```

Let's also implement the _other_ operations we'll be doing with ranges: doing
the _inverse_ of an instruction to a range, and splitting a range into two parts
based on an instruction's condition. Both of these operations relate to their
instruction, so they may as well be methods of the `Instruction` class from
before.

- `undo_range()` will "undo" an instruction to a range. To do this, we just take
the `start`/`stop` values of the range and this instruction's `x` value, and
subtract one from the other; the correct order for the subtraction will depend
on this instruction's `sign` value.

    The reason I handle both cases for `sign` separately, rather than doing some
    unified arithmetic involving `sign` itself, is because in the negative case,
    keeping the range _increasing_ for consistency would force me to flip the
    endpoints. This leads me to do a bit of extra work to avoid off-by-one
    errors with the endpoints, in a way that's slightly less annoying if I
    handle the negative case [explicitly](https://pep20.org/#explicit).
- `split_range()` will partition a range into two ranges: the range wherein this
instruction's condition holds, and the range wherein it doesn't. This involves
getting the point at which the ranges should be cut -- the _median_ of the range
start, the range stop, and the threshold -- and creating two new ranges based on
that cut.

    Note that I also handle all three cases for `condition` separately, for
    similar reasons. (Plus, if the condition is `None` and thus always holds, I
    can just return the original range as the values where it holds, and an
    empty range as the values where it doesn't.)

```py title="2026\day11\solution.py"
class Instruction(NamedTuple):
    ...
    def undo_range(self, r: range) -> range:
        """Apply the inverse of this instruction to a range."""
        match self.sign:
            case 1:
                return range(r.start - self.x, r.stop - self.x)
            case -1:
                # NOTE The endpoints are flipped, so the old range stop
                # is decremented, and the new range stop is incremented.
                return range(self.x - (r.stop - 1), (self.x - r.start) + 1)

    def split_range(self, r: range) -> tuple[range, range]:
        """
        Partition a range into values where this instruction's condition
        holds and values where it doesn't.
        """
        match self.condition:
            case "<":
                cut = sorted([r.start, self.threshold, r.stop])[1]
                return range(r.start, cut), range(cut, r.stop)
            case ">":
                # NOTE The condition holds for acc >= threshold + 1.
                cut = sorted([r.start, self.threshold + 1, r.stop])[1]
                return range(cut, r.stop), range(r.start, cut)
            case None:
                return r, range(r.start, r.start)
```

:::tip
While the [`statistics.median()`](https://docs.python.org/3/library/statistics.html#statistics.median)
function does exist for getting the median of a list of values, there's a neat
idiom for getting the median of exactly _three_ values that doesn't require any
imports: `sorted([a, b, c])[1]`. This can also be modified to get the median of
any constant _odd_ number of values.
:::

We are now ready to apply the instructions backwards. Starting with the range
containing only 2026, at each instruction going in reverse we take all the
ranges we have and map them to the previous ranges that must have produced them;
then we merge the overlapping ranges, and repeat until all instructions have
been processed.

Of course, if we were going _forwards_, one of two things could happen at each
instruction:

1. If the condition doesn't hold, the values become unchanged.
2. If the condition does hold, the values become changed by doing the
instruction to them.

So to do this backwards, these two cases must each be handled backwards:

1. To handle the case where the values became _unchanged_, we get the original
values by _doing nothing_, and we take those original values where the condition
_didn't_ hold.
1. To handle the case where the values became _changed_, we get the original
values by _undoing_ the instruction (using our `undo_range()` method), and we
take those original values where the condition _did_ hold.

```py title="2026\day11\solution.py"
...

class Solution(StrSplitSolution):
    def part_2(self) -> int:
        instructions = [Instruction.parse(line) for line in self.input]
        ranges = [range(ITEM_NUMBER, ITEM_NUMBER + 1)]
        # Each instruction will be "undone" from last to first
        for inst in reversed(instructions):
            mapped: list[range] = []
            for r in ranges:
                # If the condition doesn't hold, the original values
                # would be unchanged by this instruction
                _, unchanged = inst.split_range(r)
                # If the condition holds, the original values would have
                # this instruction done to them; it must be "undone"
                changed, _ = inst.split_range(inst.undo_range(r))
                mapped.extend([unchanged, changed])
            ranges = merge_ranges(mapped)
        # NOTE This snippet works to count the items in all ranges
        # because they have been merged, and thus they have no overlap.
        return sum(len(r) for r in ranges)
```

And just like that, we've found all the different ranges of input values that
would've produced 2026 as an output!
