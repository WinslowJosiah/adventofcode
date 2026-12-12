---
year: 2026
day: 9
title: "Peaceful Parlor"
slug: 2026/day/9
pub_date: "2026-12-11"
# concepts: []
---
## Part 1

Another day, another grid puzzle. The same custom `grids` module I showcased on
[Day 3](/solutions/2026/day/3) and [Day 6](/solutions/2026/day/6) will be useful
here, so check those days' solutions out if you want to get up to speed. And
today, I'll also be using two features in particular I haven't used yet this
year: the `neighbors()` function and the `Direction` class.

- `neighbors()` gets the "neighboring" points of some given point. What that
means depends on the arguments we give this function, but for instance,
`neighbors(point, num_directions=4)` gets a point's 4 orthogonal neighbors.
- `Direction` is a simple class that represents an orthogonal direction. For
instance, we can use `Direction.UP` to represent up, and `Direction.UP.offset`
to get an upward grid-point offset.

I mentioned both of these for [2023 Day 10](/solutions/2023/day/10) -- which,
come to think of it, has a _lot_ of similaries to today. Check out that writeup,
or indeed the [code of `grids.py` itself](https://github.com/WinslowJosiah/adventofcode/tree/main/solutions/utils/grids.py),
if you want to see how they're implemented and used.

Before we start today, let's create a quick function that will print the grid
for debugging purposes. And instead of those not-quite-pretty ASCII characters,
let's use [`str.maketrans()`](https://docs.python.org/3/builtins/stdtypes.html#str.maketrans)
and [`str.translate()`](https://docs.python.org/3/builtins/stdtypes.html#str.translate)
to replace them with pretty Unicode characters!

```py title="2026\day09\solution.py"
TRANSLATION_TABLE = str.maketrans("|-F7LJ.#", "│─┌┐└┘·█")

def grid_to_string(grid: Grid[str]) -> str:
    width = max(c for _, c in grid) + 1
    height = max(r for r, _ in grid) + 1
    result = "\n".join(
        "".join(grid[r, c] for c in range(width))
        for r in range(height)
    )
    return result.translate(TRANSLATION_TABLE)
```

The resulting grid strings from that function will look like this. The way that
the traces connect on the circuit board comes across _much_ clearer than with
the ASCII characters, don't you think?

```text
··········
·│·┌··│···
··│····─··
···└·┌─··┘
└···█···─·
·····─···│
··┐█└··│··
│·········
··││··─·─·
··········
```

And I for _sure_ needed this level of clarity from the visualizations, because I
didn't really understand the puzzle too well at first. It didn't help that I
initially made some very poor choices of data structures that only confused me
more. What made everything click for me is seeing an astonishingly elegant
solution in C# by [`tmbarker` on Github](https://github.com/tmbarker/advent-of-code/blob/main/Solutions/Y2026/D09);
how it handles the connections between traces on the grid is very clear and
readable. My own approach is heavily based on his, so I thank him immensely.

---

Most of the work of determining which traces should go where on the grid will be
delegated to a custom class, which I call `TraceSolver`. Beyond that, all that
would remain is calculating the print time of the entire cirucit board, which
can be done in a single (slightly dense) `sum()` expression.

```py title="2026\day09\solution.py" ins={2}
...
TRACE_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        grid = parse_grid(self.input)

        solver = TraceSolver(grid)
        solver.repair()

        # Calculate print time (sum of base time * position factor)
        return sum(
            TRACE_TIMES.get(trace, 0) * (1 + row + 1000 * column)
            for (row, column), trace in grid.items()
        )
```

But what is `TraceSolver`, and how does it work? The `TraceSolver` class will be
keeping track of which points on the grid are connected via the traces (to
borrow a term from [graph theory](https://en.wikipedia.org/wiki/Graph_theory),
I'll call a connection between grid points an "edge"). It'll do this by keeping
track of three different helper data structures:

- `connected`, a `dict` mapping each (non-obstructed) point in the grid to the
set of points it's connected to.
- `undecided`, a `dict` mapping each (non-obstructed) point in the grid to the
set of points where we _haven't yet decided_ whether they're connected.
- `pending`, a [queue](https://en.wikipedia.org/wiki/Queue_(abstract_data_type))
(i.e. [`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque))
of grid points that we still need to repair.

Initially, none of the points will be connected, all of the connections with a
point's `neighbors()` (except to obstructed points or points outside the grid)
will be undecided, and all of the points will be pending repair. (We'll also
want to initialize these data structures to reflect the state of the _existing_
traces in the grid, but I'll come back to that.)

```py title="2026\day09\solution.py" ins={1,3}
from collections import deque

OBSTRUCTION = "#"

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
        self.connected: dict[GridPoint, set[GridPoint]] = {}
        self.undecided: dict[GridPoint, set[GridPoint]] = {}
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
            # This point has yet to be repaired
            self.pending.append(point)

        # Initialize all existing undamaged traces
        ...  # TODO Add initialize-existing-traces code
    ...
```

The most basic operation we'll want `TraceSolver` to do is to update these
internal data structures to reflect the existence of edges between points on the
grid -- and in turn, to update the grid to reflect the state of these data
structures. We can define a `decide_edge()` method that takes two grid points `a`
and `b` and a boolean called `connect`, connects those points with an edge if
`connect` is true, and records that they _don't_ connect if `connect` is false.
This can be done with a few basic steps:

1. Update `undecided` so that `a` no longer has an undecided connection with `b`
(and vice versa).
2. If we _should_ connect `a` and `b`, update `connected` so that `a` is
considered connected to `b` (and vice versa).
3. Update `pending` so that we revisit `a` and `b` for possible future repairs.
4. If either point now has two edges connected to it, a unique trace must go
there, so update the grid to place that trace there. (I'll fill this part of the
function in a bit later.)

```py title="2026\day09\solution.py" {"1":6-7} {"2":9-11} {"3":13} {"4":15}
class TraceSolver:
    ...
    def decide_edge(self, a: GridPoint, b: GridPoint, connect: bool):
        """Decide whether `a` and `b` should have an edge."""
        # Whether A and B connect is now known
        self.undecided[a].remove(b)
        self.undecided[b].remove(a)
        # If A and B should connect, connect them
        if connect:
            self.connected[a].add(b)
            self.connected[b].add(a)
        # A and B are still pending repair
        self.pending.extend((a, b))
        # Try placing traces at A and B
        ...  # TODO Add try-placing-traces code
    ...
```

Once we have `decide_edge()`, it's natural to want a `decide_edges_of()` method
that decides _all_ undecided edges that a `point` has, with each neighboring
point having different criteria for whether it should connect back to `point`.
For example, if `point` already has an existing undamaged trace from the
original grid, we'll want to decide that it has the two specific edges that
trace needs and no others.

To make that decision unique for each neighboring point, we can pass in a
`connect_to` function that takes a neighboring point and returns whether it
should connect to the `point` we're interested in. Then each result can be
passed to `decide_edge()` and make each decision.

```py title="2026\day09\solution.py" ins={1}
from collections.abc import Callable

class TraceSolver:
    ...
    def decide_edges_of(
            self,
            point: GridPoint,
            connect_to: Callable[[GridPoint], bool],
    ):
        """
        Decide whether `point` should have an edge with each of its
        neighbors.
        """
        # HACK We collect these values in a list before iterating,
        # because decide_edge mutates them.
        for other in list(self.undecided[point]):
            self.decide_edge(point, other, connect_to(other))
    ...
```

It is at _this_ point that we are ready to handle the actual given traces. I've
prepared a `dict` mapping each undamaged trace to the direction offsets for each
edge going out of it (which I take from my `Direction` classes).

Back when we were _initializing_ our helper data structures, we skipped updating
them to reflect the state of the existing traces; let's handle that now. For
each point in the grid that is an undamaged trace, we use `decide_edges_of()` to
decide that that point has edges with only the set of neighboring points in that
trace's defined directions.

```py title="2026\day09\solution.py" ins={1-8,14-19}
TRACES = {
    "|": (Direction.UP.offset, Direction.DOWN.offset),
    "-": (Direction.RIGHT.offset, Direction.LEFT.offset),
    "F": (Direction.RIGHT.offset, Direction.DOWN.offset),
    "7": (Direction.DOWN.offset, Direction.LEFT.offset),
    "L": (Direction.UP.offset, Direction.RIGHT.offset),
    "J": (Direction.UP.offset, Direction.LEFT.offset),
}

class TraceSolver:
    def __init__(self, grid: Grid[str]):
        ...
        # Initialize all existing undamaged traces
        for point, tile in self.grid.items():
            if tile not in TRACES:
                continue
            # Traces only have edges in the directions they define
            others = {add_points(point, offset) for offset in TRACES[tile]}
            self.decide_edges_of(point, lambda other: other in others)
    ...
```

And if we can convert from trace tiles to directions to fill in the helper data
structures, it should make sense to do the _reverse_: convert from directions to
trace tiles to fill in the grid. This can also be a `dict` -- and in fact, we
can use our existing `dict` of traces to define it! The only catch is, the
directions we index it with _must_ be `frozenset`s: "sets" because we don't care
about the ordering of the directions, and "frozen" because they're the _keys_ of
this `dict` and must be hashable.

Now we can go back to `decide_edge()` and fill in the part that tries placing a
trace on points `a` and `b`. We only want to do this if the point has two edge
connections exactly; then we can get the offsets of those connected points, and
use them to find and place the correct trace tile.

```py title="2026\day09\solution.py" ins={1,9-16}
TRACE_BY_OFFSETS = {frozenset(v): k for k, v in TRACES.items()}

class TraceSolver:
    ...
    def decide_edge(self, a: GridPoint, b: GridPoint, connect: bool):
        ...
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
    ...
```

So far, all we have done is ensure our solver can do basic bookkeeping. But
that's the hardest part about this solution, and we're completely done with it
now! All that remains is implementing `repair()`, our method for using localized
rules about which edges go where to deduce edges that must (or must not) exist.
Luckily, this only requires _two_ such rules:

1. If a point has 2 connected edges, all of its undecided edges _must not_ be
connected (or else it would break the rule that each trace has two connections).
2. If connecting all the undecided edges of a point would lead to it having 2
connected edges, all of its undecided edges _must_ be connected (or else there
wouldn't be enough edges to connect to make 2 of them).

```py title="2026\day09\solution.py"
class TraceSolver:
    ...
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
```

The infrastructure is in place, and the solver chugs along, making the trace
deductions in no time flat. We're left with several damaged traces still, but
then again, maybe there's some rule for placing the rest of the traces that we
don't know yet.

## Part 2

Apparently the traces on this circuit board form one large, complete loop that
includes every trace on the grid. This should allow us to repair the entire rest
of the circuit board.

In fact, at this point, the damaged traces are mostly confined to several
isolated groups within the larger circuit board. After Part 1, my own circuit
board looked like this; pay attention to the locations of the dots, which are
comparatively few and far between.

:::image-figure[A segment of my partially-repaired circuit board. :br (Now you see why the `grid_to_string` function was so helpful!)]
![A section of terminal output showing a grid of connected line segments, and a few scattered solid blocks and groups of dots.](partially-repaired.png)
:::

This somewhat reminded me of a [sudoku](https://en.wikipedia.org/wiki/Sudoku)
puzzle, and it felt like I could solve each group of damaged traces _manually_
in a manner similar to [solving sudoku puzzles](https://en.wikipedia.org/wiki/Sudoku_solving_algorithms).[^backtracking]
Sadly, I realized that I didn't have the right infrastructure in place to verify
correctness along the way, so I gave up the manual solve partway through.

[^backtracking]: One sudoku-solving algorithm that would be relevant here is
"backtracking", which basically _guesses_ how to fill each cell and _backtracks_
if it later turns out to be impossible to continue. A more general trace solver
would probably resort to backtracking eventually; indeed, even simple cases like
these are basically impossible without it.

    ```text
    ##F-7
    F....
    |.7..
    L...J
    ```

    However, I felt like backtracking would add more [complexity](https://pep20.org/#simple)
    than this puzzle needed, so I didn't want to explore it unless I had to. And
    sure enough, I _didn't_ have to!

In principle, however, I had the right idea. The single-loop requirement can be
viewed as just another constraint for each point in the grid, which allows us to
prevent any loops from being prematurely closed before the complete one. That
_would_ indeed allow more progress to be made -- and in this case, it's probably
going to be enough on its own! The only question is, _how_ would we detect if a
loop is about to be closed?

This is one thing that [`tmbarker`'s solution](https://github.com/tmbarker/advent-of-code/blob/main/Solutions/Y2026/D09)
clarified for me: I could use a [disjoint-set data structure](https://en.wikipedia.org/wiki/Disjoint-set_data_structure)
(a.k.a. "union-find"). That turned out to be _very_ convenient for me, as I had
already implemented a `UnionFind` class for this purpose to solve a previous
puzzle; I've pulled out the `UnionFind` class into its own [`unionfind` module](https://github.com/WinslowJosiah/adventofcode/tree/main/solutions/utils/unionfind.py)
for future reuse, so you can examine my implementation of `UnionFind` and my
[2025 Day 8](/solutions/2025/day/8) writeup for a refresher on how it works.

In short, however, `UnionFind` allows several disjoint (i.e. non-overlapping)
sets of items to be stored together. These sets can be interrogated and
manipulated using two key methods called `find()` and `union()` -- hence the
name "union-find".

- The `find()` method takes some item in one of the disjoint sets, and returns a
"representative" (i.e. some other item) from the set that item is in.
Importantly, that representative will be the _same_ for any items in that same
set -- meaning you can check whether two items are in the same set by checking
that their sets have the same representative.
- The `union()` method takes two items from the disjoint sets, and does a
[set union](https://en.wikipedia.org/wiki/Union_(set_theory)) with both of their
sets, effectively _merging_ the two sets together.

If we think of contiguous segments of edges as disjoint sets of the connected
points, we could use `union()` to connect two segments together, and we could
use `find()` to check whether two points are from the same segment and
_couldn't_ be connected without prematurely closing a loop. This sounds like it
[may be a good idea](https://pep20.org/#easy); let's try it.

First, our solver will need to _initialize_ a new helper data structure called
`segments`, which is a `UnionFind` of grid points that represent contiguous
segments of edges. We'll use the `add()` method of this class to add each point
as initially being in its own segment alone.

```py title="2026\day09\solution.py" ins={5-6,13-14}
class TraceSolver:
    def __init__(self, grid: Grid[str]):
        self.grid = grid
        ...
        # Disjoint sets of points connected in segments of edges
        self.segments: UnionFind[GridPoint] = UnionFind()
        ...
        # Initialize helper data structures
        for point, tile in self.grid.items():
            if tile == OBSTRUCTION:
                continue
            ...
            # This point is in its own segment
            self.segments.add(point)
            ...
```

And in `decide_edge()`, connecting two points should also merge their segments.

```py title="2026\day09\solution.py" ins=" and merge the segments" ins={13}
class TraceSolver:
    ...
    def decide_edge(self, a: GridPoint, b: GridPoint, connect: bool):
        ...
        # If A and B should connect, connect them and merge the segments
        if connect:
            # NOTE We can't give a point a third edge if it has two!
            for point in (a, b):
                if len(self.connected[point]) == 2:
                    raise ValueError(f"{point} would have three edges")
            self.connected[a].add(b)
            self.connected[b].add(a)
            self.segments.union(a, b)
        ...
    ...
```

Now to add the _one_ extra rule we need: two points from the same segment _must
not_ connect to each other, unless the only existing segment already contains
all points on the grid. Let's create a new method for this, which will return
`True` if any progress was made by deciding new edges, and `False` otherwise.

My `UnionFind` class also has a `set_sizes` property, which is a list of the
sizes of each disjoint set in it; we can just get the length of this list to
check _how many_ disjoint sets there are, and do nothing if there is only one.
Then we can check all undecided pairs of points, and decide _not_ to connect
them if they're from the same segment (i.e. if `segments.find()` returns the
same representative from each segment).

```py title="2026\day09\solution.py" ins={3-25}
class TraceSolver:
    ...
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
```

Hopefully you can agree that this feature was relatively easy to slot into our
`TraceSolver` class, especially since the `UnionFind` class we used to do it
already existed. I was _relieved_ to find out that this was possible.

All the way back out into our _main_ solution function, Parts 1 and 2 can mostly
share the same code, so we can factor our most of it into its own `_solve`
function. The one thing that changes is whether to enforce the single-loop rule,
which we can decide with an extra parameter. If we _are_ enforcing the
single-loop rule, we'll repeatedly call the `TraceSolver`'s `repair()` method in
a loop until its `prevent_premature_loops()` method tells us no more progress
can be made.

```py title="2026\day09\solution.py" ins=/def (_solve)/ ins=", single_loop: bool = False" ins={9-14,22-23,25-26}
...

class Solution(StrSplitSolution):
    def _solve(self, single_loop: bool = False) -> int:
        grid = parse_grid(self.input)

        solver = TraceSolver(grid)
        solver.repair()
        if single_loop:
            while solver.prevent_premature_loops():
                solver.repair()
            assert (
                all(len(c) == 2 for c in solver.connected.values())
            ), "some traces are not part of the loop"

        # Calculate print time (sum of base time * position factor)
        return sum(
            TRACE_TIMES.get(trace, 0) * (1 + row + 1000 * column)
            for (row, column), trace in grid.items()
        )

    def part_1(self) -> int:
        return self._solve()

    def part_2(self) -> int:
        return self._solve(single_loop=True)
```

With any luck, this will make enough progress to repair the entire circuit board
on its own... and sure enough, it does! _Phew_, what a relief.
