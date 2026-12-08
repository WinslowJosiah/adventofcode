---
year: 2026
day: 6
title: "Obscured Airfield"
slug: 2026/day/6
pub_date: "2026-12-07"
# concepts: []
---
## Part 1

Another day, another... _grid puzzle_? I guess this is _technically_ a grid
puzzle... only we don't start with the grid itself, but rather a [graph](https://en.wikipedia.org/wiki/Graph_(discrete_mathematics))
of the _connections_ between nodes of the grid. Even so, I'll be making use of
the same custom [`grids` module](https://github.com/WinslowJosiah/adventofcode/tree/main/solutions/utils/grids.py)
I used on [Day 3](/solutions/2026/day/3); check out my writeup from that day for
an example of how I use that module.

The easy part, of course, is constructing the graph of light IDs. I'll represent
this as a mapping from nodes to the set of neighboring nodes they're connected
to; [`collections.defaultdict`](https://docs.python.org/3/library/collections.html#collections.defaultdict)
is a good choice of mapping, because it will automatically create a set as I
encounter each node for the first time.

```py title="2026\day06\solution.py"
from collections import defaultdict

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
```

But now we get to the hard part: _unfolding_ the graph into its square grid
structure. Any given node of the graph may be difficult to place within the grid
-- perhaps unless you see it _directly_ in some sort of [neat visualization](https://reddit.com/comments/1yea5ph)
-- but we can get some clues by looking at a small example grid. Here, I've
labelled the points of a 5x5 grid with `C` for corners, `E` for edges, and `I`
for interior points.

```text
C--E--E--E--C
|  |  |  |  |
E--I--I--I--E
|  |  |  |  |
E--I--I--I--E
|  |  |  |  |
E--I--I--I--E
|  |  |  |  |
C--E--E--E--C
```

Each of these three types of nodes can be distinguished by the _number of
connections_ they have: corners have 2, edges have 3, and interior nodes have 4.
This way of identifying the type of a node will help us to get our bearings;
filtering the nodes of the graph down to (say) only the corner nodes can be done
by finding the nodes with exactly 2 connections.

The most immediate way I thought of to use this information is to start at one
of the corner nodes, and then try walking across the adjacent edge nodes along
the border of the grid until we reach two of the _other_ corner nodes; this will
trace out a complete row and column on the border of the grid.

I wrote a `walk_along_border()` function to do just that; given a starting
corner node and its first neighbor in the direction we're walking, it will walk
a path along the edge nodes of the graph until it reaches a corner node, and
build a `list` of nodes reached on the way. This walk doesn't have to be very
[complex](https://pep20.org/#simple), because there's only _one_ path along a
given border of the grid to the next corner; all I have to ensure is that each
_next_ node it walks to is a corner/edge node, and _isn't_ the node we just
previously walked out of.

```py title="2026\day06\solution.py"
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
        # If at a corner node (which has 2 neighbors), the walk is done
        if len(graph[current_node]) == 2:
            break
        # Walk to next corner/edge node (without retracing our steps)
        previous_node, current_node = current_node, next(
            next_node for next_node in graph[current_node]
            if next_node != previous_node and len(graph[next_node]) <= 3
        )
    return border
```

I can then use `walk_along_border()`, starting from an arbitrary corner node,
and both of its neighbors, to collect the nodes along two of the borders of the
grid. [Without loss of generality](https://en.wikipedia.org/wiki/Without_loss_of_generality),
let's make the following assumptions:

- Our _starting corner_ is the **top left node** of the grid.
- The _first border_ of the two we happened to look at is the **top border**
(and the second one is the left border).

:::hint
We're not given any reference points for how to orient the grid, so it will end
up in an arbitrary orientation. How many different grid orientations are there?
Here's one way to think about it:

- We could choose any one of the **4** corner nodes in the graph to be our
_top left corner_.
- From there, we could choose one of **2** directions along the border of our
graph to construct our _top border_ (and the other one will be our left border).

This means there are 4 &times; 2 different grid orientations we could choose, or
**8 orientations**. Keep this in mind for later...
:::

This allows us to finally start populating the grid, which I do in a function I
wrote called `build_grid()`.

As I usually do, I represent the grid here as a mapping from grid locations to
grid nodes. The first nodes I populate are the nodes along each border: the
_topmost row_ and the _leftmost column_. (I also take the opportunity here to
verify, as the puzzle prompt says, that the grid is square -- i.e its width and
height are the same.)

```py title="2026\day06\solution.py" "walk_along_border"
def build_grid[Node](graph: Graph[Node]) -> tuple[Grid[Node], int]:
    """
    Build a grid from a graph that has the structure of a complete grid.
    An arbitrary orientation of the grid will be chosen.
    """
    # Choose arbitrary corner (which has 2 neighbors) at top left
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
    ...
```

Now, this still leaves the _rest_ of the grid to be populated with nodes -- and
as far as I know, I can't apply the same guided-walking approach to this portion
of the grid. But we can proceed piecemeal by examining the _shared connections_
of the grid nodes that we've already populated. I'll illustrate this with a
portion of a grid, with its points labelled `?` for unpopulated, `L` for the
left neighbor, `U` for the upper neighbor, and `D` for the node diagonally
up-left from the `?` node.

```text
   *  *
   |  |
*--D--U--*
   |  |
*--L--?--*
   |  |
   *  *
```

Notice that `?` is, by design, a neighbor of both `L` and `U`. In fact, `L` and
`U` have _exactly two_ neighbors in common: `D` and `?`. This means that
whichever node from the graph is a neighbor of both `L` and `U` -- but is _not_
`D` -- _must_ be the unpopulated node we're after!

This is easy enough to implement as the final grid-building step. As I iterate
the X location from left to right and the Y location from top to bottom, I look
at those previously populated neighbors, find the unique node in the graph
that's a neighbor of `left` and `up` but not `diagonal_up_left`, and place that
node in that X and Y location of the grid.

```py title="2026\day06\solution.py"
def build_grid[Node](graph: Graph[Node]) -> tuple[Grid[Node], int]:
    ...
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
```

With the complete grid at my disposal, I can simply index it to get its middle
node.

```py title="2026\day06\solution.py"
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        graph = parse_graph(self.input)
        grid, grid_size = build_grid(graph)

        assert grid_size % 2 == 1, f"no exact midpoint for size {grid_size}"
        midpoint = grid_size // 2
        return grid[midpoint, midpoint]
```

## Part 2

In Part 1, we were lucky to have only needed the _middle_ node from the grid;
it's the only node that wouldn't change location if the grid were rotated or
flipped, which means the orientation we chose didn't matter. But for Part 2, the
orientation _does_ matter, as only _one_ orientation of the grid allows us to
find the correct answer.

Here, we're given the expected coordinates of three of the light IDs: light `1`
goes to `(47,30)`, light `2` goes to `(29,59)`, and light `3` goes to `(56,35)`.
The answer we're trying to find is the coordinates of light `2026`. We could
perhaps calculate those coordinates directly with some carefully-handled
[linear algebra](https://youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab),
but in the interest of [simplicity](https://pep20.org/#simple), let's instead
just try _all_ possible orientations of the grid and see which one works.

Despite how it may sound, this approach will end up being very speedy and
simple, thanks to a few key aspects:

1. We don't have to rotate the _entire_ grid of nodes -- we only care about the
grid locations of nodes `1`, `2`, `3`, and `2026`.
2. There are only 8 unique ways to [symmetrically rotate and flip a square](https://en.wikipedia.org/wiki/Dihedral_group_of_order_8),
which makes it easy to brute-force all of them.
3. To check whether we chose the correct orientation, we just need to check that
the _relative_ locations of the three "anchors" -- nodes `1`, `2`, and `3` --
are all correct. Then the known coordinates can be used to find the offset from
grid locations to airfield coordinates, which can be used to find the
coordinates of `2026`.

Hopefully that gives you a good general idea of my approach for this part. Now
for me to spell it out.

---

Before I begin, I'll want the same grid I constructed for Part 1 in Part 2, so
I'll unify my solutions for both parts into a single `solve()` function.

```py title="2026\day06\solution.py" ins=/(solve)\\(/ ins="tuple[int, str]" ins="middle_node =" ins={9} /(\\.\\.\\.)  # TODO/
...

class Solution(StrSplitSolution):
    def solve(self) -> tuple[int, str]:
        ...  # Part 1 code from before
        middle_node = grid[midpoint, midpoint]

        ...  # TODO Add solve-Part-2 code
        return middle_node, "..."
```

Also, I'll define the given coordinates of the "anchor" nodes, as well as the
"target" node we're looking for the coordinates of. (The anchor coordinates and
target node are different between the testing data and the full puzzle input; my
AoC framework includes a `self.testing` property to handle this.)

```py title="2026\day06\solution.py" ins={1,4-6,9-16,20}
from typing import NamedTuple
...

class PuzzleData(NamedTuple):
    anchors: dict[int, GridPoint]
    target: int

class Solution(StrSplitSolution):
    TEST_DATA = PuzzleData(
        anchors={1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target=7,
    )
    PUZZLE_DATA = PuzzleData(
        anchors={1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target=2026,
    )

    def solve(self) -> tuple[int, str]:
        ...
        anchors, target = self.TEST_DATA if self.testing else self.PUZZLE_DATA
        ...
```

The bulk of my Part 2 solution lies in a function I wrote called
`find_target()`, which will need the grid of nodes we found earlier, as well as
the anchor points and target node. The first thing it does is gather the
locations of the anchor and target nodes from the grid (because these are the
only nodes whose locations we need).

```py title="2026\day06\solution.py"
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
    ...
```

These four nodes need to be reoriented according to each of the 8 symmetries of
a square; how do we do that? Recall that in Part 1, I presented the fact that
there were 8 possible orientations of the grid as a consequence of choosing a
_top left corner_ and a _top border_ of the grid. But here, it's more convenient
to think about this in terms of choosing whether or not to do one of three
_flips_:

- a **horizontal flip** (`(x, y)` &rarr; `(-x, y)`),
- a **vertical flip** (`(x, y)` &rarr; `(x, -y)`),
- or a **diagonal flip** (`(x, y)` &rarr; `(y, x)`).

This leads to 2 &times; 2 &times; 2 = 8 possible orientations of the grid,
exactly as before. And it also leads to the simplest model I can think of for
applying one of these symmetries to a grid location: you can choose to **negate
the sign of X**, **negate the sign of Y**, and/or **swap the X and Y axes**.[^symmetry-origin]
This is what happens in my `apply_symmetry()` function, which will take a tuple[^namedtuple]
of values that decide whether or not to apply each flip, and apply these flips
to a given point.

[^symmetry-origin]: This uses the origin of the coordinate plane (i.e. `(0, 0)`)
as the center point of the symmetric transformations. If you wanted to use a
different center point, you'd have to use some math to apply an offset before
the transformation, and un-apply it afterwards. But if you don't have to, it's
more [simple](https://pep20.org/#simple) not to.

[^namedtuple]: Really, I used a [`collections.namedtuple`](https://docs.python.org/3/library/collections.html#collections.namedtuple)...
and in actual fact, I used a [`typing.NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple).
I find that using a _named_ tuple made the properties much more [readable](https://pep20.org/#readability).

```py title="2026\day06\solution.py"
...

# NOTE There are 8 symmetries of the square, which we can think of as
# choosing whether or not to do any of three transformations:
# - Negate X (horizontal flip)
# - Negate Y (vertical flip)
# - Swap X and Y (diagonal flip)
class Symmetry(NamedTuple):
    sign_x: Literal[1, -1]
    sign_y: Literal[1, -1]
    swap_axes: bool

def apply_symmetry(symmetry: Symmetry, point: GridPoint) -> GridPoint:
    x, y = point
    if symmetry.swap_axes:
        x, y = y, x
    return symmetry.sign_x * x, symmetry.sign_y * y
```

Each of the locations of the nodes we're interested in can then have each
symmetry applied to them in a loop. This is where we'll determine which of the
resulting grid orientations places these nodes correctly.

For this, I'll be using the helper functions `add_points()` and
`subtract_points()` from my `grids` module (check back to my [Day 3](/solutions/2026/day/3)
writeup to see what they look like). Each anchor node's location after applying
the symmmetry is subtracted from its expected coordinate to get an offset, and
collected into a set to remove duplicates; if there's only one unique offset for
all anchor points, we can simply add it to the target node's location to get its
coordinate.

```py title="2026\day06\solution.py"
def find_target[Node](
        grid: Grid[Node],
        anchors: dict[Node, GridPoint],
        target_node: Node,
) -> GridPoint:
    ...
    # Check all possible symmetries of the grid
    symmetries = [
        Symmetry(sign_x, sign_y, swap_axes)
        for sign_x in (1, -1)
        for sign_y in (1, -1)
        for swap_axes in (False, True)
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
```

And that concludes the `find_target()` function. Now we can call it to find the
coordinates of `2026`...

```py title="2026\day06\solution.py" ins={8} ins='",".join(map(str, target_point))'
...

class Solution(StrSplitSolution):
    ...

    def solve(self) -> tuple[int, str]:
        ...
        target_point = find_target(grid, anchors, target)
        return middle_node, ",".join(map(str, target_point))
```

...and _finally_, it looks like clear skies ahead!
