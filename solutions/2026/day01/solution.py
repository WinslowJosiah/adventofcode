# https://adventofcode.com/2026/day/1

from collections import Counter
from heapq import nlargest, nsmallest
from math import prod

from ...base import IntSplitSolution, answer


class Solution(IntSplitSolution):
    """
    Solution for Advent of Code 2026 Day 1.
    """
    _year = 2026
    _day = 1

    @answer((369234600, 449414595))
    def solve(self) -> tuple[int, int]:
        counts = Counter(self.input)
        three_most_common = nlargest(3, counts, key=lambda n: counts[n])
        three_least_common = nsmallest(3, counts, key=lambda n: counts[n])
        return prod(three_most_common), prod(three_least_common)
