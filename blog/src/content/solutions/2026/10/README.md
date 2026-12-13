---
year: 2026
day: 10
title: "Icy Expanse"
slug: 2026/day/10
pub_date: "2026-12-13"
# concepts: []
---
## Part 1

Another day, another grid puzzle. In fact, this looks like a _pathfinding_
puzzle -- the kind that I _could_ use my custom [`pathfinding` module](https://github.com/WinslowJosiah/adventofcode/blob/main/solutions/utils/pathfinding.py)
to solve. I won't quite break it out yet, but I _will_ be using the same custom
[`grids` module](https://github.com/WinslowJosiah/adventofcode/blob/main/solutions/utils/grids.py)
I used on Days [3](/solutions/2026/day/3), [6](/solutions/2026/day/6), and [9](/solutions/2026/day/9)
this year; check out my solutions to those if you haven't.

The input is divided into "regions" separated by two consecutive blank lines, so
let's make things a bit simpler and write a function for solving _one_ of these
regions. My `parse_grid()` helper function will turn a list of string lines into
a grid, and we can extract the positions of the robots (`@`) and shelters (`S`)
with some simple generator expressions.[^which-robot-goes-where]

[^which-robot-goes-where]: How do we know which robot goes where? Well, thanks
to the way the input is set up -- with each robot in its own maze heading to its
own shelter, and no robot ever being able to access another robot's maze -- the
robot and shelter locations in the naive order we extract them will correspond
with each other! I thought this would be harder to detect, so that's helpful.

```py title="2026\day10\solution.py"
def solve_region(region: str) -> int:
    grid = parse_grid(region.splitlines(), ignore_chars="#")
    robots = tuple(k for k, v in grid.items() if v == "@")
    shelters = tuple(k for k, v in grid.items() if v == "S")
    ...
```

If you take a look at your puzzle input, you'll realize that the grids really
aren't that big. We could probably get a quick answer by using a simple
[breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search) (or
:abbr[BFS]{title="breadth-first search"}); in fact, let's try it.

This :abbr[BFS]{title="breadth-first search"} will start from the shelter
locations, and find the shortest distance back to each other point in the grid
(including the robots). Much like the :abbr[BFS]{title="breadth-first search"} I
used on [Day 5](/solutions/2026/day/5), we'll use a queue (i.e.
[`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque))
to store grid points we haven't yet seen. We'll also use a `dict` to store the
distances of each point to the shelters.

As grid points are pulled out from the left of the queue, we examine each
possible _neighboring_ point (which I use my `neighbors()` function to find); if
we haven't recorded its distance yet, we record that it's 1 away from the
_previous_ point, and add it to the right of the queue for future examination.
This is guaranteed to find _every_ point's shortest distance to the shelters.

```py title="2026\day10\solution.py" ins={1}
from collections import deque

def solve_region(region: str) -> int:
    ...
    # Find the distance of each point from the shelters
    distances = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        point = queue.popleft()
        for neighbor in neighbors(point, num_directions=4):
            if neighbor not in grid:
                continue
            if neighbor not in distances:
                distances[neighbor] = distances[point] + 1
                queue.append(neighbor)
    return sum(distances[p] for p in robots)
```

The answer we want for each region is the sum of all the robots' shortest
distances to the shelters... and the answer we want for all regions combined is
the _product_ of these distance sums (which we can use `math.prod()` to
calculate).

```py title="2026\day10\solution.py" ins={1}
from math import prod
...

class Solution(StrSplitSolution):
    separator = "\n\n"

    def part_1(self) -> int:
        return prod(solve_region(region) for region in self.input)
```

We were able to solve Part 1 pretty easily without using my `pathfinding`
module. This is simultaneously reassuring and a bit worrying; if it was _this_
easy to solve Part 1, how hard would it be to solve Part 2? I can only hope my
`pathfinding` module is well-equipped enough to handle it.

## Part 2

Instead of the robots being controlled _individually_ to move to their shelters,
they will all be controlled _simultaneously_. Sounds difficult, but this is
exactly the kind of more complex pathfinding that my `pathfinding` module was
made for. So it should handle this task just fine; what was I so worried about?

We'll want to change the region-solving function from before to return an answer
for both parts now, and it's not too difficult to combine all answers from Parts
1 and 2 individually to get their own products.

```py title="2026\day10\solution.py" ins=/def (solve)/ ins="tuple[int, int]" ins=/(region_solutions = \\[).*(\\])/ ins={8-9}
...

class Solution(StrSplitSolution):
    separator = "\n\n"

    def solve(self) -> tuple[int, int]:
        region_solutions = [solve_region(region) for region in self.input]
        part_1, part_2 = zip(*region_solutions)
        return prod(part_1), prod(part_2)
```

Now to make use of my `pathfinding` module. Its main feature is a function
called `find_shortest_paths()`, which I introduced on [2023 Day 17](/solutions/2023/day/17)
and improved on [2024 Day 16](/solutions/2024/day/16). It's a super general way
to find the shortest paths between two nodes in _any_ [graph](https://en.wikipedia.org/wiki/Graph_(data_structure))-like
structure. To use it, it needs to know a few basic things it will use for the
pathfinding:

1. `start_states`: the states we could be in at the start of the path. All of
these start states must have the same _node_ (i.e. be in the same place within
the graph structure), but they could have other info associated with them if
needed, such as facing direction or time spent without turning.
2. `end_node`: the node we have to be on at the end of the path.
3. `get_transitions`: a function that takes a path state, and returns all the
possible _next_ states and their associated costs. These costs could be all the
same in simple cases, or they could be different in cases where it should take
more time, distance, points, etc. to transition to some states than others.
4. (Optionally) `heuristic`: a function that takes two nodes `a` and `b`, and
returns an estimate of the cost of going from `a` to `b`. Choosing the right
heuristic function can lead to a much faster search.

To start using this function, we need to figure out what the nodes are, and what
extra information (if any) the states will store. In this case, the nodes can
simply be the group of locations of all the robots, and the states (which I use
[`typing.NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple)
to define) don't have to store any extra information other than the `node`.

```py title="2026\day10\solution.py"
from typing import NamedTuple

type Node = tuple[GridPoint, ...]

# NOTE find_shortest_paths needs a state with a node property.
class State(NamedTuple):
    node: Node
```

We also have to figure out how to write our `get_transitions` function, to get
each possible next state of a group of robots (the cost of which will always be
1). In this case, I found it convenient to precalculate all possible moves from
each point, into a `dict` I called `moves_from` -- which requires a bit of
rearrangement in our Part 1 distance-finding snippet from before. That way, the
possible moves for each robot can looked up in `moves_from`, and they can be
looked up in parallel for all robots at once with a clever [`zip()`](https://docs.python.org/3/builtins/functions.html#zip)
expression.

```py title="2026\day10\solution.py" ins="tuple[int, int]" ins="moves_from[point]" ins="total_robot_cost =" ins={3-10,25-27} del={18-19}
def solve_region(region: str) -> tuple[int, int]:
    ...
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
            if neighbor not in grid:
                continue
            if neighbor not in distances:
                distances[neighbor] = distances[point] + 1
                queue.append(neighbor)
    total_robot_cost = sum(distances[p] for p in robots)

    def get_transitions(s: State) -> Iterator[tuple[State, int]]:
        for next_node in zip(*(moves_from[p] for p in s.node)):
            yield (State(next_node), 1)
    ...
```

With all of this information, it's a simple matter of calling the function,
passing this information along to it, and getting the `distance` property of the
result...

```py title="2026\day10\solution.py" ins={3-12}
def solve_region(region: str) -> tuple[int, int]:
    ...
    # Find length of shortest way of broadcasting instructions to bring
    # all robots to shelters
    path_result = find_shortest_paths(
        start_states=[State(robots)],
        end_node=shelters,
        get_transitions=get_transitions,
    )
    group_cost = path_result.distance

    return total_robot_cost, group_cost
```

...or at least, it _should_ be. The problem is, the resulting search takes an
inordinately long time; I tried running it for multiple minutes before my
computer started slowing down and I got tired of waiting. So I thought, maybe I
can think about _why_ this search would be so slow by thinking about how it's
conducted internally.

The exact search algorithm used by `find_shortest_paths()` is [A*](https://en.wikipedia.org/wiki/A*_search_algorithm)
if `heuristic` is provided, or [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra's_algorithm)
if it isn't.

- Dijkstra's algorithm is basically a fancy breadth-first search, which uses a
[priority queue](https://en.wikipedia.org/wiki/Priority_queue) rather than a
regular queue. A priority queue allows its items to be pulled out in order of
their "priority", rather than the order in which they happened to have been
added.

    The reason :abbr[BFS]{title="breadth-first search"} can work for finding the
    shortest path is because it explores nodes in order of distance to the start
    -- but that's only the case if we assume that the distance from any node to
    another is 1. If that's not the case, we can instead use a priority queue,
    and set each node's "priority" based on its distance from the start, giving
    us back the same behavior that made :abbr[BFS]{title="breadth-first search"}
    work.
- A* is basically a fancy Dijkstra's algorithm, which prioritizes nodes based on
a [heuristic](https://en.wikipedia.org/wiki/Heuristic) function rather than
simple distance. The heuristic function will estimate the distance from one node
to another, and the priority of each node is set based on its distance from the
start _plus_ its estimated distance to the end -- which gives it a good idea of
the total distance from start to end.

    To work at all for finding a shortest path, the heuristic must be
    "admissible" (i.e. never overestimate the distance). And to make the overall
    search perform well, the heuristic should be "consistent" (i.e. not decrease
    the total distance if an intermediate node is reached first). The best
    heuristic to choose often depends on the exact problem being solved.

Knowing this, I thought it would be a good idea to try creating a good heuristic
function, in hopes of speeding up the search. In this case, we know the _exact_
distance of each robot from its shelter, so we can use the distance of the
_farthest_ robot (i.e. the `max()` of the robots' distances) as a very good
heuristic for this puzzle. So I tried it...

```py title="2026\day10\solution.py" ins={3-6,14}
def solve_region(region: str) -> tuple[int, int]:
    ...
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
    )
    ...
```

...and it _still_ took too long to finish. Hm.

At this point, I became rather confused as to why I wasn't seeing results; once
I added debug `print()` statements, I saw that the search _did_ finish for the
first region of my input in a few seconds, but it _stalled_ on the second one.
Not because it wasn't finding a shortest path -- I checked that it was, using
some more debug `print()` statements. Rather, it wasn't finding _all_ shortest
paths... something I programmed it to do for [2024 Day 16](/solutions/2024/day/16),
and didn't think much of since then because it never took that long to do. Until
now, that is.

Not to worry, though: I can just add an extra `find_all_paths` parameter that I
can disable if I don't actually _want_ to find all paths, which is indeed very
simple to add. It's not the most elegant solution out there, but you know what
they say: [practicality beats purity](https://pep20.org/#practicality).

```py title="utils/pathfinding.py" ins={7,21-23}
def find_shortest_paths[Node, State: PathState[Node]](  # pyright: ignore[reportGeneralTypeIssues]
        start_states: Iterable[State],  # must be non-empty
        end_node: Node,
        *,
        get_transitions: Callable[[State], Iterable[tuple[State, int]]],
        heuristic: Callable[[Node, Node], int] | None = None,
        find_all_paths: bool = True,
) -> PathResult[Node, State]:
    ...
    while priority_queue:
        _, distance, _, state = heappop(priority_queue)

        # If we've found an end state, record the distance
        if state.node == end_node:
            if shortest_distance is None:
                shortest_distance = distance
            # Stop searching if we exceed the shortest distance
            if distance > shortest_distance:
                break
            end_states.append(state)
            # Stop searching if we don't need to find all shortest paths
            if not find_all_paths:
                break
            continue
```

And if I ask `find_shortest_paths()` _not_ to find all paths _just_ this once...

```py title="2026\day10\solution.py" ins={10}
def solve_region(region: str) -> tuple[int, int]:
    ...
    # Find length of shortest way of broadcasting instructions to bring
    # all robots to shelters
    path_result = find_shortest_paths(
        start_states=[State(robots)],
        end_node=shelters,
        get_transitions=get_transitions,
        heuristic=heuristic,
        find_all_paths=False,  # HACK Finding all paths is too slow!
    )
    ...
```

...I get a result in about 2 seconds on my machine. Crisis averted. _Phew_.
