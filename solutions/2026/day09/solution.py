# https://adventofcode.com/2026/day/9

from collections.abc import Callable
from collections import deque

from ...base import StrSplitSolution, answer
from ...utils.grids import (
    Direction, Grid, GridPoint, add_points, neighbors, parse_grid,
    subtract_points,
)
from ...utils.unionfind import UnionFind


OBSTRUCTION = "#"
TRACES = {
    "|": (Direction.UP.offset, Direction.DOWN.offset),
    "-": (Direction.RIGHT.offset, Direction.LEFT.offset),
    "F": (Direction.RIGHT.offset, Direction.DOWN.offset),
    "7": (Direction.DOWN.offset, Direction.LEFT.offset),
    "L": (Direction.UP.offset, Direction.RIGHT.offset),
    "J": (Direction.UP.offset, Direction.LEFT.offset),
}
TRACE_BY_OFFSETS = {frozenset(v): k for k, v in TRACES.items()}
TRACE_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
TRANSLATION_TABLE = str.maketrans("|-F7LJ.#", "│─┌┐└┘·█")


def grid_to_string(grid: Grid[str]) -> str:
    width = max(c for _, c in grid) + 1
    height = max(r for r, _ in grid) + 1
    result = "\n".join(
        "".join(grid[r, c] for c in range(width))
        for r in range(height)
    )
    return result.translate(TRANSLATION_TABLE)


class TraceSolver:
    """
    Class for repairing a grid of damaged traces. Every non-obstructed
    point in the grid should have exactly two edges connected to it,
    with each possible set of two edges corresponding to a unique trace.
    The grid is continually updated to reflect the state of the solver.

    Based on the `CircuitBoard` class by tmbarker on GitHub, from his C#
    solution to Advent of Code 2026 Day 9.
    https://github.com/tmbarker/advent-of-code/blob/main/Solutions/Y2026/D09
    """
    def __init__(self, grid: Grid[str]):
        self.grid = grid
        # Pairs of points which are connected to each other
        self.connected: dict[GridPoint, set[GridPoint]] = {}
        # Pairs of points we don't yet know are connected
        self.undecided: dict[GridPoint, set[GridPoint]] = {}
        # Disjoint sets of points connected in segments of edges
        self.segments: UnionFind[GridPoint] = UnionFind()
        # Points yet to be repaired
        self.pending: deque[GridPoint] = deque()

        # Initialize helper data structures
        for point, tile in self.grid.items():
            if tile == OBSTRUCTION:
                continue
            # This point is connected to nothing yet
            self.connected[point] = set()
            # We don't know which of the point's neighbors it's
            # connected to - but we know it's not connected to
            # obstructions or tiles outside the grid
            self.undecided[point] = {
                n for n in neighbors(point, num_directions=4)
                if self.grid.get(n, OBSTRUCTION) != OBSTRUCTION
            }
            # This point is in its own segment
            self.segments.add(point)
            # This point has yet to be repaired
            self.pending.append(point)

        # Initialize all existing undamaged traces
        for point, tile in self.grid.items():
            if tile not in TRACES:
                continue
            # Traces only have edges in the directions they define
            others = {add_points(point, offset) for offset in TRACES[tile]}
            self.decide_edges_of(point, lambda other: other in others)

    def decide_edge(self, a: GridPoint, b: GridPoint, connect: bool):
        """Decide whether `a` and `b` should have an edge."""
        # Whether A and B connect is now known
        self.undecided[a].remove(b)
        self.undecided[b].remove(a)
        # If A and B should connect, connect them and merge the segments
        if connect:
            self.connected[a].add(b)
            self.connected[b].add(a)
            self.segments.union(a, b)
        # A and B are still pending repair
        self.pending.extend((a, b))
        # Try placing traces at A and B
        for point in (a, b):
            # If this point doesn't yet have two edges, skip it
            if len(edges := self.connected[point]) != 2:
                continue
            # Find and place the correct trace
            offsets = [subtract_points(other, point) for other in edges]
            self.grid[point] = TRACE_BY_OFFSETS[frozenset(offsets)]

    def decide_edges_of(
            self,
            point: GridPoint,
            connect_to: Callable[[GridPoint], bool],
    ):
        """
        Decide whether `point` should have an edge with each of its
        undecided neighbors.
        """
        # HACK We collect these values in a list before iterating,
        # because decide_edge mutates them.
        for other in list(self.undecided[point]):
            self.decide_edge(point, other, connect_to(other))

    def repair(self):
        """Repair all pending points by enforcing local edge rules."""
        while self.pending:
            point = self.pending.popleft()
            num_edges = len(self.connected[point])
            num_undecided = len(self.undecided[point])
            assert (
                num_edges + num_undecided >= 2
            ), f"{point} has too few potential edges"

            # If this point has 2 connected edges, don't connect more
            if num_edges == 2:
                self.decide_edges_of(point, lambda _: False)
            # If connecting all remaining edges leads to 2 connected
            # edges, connect those remaining edges
            elif num_edges + num_undecided == 2:
                self.decide_edges_of(point, lambda _: True)

    # REVIEW To prevent premature loops, we add the single local rule
    # that no connection may close a loop prior to the completion of the
    # entire single-segment loop. This works for AoC, but a more general
    # solver would use backtracking (which is difficult to add here!).
    def prevent_premature_loops(self) -> bool:
        """
        Enforce the rule that all traces must be connected into a single
        loop, and prevent the closing of earlier loops. Return whether
        any new edges were decided.
        """
        # If all points are already connected, our work is done
        # NOTE We'll never have to make the very last connection here,
        # because it would've already been forced by the other rules.
        if len(self.segments.set_sizes) == 1:
            return False

        decided_any_edges = False
        # HACK We collect these values in a list before iterating,
        # because decide_edge mutates them.
        for point in list(self.connected.keys()):
            for other in list(self.undecided[point]):
                # If both points are in the same segment, don't connect
                # them (as making that connection would close a loop)
                if self.segments.find(point) == self.segments.find(other):
                    self.decide_edge(point, other, False)
                    decided_any_edges = True
        return decided_any_edges


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 9.
    """
    _year = 2026
    _day = 9

    def _solve(self, single_loop: bool = False) -> int:
        grid = parse_grid(self.input)
        self.debug("Grid before:")
        self.debug(grid_to_string(grid))

        solver = TraceSolver(grid)
        solver.repair()
        if single_loop:
            while solver.prevent_premature_loops():
                solver.repair()
            assert (
                all(len(c) == 2 for c in solver.connected.values())
            ), "some traces are not part of the loop"
        assert all(
            point in solver.connected[other]
            for point, others in solver.connected.items()
            for other in others
        ), "inconsistent connections"

        self.debug("Grid after:")
        self.debug(grid_to_string(grid))
        # Calculate print time (sum of base time * position factor)
        return sum(
            TRACE_TIMES.get(trace, 0) * (1 + row + 1000 * column)
            for (row, column), trace in grid.items()
        )

    @answer(7976009703)
    def part_1(self) -> int:
        return self._solve()

    @answer(8752893467)
    def part_2(self) -> int:
        return self._solve(single_loop=True)
