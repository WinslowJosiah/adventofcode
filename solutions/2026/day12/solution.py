# https://adventofcode.com/2026/day/12

from heapq import heapify, heappop, heappush

from ...base import StrSplitSolution, answer
from ...utils.grids import Direction, Grid, GridPoint, add_points, parse_grid


EMPTY = "."
WALL = "#"
type DirectionPair = tuple[Direction, Direction]
type TransitionCosts = dict[DirectionPair, int]


def parse_room(block: str) -> tuple[str, Grid[str], Grid[str], int]:
    name_text, *grids_text = block.split("\n\n")
    _, name, _ = name_text.split('"')
    recursive_lines, mundane_lines = map(str.splitlines, grids_text)

    size = len(recursive_lines[0])
    recursive = parse_grid(recursive_lines)
    mundane = parse_grid(mundane_lines)

    return name, recursive, mundane, size


def simplify_room_from_direction(
        room: Grid[str],
        entry_direction: Direction,
        doors: dict[Direction, GridPoint],
        transitions: dict[str, TransitionCosts],
) -> dict[Direction, int]:
    # States (i.e. a point and an incoming direction) we've seen before
    visited: set[tuple[GridPoint, Direction]] = set()
    # Cost of leaving the room in some direction
    exit_costs: dict[Direction, int] = {}

    # Start at this door coming from this entry direction
    # NOTE This is essentially Dijkstra's algorithm, i.e. BFS with a
    # priority queue instead of a regular queue.
    priority_queue = [(0, doors[entry_direction], entry_direction)]
    heapify(priority_queue)
    while priority_queue:
        cost, point, incoming = heappop(priority_queue)
        # Skip if we've seen this state before
        if (state := (point, incoming)) in visited:
            continue
        visited.add(state)

        # If we have exited the room
        if point not in room:
            exit_direction = incoming.rotate("CW").rotate("CW")
            assert (
                add_points(point, incoming.offset) == doors[exit_direction]
            ), f"exit point {point} was not through door"
            # Record cost of exiting from this outgoing direction
            exit_costs[exit_direction] = cost
            continue

        # If we're still inside the room, try making all possible
        # transitions to adjacent points in the room
        for (from_, to), transition_cost in transitions[room[point]].items():
            if from_ != incoming:
                continue
            next_point = add_points(point, to.offset)
            next_incoming = to.rotate("CW").rotate("CW")
            # Only make this transition if not moving into a wall
            # (moving out of the room is okay)
            if room.get(next_point) != WALL:
                heappush(
                    priority_queue,
                    (cost + transition_cost, next_point, next_incoming),
                )

    return exit_costs


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 12.
    """
    _year = 2026
    _day = 12

    separator = "\n\n\n"

    @answer(905961868637174)
    def part_1(self) -> int:
        recursive_rooms: dict[str, Grid[str]] = {}
        mundane_rooms: dict[str, Grid[str]] = {}
        size = None
        for block in self.input:
            name, recursive, mundane, size = parse_room(block)
            recursive_rooms[name] = recursive
            mundane_rooms[name] = mundane
        assert size is not None  # HACK Make the type checker happy

        # Define locations of each room's doors
        # NOTE This solution assumes that the only way to pass between
        # rooms is via "doors" in the middle of a room's outer border.
        # It also assumes that this is true at every level of recursive
        # expansion, i.e. all other passageways between expanded rooms
        # are inaccessible besides these middle "doors" at each level.
        doors = {
            Direction.UP: (0, size // 2),
            Direction.RIGHT: (size // 2, size - 1),
            Direction.DOWN: (size - 1, size // 2),
            Direction.LEFT: (size // 2, 0),
        }
        # Define transition costs for mundane rooms
        # NOTE We can treat each empty space tile in the mundane rooms
        # as a "room" that costs 1 to move out of.
        transitions: dict[str, TransitionCosts] = {
            EMPTY: {
                (from_, to): 1
                for from_ in Direction
                for to in Direction
                if from_ != to
            },
        }

        # Work through the levels of deployments/expansions backwards:
        # - 1 mundane mode deployment
        # - 8 recursive expansions + 1 recursive mode deployment
        levels = [mundane_rooms] + [recursive_rooms] * 9
        for rooms in levels:
            # Update transition costs for this level's rooms by
            # simplifying them from each entry direction
            transitions = {
                name: {
                    (from_, to): cost
                    for from_ in Direction
                    for to, cost in simplify_room_from_direction(
                        room, from_, doors, transitions,
                    ).items()
                }
                for name, room in rooms.items()
            }
        # Get final transition cost for Room "T" from left to right
        # NOTE The path is considered to end just outside the right door
        # of the room, so we subtract 1 to compensate.
        return transitions["T"][Direction.LEFT, Direction.RIGHT] - 1
