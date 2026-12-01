# https://adventofcode.com/2024/day/25

from itertools import combinations

from ...base import StrSplitSolution, answer


def parse_schematic(schematic: str) -> set[tuple[int, int]]:
    return {
        (r, c)
        for r, row in enumerate(schematic.splitlines())
        for c, char in enumerate(row)
        if char == "#"
    }


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2024 Day 25.
    """
    _year = 2024
    _day = 25

    separator = "\n\n"

    @answer(2835)
    def part_1(self) -> int:
        schematics = [parse_schematic(block) for block in self.input]
        # Count schematic pairs where the filled cells don't overlap
        # NOTE Lock pins and key pins grow towards each other from
        # opposite ends, so a lock/key pair fits if their filled cells
        # don't overlap. Also, lock/lock and key/key pairs do overlap in
        # their shared filled top/bottom row, so they're never counted.
        return sum(not (s1 & s2) for s1, s2 in combinations(schematics, 2))
