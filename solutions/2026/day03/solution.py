# https://adventofcode.com/2026/day/3

from itertools import product

from ...base import StrSplitSolution, answer
from ...utils.grids import add_points, parse_grid, subtract_points


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 3.
    """
    _year = 2026
    _day = 3

    def _solve(self, grid_aligned: bool) -> int:
        points = parse_grid(self.input, ignore_chars=".").keys()

        num_squares = 0
        # Each pair of points could form one side of a square
        for p1, p2 in product(points, repeat=2):
            dr, dc = subtract_points(p2, p1)
            # To avoid counting duplicate squares, only consider sides
            # extending to the lower-right (but not straight down)
            if dr < 0 or dc <= 0:
                continue
            # Grid-aligned squares must have this side extend straight
            # to the right
            if grid_aligned and dr != 0:
                continue

            # We can get the square's other corners by moving clockwise
            # from both initial corners
            offset = (dc, -dr)
            p3, p4 = add_points(p1, offset), add_points(p2, offset)
            if p3 in points and p4 in points:
                num_squares += 1

        return num_squares

    @answer(327)
    def part_1(self) -> int:
        return self._solve(grid_aligned=True)

    @answer(1242)
    def part_2(self) -> int:
        return self._solve(grid_aligned=False)
