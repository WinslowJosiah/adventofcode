# https://adventofcode.com/2026/day/2

from collections.abc import Sequence
from itertools import cycle

from ...base import TextSolution, answer


COLORS = "roygbv"


class Solution(TextSolution):
    """
    Solution for Advent of Code 2026 Day 2.
    """
    _year = 2026
    _day = 2

    def _solve(self, program: Sequence[str]) -> int:
        # These will be the colored waypoints ahead of us
        colors = cycle(COLORS)
        next(colors)  # Skip initial waypoint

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

    @answer(3672)
    def part_1(self) -> int:
        program = self.input.strip()
        return self._solve(program)

    @answer(5959)
    def part_2(self) -> int:
        # NOTE We want same colors grouped together to maximize full
        # loops, and we want the groups ordered going backwards around
        # the color cycle to maximize the distance between each group.
        # This starts at the first color (color #0) and goes backwards.
        color_order = [COLORS[-i] for i in range(len(COLORS))]
        program = sorted(self.input.strip(), key=color_order.index)
        return self._solve(program)
