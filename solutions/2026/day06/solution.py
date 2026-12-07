# https://adventofcode.com/2026/day/6

from collections import defaultdict
from typing import Literal, NamedTuple

from ...base import StrSplitSolution, answer
from ...utils.grids import Grid, GridPoint, add_points, subtract_points


type Graph[Node] = dict[Node, set[Node]]


def parse_graph(lines: list[str]) -> Graph[int]:
    graph: Graph[int] = defaultdict(set)
    for line in lines:
        node_text, neighbors_text = line.split("-")
        node = int(node_text)
        for neighbor in map(int, neighbors_text.split(",")):
            graph[node].add(neighbor)
            graph[neighbor].add(node)
    return graph


def walk_along_border[Node](
        graph: Graph[Node],
        start: Node,
        first_neighbor: Node,
) -> list[Node]:
    """
    Walk from a corner node along the border, starting from `start` and
    walking in the direction of `first_neighbor`, and return the nodes
    up to the next corner.

    `start` must be a corner node, and `first_neighbor` must be either a
    corner node or an edge node.
    """
    if len(graph[start]) != 2:
        raise ValueError(f"{start!r} is not a corner node")
    if len(graph[first_neighbor]) > 3:
        raise ValueError(f"{first_neighbor!r} is not a corner or edge node")

    border = [start]
    previous_node, current_node = start, first_neighbor
    while True:
        border.append(current_node)
        # If at a corner node (i.e. 2 neighbors), the walk is done
        if len(graph[current_node]) == 2:
            break
        # Walk to next corner/edge node (without retracing our steps)
        previous_node, current_node = current_node, next(
            next_node for next_node in graph[current_node]
            if next_node != previous_node and len(graph[next_node]) <= 3
        )
    return border


def build_grid[Node](graph: Graph[Node]) -> tuple[Grid[Node], int]:
    """
    Build a grid from a graph that has the structure of a complete grid.
    An arbitrary orientation of the grid will be chosen.
    """
    # Choose arbitrary corner (i.e. 2 neighbors) to place at top left
    starting_corner = next(
        node for node, neighbors in graph.items()
        if len(neighbors) == 2
    )
    # Find horizontal/vertical border nodes to put in first row/column
    horizontal_border, vertical_border = (
        walk_along_border(graph, starting_corner, neighbor)
        for neighbor in graph[starting_corner]
    )
    assert (
        len(horizontal_border) == len(vertical_border)
    ), "grid is not square"
    grid_size = len(horizontal_border)

    # Populate first row/column of grid
    grid: Grid[Node] = {}
    for x, node in enumerate(horizontal_border):
        grid[x, 0] = node
    for y, node in enumerate(vertical_border):
        grid[0, y] = node

    # Populate rest of grid using previously populated nodes
    # NOTE The nodes are examined from left to right, row by row.
    # Consider an unpopulated node that has the neighbors L to the left,
    # U above, and D diagonally up-left:
    # D U
    # L ?
    # L and U have exactly two neighbors in common: D, and the
    # unpopulated node. This helps determine which node should go there.
    for y in range(1, grid_size):
        for x in range(1, grid_size):
            left, up = grid[x - 1, y], grid[x, y - 1]
            diagonal_up_left = grid[x - 1, y - 1]
            (grid[x, y],) = (graph[left] & graph[up]) - {diagonal_up_left}

    return grid, grid_size


# NOTE There are 8 symmetries of the square, which we can think of as
# choosing whether or not to do any of three transformations:
# - Swap X and Y (diagonal flip)
# - Negate X (horizontal flip)
# - Negate Y (horizontal flip)
class Symmetry(NamedTuple):
    swap_axes: bool
    sign_x: Literal[1, -1]
    sign_y: Literal[1, -1]


def apply_symmetry(symmetry: Symmetry, point: GridPoint) -> GridPoint:
    x, y = point
    if symmetry.swap_axes:
        x, y = y, x
    return symmetry.sign_x * x, symmetry.sign_y * y


def find_target[Node](
        grid: Grid[Node],
        anchors: dict[Node, GridPoint],
        target_node: Node,
) -> GridPoint:
    """
    Find the coordinates of a target node in a grid, given the
    coordinates of some anchor points. The grid may need to be rotated,
    flipped, and/or translated in order to match the coordinate system.
    """
    required_nodes = set(anchors.keys()) | {target_node}
    required_points = {
        node: point
        for point, node in grid.items()
        if node in required_nodes
    }

    # Define all possible symmetries of the grid
    symmetries = [
        Symmetry(swap_axes, sign_x, sign_y)
        for swap_axes in (False, True)
        for sign_x in (1, -1)
        for sign_y in (1, -1)
    ]

    for symmetry in symmetries:
        # Apply this symmetry to each of the required nodes' points
        node_map = {
            node: apply_symmetry(symmetry, point)
            for node, point in required_points.items()
        }

        # NOTE Once the anchors are placed correctly, they'll all have
        # some constant offset from their expected coordinates. And if
        # this offset is found, it can be added to the target point to
        # get its coordinates.
        offsets = {
            subtract_points(anchor_point, node_map[anchor_node])
            for anchor_node, anchor_point in anchors.items()
        }
        if len(offsets) == 1:
            offset = next(iter(offsets))
            return add_points(node_map[target_node], offset)
    else:
        raise RuntimeError("no correct orientation")


class PuzzleData(NamedTuple):
    anchors: dict[int, GridPoint]
    target: int


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 6.
    """
    _year = 2026
    _day = 6

    TEST_DATA = PuzzleData(
        anchors={1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target=7,
    )
    PUZZLE_DATA = PuzzleData(
        anchors={1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target=2026,
    )

    @answer((1676, "38,52"))
    def solve(self) -> tuple[int, str]:
        graph = parse_graph(self.input)
        grid, grid_size = build_grid(graph)

        # Print grid for debugging
        if self.debugging:
            for y in range(grid_size):
                self.debug(
                    ", ".join(f"{grid[x, y]:4}" for x in range(grid_size))
                )

        assert (
            grid_size % 2 == 1
        ), f"a {grid_size}-size grid has no exact midpoint"
        midpoint = grid_size // 2
        middle_node = grid[midpoint, midpoint]

        data = self.TEST_DATA if self.testing else self.PUZZLE_DATA
        target_point = find_target(grid, data.anchors, data.target)

        return middle_node, ",".join(map(str, target_point))
