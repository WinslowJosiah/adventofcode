# https://adventofcode.com/2026/day/10

from collections.abc import Iterator
from collections import deque
from math import prod
from typing import NamedTuple

from ...base import StrSplitSolution, answer
from ...utils.grids import GridPoint, neighbors, parse_grid
from ...utils.pathfinding import find_shortest_paths


type Node = tuple[GridPoint, ...]


# NOTE find_shortest_paths needs a state with a node property.
class State(NamedTuple):
    node: Node


def solve_region(region: str) -> tuple[int, int]:
    grid = parse_grid(region.splitlines(), ignore_chars="#")
    robots = tuple(k for k, v in grid.items() if v == "@")
    shelters = tuple(k for k, v in grid.items() if v == "S")

    # Precalculate all possible moves from each point
    moves_from = {
        point: [
            neighbor if neighbor in grid else point
            for neighbor in neighbors(point, num_directions=4)
        ]
        for point in grid
    }

    # Find the distance of each point from the shelters
    distances = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        point = queue.popleft()
        for neighbor in moves_from[point]:
            if neighbor not in distances:
                distances[neighbor] = distances[point] + 1
                queue.append(neighbor)
    total_robot_cost = sum(distances[p] for p in robots)

    def get_transitions(s: State) -> Iterator[tuple[State, int]]:
        for next_node in zip(*(moves_from[p] for p in s.node)):
            yield (State(next_node), 1)

    # NOTE The second argument of this heuristic function will always be
    # the end node (the shelter locations). We can ignore it here.
    def heuristic(robots: Node, _: Node) -> int:
        return max(distances[r] for r in robots)

    # Find length of shortest way of broadcasting instructions to bring
    # all robots to shelters
    path_result = find_shortest_paths(
        start_states=[State(robots)],
        end_node=shelters,
        get_transitions=get_transitions,
        heuristic=heuristic,
        find_all_paths=False,  # HACK Finding all paths is too slow!
    )
    group_cost = path_result.distance

    return total_robot_cost, group_cost


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 10.
    """
    _year = 2026
    _day = 10

    separator = "\n\n"

    @answer((31473598464, 798033600))
    def solve(self) -> tuple[int, int]:
        region_solutions = [solve_region(region) for region in self.input]
        part_1, part_2 = zip(*region_solutions)
        return prod(part_1), prod(part_2)
