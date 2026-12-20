---
year: 2026
day: 12
title: "Unfathomable Workshop"
slug: 2026/day/12
pub_date: "2026-12-20"
# concepts: []
---
## Part 1

Another day, another grid puzzle. Today, we're tasked with walking all the way
to the back of Santa's workshop... which is harder than it sounds, because it's
_way_ [bigger on the inside](https://en.wikipedia.org/wiki/TARDIS).

The workshop comprises several rooms, each with a "mundane" layout when used
as-is and a "recursive" layout when used as shorthand for a larger room
structure. As usual, the first step to take would be to parse the room
schematics as they appear in the puzzle input; first `Room "X":` where `X` is a
room name in quotes, then the recursive layout grid, then the mundane layout
grid. (I'll be using the same custom [`grids` module](https://github.com/WinslowJosiah/adventofcode/blob/main/solutions/utils/grids.py)
I also used on Days [3](/solutions/2026/day/3), [6](/solutions/2026/day/6), [9](/solutions/2026/day/9),
and [10](/solutions/2026/day/10) this year.)

```py title="2026\day12\solution.py"
def parse_room(block: str) -> tuple[str, Grid[str], Grid[str], int]:
    name_text, *grids_text = block.split("\n\n")
    _, name, _ = name_text.split('"')
    recursive_lines, mundane_lines = map(str.splitlines, grids_text)

    size = len(recursive_lines[0])
    recursive = parse_grid(recursive_lines)
    mundane = parse_grid(mundane_lines)

    return name, recursive, mundane, size
```

The way I decided to organize them is to put the recursive layouts and mundane
layouts in their own `dict`s, mapping the rooms' names to their layouts. (I also
keep track of the size of the grids,[^size-assumptions] because I'll need it for
later.)

[^size-assumptions]: I assume that all the grids, for all the rooms in both
recursive and mundane modes, are square and are all the same size. I also do not
check this -- though the puzzle prompt at least states that grids are all
"square".

```py title="2026\day12\solution.py"
...

class Solution(StrSplitSolution):
    separator = "\n\n\n"

    def part_1(self) -> int:
        recursive_rooms: dict[str, Grid[str]] = {}
        mundane_rooms: dict[str, Grid[str]] = {}
        size = None
        for block in self.input:
            name, recursive, mundane, size = parse_room(block)
            recursive_rooms[name] = recursive
            mundane_rooms[name] = mundane
        assert size is not None  # HACK Make the type checker happy
        ...
```

Once Santa's workshop is fully expanded, it would form a massive grid of wall
tiles and empty tiles, which ultimately come from the bottom-level "mundane
mode" room deployment. Because we'll be walking between each of these mundane
room layouts, it makes sense to examine them in detail, to figure out when -- or
_if_ -- it's possible to walk between mundane rooms.

```text
   v       v       v       v
 ##.##   ##.##   ##.##   ##.##
 ##..#   ##..#   ###.#   #..##
>..#..< >..#..< >..#..< >..#..<
 #...#   #..##   #.###   ##..#
 ##.##   ##.##   ##.##   ##.##
   ^       ^       ^       ^
```

One thing we can quickly notice is that each mundane layout appears to have
passageways at the middle of each outer border -- which I will call "doors".
These doors are the _only_ ways in or out of these mundane rooms. Having noticed
that, we could think of simplifying these mundane room layouts to record only
essential information for our walk: starting from the door in each direction,
what is the shortest distance to all other doors? We could easily find this out
using something like a [breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search)
(almost like we did on [Day 10 Part 1](/solutions/2026/day/10#part-1)).

But before we start implementing anything, we should ask ourselves: how will we
handle the recursive expansions? Simplifying the _mundane_ layouts is all well
and good, but it won't bring the effective map size down to something tractable
by itself; perhaps there's some similar observation we can make about the
_recursive_ layouts, to figure out when -- or _if_ -- it's possible to walk
between recursively-expanded rooms.

Believe it or not, we _can_ say the same thing about the recursively-expanded
rooms that we said about the mundane rooms: **the only ways in or out of them
are via the doors at the middle of each outer border**. It's not at all obvious
-- after all, couldn't you imagine reaching some _other_ passageway that's _not_
in the exact middle? -- but the puzzle input appears to have been specially
constructed so that walking between these expanded rooms is only possible at
their _middle_ doors.

To get a good intuitive sense of this property of these expanded rooms, I'd
recommend checking out [`u/seligman99`'s animated visualization](https://reddit.com/comments/1yixbhz)
of his own solution, as well as studying the below image constructed from one of
his expanded rooms.

:::image-figure[A room after a single recursive expansion. :br **White** = two paths out; **red/green** = one path out, doesn't leave mundane room; **purple** = one path out, _does_ leave mundane room; **gray** = no paths out. :br :small[_(Image from [`seligman` on GitHub](https://github.com/seligman/aoc/blob/master/2026/animations/day_12_flood_p.png); modified by [`u/YOM2_UB` on Reddit](https://reddit.com/comments/1yixbhz/comment/19u1b870y1ow4). Used with permission.)_]]
![A maze consisting of several 19 by 19 tile rooms next to each other. Paths starting from each equally-spaced passageway to the maze's outer edge are given colors based on which portions of the maze they reach; the white path reaches the outer edge in at least two locations, the red paths and green paths reach the outer edge in one location but do not leave their starting rooms, the purple paths reach the outer edge in one location but do leave their starting rooms, and the gray paths do not reach the outer edge. In particular, the outer edges reached by the white path are in the center positions along their sides of the maze.](https://i.imgur.com/px4Cbp2.png)
:::

So since the structures of the mundane and recursive rooms are similar in this
way, we could think of simplifying the _expanded_ room in the same manner, by
recording the shortest distances from each door to the other doors. We would
already have the simplified mundane room data, so this step would in fact be
just as easy as the last -- except we'd have to switch from breadth-first search
to something like [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
(almost like [Day 10 Part 2](/solutions/2026/day/10#part-2)), because at higher
levels of expansion, the distances between rooms could be different from each
other.

Now to put this room-simplifying idea into practice. First, I defined the
locations of the `doors` in each direction (using my custom `Direction` class
from my `grids` module); second, I defined a `dict` called `transitions` for
storing the distances between each possible pair of doors in each room. (Note:
to initially handle the mundane rooms, I define a "room" named `.` with a
distance of 1 between all "doors" -- the simplest way I could think of to define
the mundane-level walking rules in a generalizable manner.)

```py title="2026\day12\solution.py" ins={1-3}
EMPTY = "."
type DirectionPair = tuple[Direction, Direction]
type TransitionCosts = dict[DirectionPair, int]

class Solution(StrSplitSolution):
    ...

    def part_1(self) -> int:
        ...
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
        ...
```

To handle the room expansions/deployments, I alter these `transitions` by
searching for the shortest distances from each door to the other doors (the bulk
of which I do in a separate `simplify_room_from_direction()` function). This is
the same "simplification" process I roughly outlined before -- but because it's
doing sort of the _opposite_ of an expansion (making the bigger map take _less_
storage space), we have to look at the 9 recursive levels and 1 mundane level
_backwards_.

```py title="2026\day12\solution.py"
...

class Solution(StrSplitSolution):
    ...

    def part_1(self) -> int:
        ...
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
        ...
```

And to have `simplify_room_from_direction()` handle the shortest-distance
search when entering a given room from a given direction, I implement something
like breadth-first search:

- Take a distance, location, and incoming direction from the left of a queue.
- If we've seen this location/direction state before, skip it; otherwise, mark
it as visited.
- If the location is outside of the room, we must have exited through a door, so
record the total "cost" of reaching this door and move on.
- Take each possible point we could transition to, and append the new distance,
location, and incoming direction to our queue. (Note: it is here that I restrict
moving into the `#` wall tiles.)

```py title="2026\day12\solution.py" ins={1,3}
from collections import deque

WALL = "#"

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
    queue = deque([(0, doors[entry_direction], entry_direction)])
    while queue:
        cost, point, incoming = queue.popleft()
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
                queue.append(
                    (cost + transition_cost, next_point, next_incoming)
                )

    return exit_costs
```

This looks like it does what we want it to do, and it _almost_ does... but
there's one important thing I mentioned before that this code _doesn't_ take
into account. Can you figure out what it is?

When I explained how we could simplify recursive rooms in the same way as
mundane rooms, I mentioned in passing that once the rooms have been expanded,
the distances between the rooms _could be different_. This means breadth-first
search _isn't_ the right way to do it, because it assumes that the distances
between any two states _are the exact same_. And so, I mentioned that we'd need
to switch the approach here to instead use Dijkstra's algorithm.

Don't worry, we don't need to change much here. As I said on [Day 10](/solutions/2026/day/10),
Dijkstra's algorithm is just a fancy breadth-first search; they use the exact
same queue-based process, except Dijkstra's algorithm uses a [priority queue](https://en.wikipedia.org/wiki/Priority_queue)
instead of a regular queue, allowing for items to be pulled out in order of
their _priority_ instead of in order of their _insertion_. So instead of using
[`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque)
like usual, we can use the relevant functions from Python's [`heapq`](https://docs.python.org/3/library/heapq.html)
library.

`heapq` will treat a regular old `list` as a "min-heap", which allows the
_smallest_ item to be popped from it each time. This means a `list` of `tuple`s
can be made to behave just like a priority queue, with the first value in each
`tuple` behaving like its "priority".

```py
>>> from heapq import heappop, heappush
>>> q = []
>>> heappush(q, (2, "A"))
>>> heappush(q, (5, "B"))
>>> heappush(q, (4, "C"))
>>> heappush(q, (1, "D"))
>>> heappush(q, (3, "E"))
>>> while q:
...     print(heappop(q))
(1, "D")
(2, "A")
(3, "E")
(4, "C")
(5, "B")
```

Because here we want to pop the queue item with the smallest "cost" each time,
we just need to make sure the "cost" appears _first_ in each `tuple`, and we're
mostly good to go. From there, the only differences are in the exact syntax for
using them.

- To create our priority queue, instead of the `deque()` constructor, we use
`heapq.heapify()` after our initial list of items is created.[^heapify]
- To pop an item from our priority queue, instead of `deque.popleft()`, we use
`heapq.heappop()`.
- To push an item onto our priority queue, instead of `deque.append()`, we use
`heapq.heappush()`.

[^heapify]: `heapq.heapify()` is for ordering the items in the list in the
specific way required for the other functions to work; read up on the
[heap data structure](https://en.wikipedia.org/wiki/Heap_(data_structure)) for
details on exactly what that ordering is.

    In this case, though, it's actually _not_ strictly necessary for us to do
    this, because we only have one queue item to start with. But I include it to
    be [explicit](https://pep20.org/#explicit) about this requirement in
    general, so we're less likely to forget about it when it becomes important.

```py title="2026\day12\solution.py" del={1,14,17,19,27-29} ins={2,15-16,18,20,30-33} {12-13}
from collections import deque
from heapq import heapify, heappop, heappush

def simplify_room_from_direction(
        room: Grid[str],
        entry_direction: Direction,
        doors: dict[Direction, GridPoint],
        transitions: dict[str, TransitionCosts],
) -> dict[Direction, int]:
    ...
    # Start at this door coming from this entry direction
    # NOTE This is essentially Dijkstra's algorithm, i.e. BFS with a
    # priority queue instead of a regular queue.
    queue = deque([(0, doors[entry_direction], entry_direction)])
    priority_queue = [(0, doors[entry_direction], entry_direction)]
    heapify(priority_queue)
    while queue:
    while priority_queue:
        cost, point, incoming = queue.popleft()
        cost, point, incoming = heappop(priority_queue)
        ...
        for (from_, to), transition_cost in transitions[room[point]].items():
            ...
            # Only make this transition if not moving into a wall
            # (moving out of the room is okay)
            if room.get(next_point) != WALL:
                queue.append(
                    (cost + transition_cost, next_point, next_incoming)
                )
                heappush(
                    priority_queue,
                    (cost + transition_cost, next_point, next_incoming),
                )
    ...
```

We've now taken care of almost everything. Now we just have to find our final
answer: what's the shortest distance from the left side of Santa's full-size
workshop to the right side? Santa's workshop is made of one fully-expanded
instance of room `T`, so after our room simplifications, we can get the cost of
transitioning from the left to the right of room `T` -- _minus 1_, because we've
been getting the costs of stepping _one step outside_ of the rooms, and we want
to stay inside this room instead.

```py title="2026\day12\solution.py"
...

class Solution(StrSplitSolution):
    ...

    def part_1(self) -> int:
        ...
        # Get final transition cost for Room "T" from left to right
        # NOTE The path is considered to end just outside the right door
        # of the room, so we subtract 1 to compensate.
        return transitions["T"][Direction.LEFT, Direction.RIGHT] - 1
```

A bit difficult for the final day of Advent of Code... but we eventually got to
a solution, after quite a long walk.[^bad-pun]

[^bad-pun]: Bad pun, I know.

## Part 2

With that, Advent of Code 2026 is over! This is the second year that the event
has lasted 12 days instead of 25, and I think the difficulty curve has been
tuned well to fit; I found more of the days difficult or tricky this year than
last year, which is good. My only complaint is that Day 12's _multiple_ levels
of "recursive expansion" deserved to be in an earlier day's Part 2, rather than
the sole part of the final day.

Check out [the previous solutions](/solutions/2026) I've published if you've
missed any; the increased difficulty of some of the days may make it helpful to
look at someone else's solution and explanation of how they arrived at it. For
example, I tried to ensure my [Day 7](/solutions/2026/day/7) solution writeup
included a decently thorough explanation of the technique I used -- in a way
that you could make use of even _without_ a fancy external library.

Thank you for reading, and happy holidays!
