# https://adventofcode.com/2026/day/4

from ...base import StrSplitSolution, answer


def min_num_instructions(barcode: str) -> int:
    # NOTE For n instructions to work, every n colors in the barcode
    # should give up to one unique color (not counting "?"). Thus, we
    # can return the first size for which this is true at all offsets.
    for size in range(1, len(barcode) + 1):
        if all(
            len(set(barcode[offset::size]) - {"?"}) <= 1
            for offset in range(size)
        ):
            return size
    assert False  # The length of the barcode itself will always work


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 4.
    """
    _year = 2026
    _day = 4

    @answer(7973)
    def part_1(self) -> int:
        return sum(min_num_instructions(line) for line in self.input)

    @answer(1919)
    def part_2(self) -> int:
        return min_num_instructions("".join(self.input))
