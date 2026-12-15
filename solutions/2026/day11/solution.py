# https://adventofcode.com/2026/day/11

from operator import attrgetter
import re
from typing import Literal, NamedTuple, Self

from ...base import StrSplitSolution, answer


INSTRUCTION_REGEX = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$",
)
ITEM_NUMBER = 2026


# NOTE Instructions are modeled such that acc turns to x + sign * acc if
# the condition applies to acc.
class Instruction(NamedTuple):
    sign: Literal[1, -1]
    x: int
    condition: Literal["<", ">"] | None
    threshold: int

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

    def do(self, acc: int) -> int:
        """Apply this instruction to `acc`."""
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



class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 11.
    """
    _year = 2026
    _day = 11

    @answer(38347073)
    def part_1(self) -> int:
        instructions = [Instruction.parse(line) for line in self.input]
        acc = ITEM_NUMBER
        for inst in instructions:
            if inst.applies_to(acc):
                acc = inst.do(acc)
        return acc

    @answer(144549295777798)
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
