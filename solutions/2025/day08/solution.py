# https://adventofcode.com/2025/day/8

from itertools import combinations
from math import dist, prod

from ...base import StrSplitSolution, answer
from ...utils.unionfind import UnionFind


type Box = tuple[int, ...]


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2025 Day 8.
    """
    _year = 2025
    _day = 8

    @answer((164475, 169521198))
    def solve(self) -> tuple[int, int]:
        boxes: list[Box] = [
            tuple(map(int, line.split(","))) for line in self.input
        ]
        # Sort each pair by their Euclidean distance to each other
        pairs = sorted(combinations(boxes, 2), key=lambda pair: dist(*pair))

        part_1, part_2 = None, None
        uf = UnionFind(boxes)
        num_initial_pairs = 10 if self.testing else 1000

        # Make each connection from closest to farthest
        for i, (box1, box2) in enumerate(pairs, start=1):
            uf.union(box1, box2)

            # If all the initial connections have been made, get the
            # answer for Part 1
            if i == num_initial_pairs:
                part_1 = prod(sorted(uf.set_sizes, reverse=True)[:3])

            # If there is only one circuit, get the answer for Part 2
            if len(uf.set_sizes) == 1:
                part_2 = box1[0] * box2[0]

            if part_1 is not None and part_2 is not None:
                break
        else:
            assert False  # We will always get both answers

        return part_1, part_2
