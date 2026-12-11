# https://adventofcode.com/2026/day/8

from math import isqrt

from ...base import StrSplitSolution, answer


def parse_password_info(lines: list[str]) -> tuple[str, int, int]:
    seed, *numbers = (line.split()[-1] for line in lines)
    start_pos, length = map(int, numbers)
    return seed, start_pos, length


def triangular_number(index: int) -> int:
    """Triangular number at given index."""
    return index * (index + 1) // 2


def integer_triangular_root(value: int) -> int:
    """Largest integer `n` where `triangular_number(n) <= value`."""
    return (isqrt(8 * value + 1) - 1) // 2


def letter_at(index: int, seed: str) -> str:
    """Letter at given index of the extended password string."""
    # Retrieve letter from seed if possible
    if index < len(seed):
        return seed[index]

    appended_index = index - len(seed)
    # NOTE The total number of appended characters will be a triangular
    # number. A window starting at index i into the extended string
    # becomes a block starting at index T(i) into the appended portion,
    # and vice versa.
    window_start = integer_triangular_root(appended_index)
    block_start = triangular_number(window_start)
    block_index = appended_index - block_start

    # NOTE The window has N letters, and starts at index N - 1; thus,
    # the end of the window is at index (N - 1) + (N - 1), or
    # window_start + window_start.
    window_end = window_start + window_start
    # Retrieve letter from end of window going backwards (because it's
    # been reversed before being appended)
    return letter_at(window_end - block_index, seed)


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 8.
    """
    _year = 2026
    _day = 8

    def _solve(self, offset: int = 0) -> str:
        seed, start_pos, length = parse_password_info(self.input)
        start_pos += offset  # Shift start position for Part 2
        start_index = start_pos - 1

        password = "".join(
            letter_at(i, seed)
            for i in range(start_index, start_index + length)
        )
        return password

    @answer("sdpbwhcbpghcssbw")
    def part_1(self) -> str:
        return self._solve()

    @answer("dppcsdpghwbsdpgc")
    def part_2(self) -> str:
        return self._solve(offset=100_000_000_000_000)
