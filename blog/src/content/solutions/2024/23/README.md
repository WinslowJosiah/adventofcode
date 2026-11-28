---
year: 2024
day: 23
title: "LAN Party"
slug: 2024/day/23
pub_date: "2026-11-28"
# concepts: []
---
## Part 1

We're analyzing a local network of connected computers. The mathematical term
for the structure of the network is a [graph](https://en.wikipedia.org/wiki/Graph_(discrete_mathematics)),
which have nodes that are connected with edges; in this case, the computers are
the nodes, and the connections between them are the edges.

One very simple way to represent a graph is as a `dict` mapping nodes to sets of
connected nodes.[^defaultdict-instead] The first order of business here is to
write a function that parses the lines of input and turns them into a graph.
Note that the connections are bidirectional; if computer A is connected to
computer B, then computer B is also connected to computer A.

[^defaultdict-instead]: I'm using a `defaultdict` instead, to make the
initialization take fewer lines of code.

```py title="2024\day23\solution.py"
from collections import defaultdict
from collections.abc import Iterable

type Graph[Node] = dict[Node, set[Node]]

def create_graph(lines: Iterable[str]) -> Graph[str]:
    graph: Graph[str] = defaultdict(set)
    for line in lines:
        a, b = line.split("-")
        graph[a].add(b)
        graph[b].add(a)
    return graph
```

In this graph, we're looking for sets of computers where every pair of computers
in the set is connected to each other. The mathematical term for such an
interconnected set of computers is a [clique](https://en.wikipedia.org/wiki/Clique_(graph_theory));
in this case, we're looking for cliques that have 3 nodes (computers), where at
least one of the computers has a name that starts with T.

Let's create a function that helps us detect if a group of nodes forms a clique,
which I'll call `is_clique`. We can apply the definition of a clique pretty much
directly: check each pair of computers (which we can get using
[`itertools.combinations`](https://docs.python.org/3/library/itertools.html#itertools.combinations)),
and verify that `all` of them have a connection between each other in the graph.

```py title="2024\day23\solution.py" ins={1}
from itertools import combinations
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        graph = create_graph(self.input)

        def is_clique(group: Iterable[str]) -> bool:
            return all(
                a in graph[b]
                for a, b in combinations(group, 2)
            )
        ...
```

To get all the cliques we want, we can use `combinations` again to get all
groups of 3 computers, and then use `any` and the `is_clique` function we just
created to filter them down to cliques where any of the names starts with T. The
answer will then be the length of this collection of cliques.

```py title="2024\day23\solution.py"
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        ...
        # Find cliques (interconnected sets of nodes) of 3 computers
        # where at least one computer's name starts with T
        t_cliques = [
            group
            for group in combinations(graph.keys(), 3)
            if any(name.startswith("t") for name in group) and is_clique(group)
        ]
        return len(t_cliques)
```

This is enough to get us an answer, but it takes about 6 seconds on my machine
-- not _bad_, but not great either. So before we move on to Part 2, let's see if
we can do a little better.

---

Our network of computers has about 500 computers in it, which means there are
over _20 million_ different triplets of computers that we're filtering down to
the ones we want. As you can imagine, it takes a _lot_ of time to filter through
tens of millions of things; we could cut this time down substantially by doing
some of the filtering beforehand.

What do I mean by this? Well, there are two things we can do to greatly reduce
our search space of triplets, which guarantee _most_ of our conditions by
themselves:

- The cliques we find _must_ have a T-name computer somewhere in them. So we
could instead _start_ with a T-name computer as one of our computers, and then
exhaustively search through all _pairs_ of computers to complete the clique.
- When we search for pairs of computers to complete the clique, we don't have to
look through _all_ possible pairs; we only need to look through all pairs of
computers that are _connected_ to our T-name computer. This doesn't guarantee
that the pair forms a clique with our T-name computer, but it does skip many
obvious non-clique candidates.

:::caution
Before making this change, we have to be careful: this new way of choosing
triplets might lead us to choose _duplicate triplets_, depending on how many
T-name computers are in them. For example, the triplet `tc,td,wh` would be
checked _twice_ -- once with `tc` as our designated T-name computer, and once
with `td` as the T-name computer.

There's probably a clever way to handle this case, but the [easiest to explain](https://pep20.org/#easy)
would be to collect the cliques into a `set` instead of a list, which ensures
duplicates aren't stored. And to ensure that cliques are detected as duplicates
if they have the same items, the cliques themselves must also be sets -- or
rather, [`frozenset`s](https://docs.python.org/3/builtins/stdtypes.html#frozenset),
because the cliques need to be [hashable](https://docs.python.org/3/glossary.html#term-hashable)
if they're going _into_ a `set`.
:::

```py title="2024\day23\solution.py" ins=/ (set\\()/ ins=/^        (\\))$/ del={9-11} ins={12-16}
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        ...
        # Find cliques (interconnected sets of nodes) of 3 computers
        # where at least one computer's name starts with T
        t_cliques = set(
            group
            for group in combinations(graph.keys(), 3)
            if any(name.startswith("t") for name in group) and is_clique(group)
            frozenset([t, a, b])
            for t in graph.keys()
            if t.startswith("t")
            for a, b in combinations(graph[t], 2)
            if is_clique([t, a, b])
        )
        return len(t_cliques)
```

Now I want you to notice something about `is_clique`: at this point, it's doing
a bit of redundant work. If we call our T-name computer **T** and our additional
pair of computers **A** and **B**, `is_clique` is checking that the following
three conditions are true:

1. Computer **T** connects to computer **A**.
2. Computer **T** connects to computer **B**.
3. Computer **A** connects to computer **B**.

But because we choose **A** and **B** from the set of computers connected to
**T** anyway, conditions 1 and 2 are _already true_! This means that we can
replace the `is_clique` call with a check for condition 3 (checking that **A**
connects to **B**)... which allows us to remove the `is_clique` function
entirely.

```py title="2024\day23\solution.py" del={17} ins={8-11,18}
...

class Solution(StrSplitSolution):
    def part_1(self) -> int:
        ...
        # Find cliques (interconnected sets of nodes) of 3 computers
        # where at least one computer's name starts with T
        # NOTE We do this by first finding a computer whose name starts
        # with T, then finding two computers A and B that connect to T
        # and also to each other. This may overcount some cliques, so we
        # collect them in a set of frozensets to remove duplicates.
        t_cliques = set(
            frozenset([t, a, b])
            for t in graph.keys()
            if t.startswith("t")
            for a, b in combinations(graph[t], 2)
            if is_clique([t, a, b])
            if a in graph[b]
        )
        return len(t_cliques)
```

This slightly smarter way of searching for cliques cuts the time down to about a
_millisecond_ on my machine -- about _6000 times_ faster than before! It's a
good demonstration of the power of reducing your search space _before_ you start
searching through it.

## Part 2

In Part 1, we were searching for certain small cliques in the computer network.
Now we want to find a _different_ kind of clique: the one with the _largest_
number of interconnected computers. To translate this to mathematical terms, we
need to define two related and confusingly similar-sounding terms:

- A **maximal clique** is a clique that you _can't_ add any additional nodes to
while keeping it a clique -- in other words, a clique that _can't_ be extended.

    For the sample input from the puzzle prompt, `tc,td,wh` is a **maximal
    clique**. No other node in that network connects to all of `tc`, `td`, and
    `wh`, so this clique _can't_ be extended in a way that makes it stay a
    clique.
- A **maximum clique** is a clique with the _largest_ number of nodes possible.

    For the sample input from the puzzle prompt, `co,de,ka,ta` is a **maximum
    clique**. Of all the cliques in that network, it's the one with the largest
    number of computers (4, in this case).
    - Note that _every_ maximum clique is a maximal clique, but _not all_
    maximum cliques are maximal -- i.e. all largest cliques are non-extensible,
    but not all non-extensible cliques are largest.

So for this part of the puzzle, we want to find a _maximum_ clique in the
computer network. This turns out to be a computationally hard problem, and the
most efficient known algorithms for it are [hard to explain](https://pep20.org/#hard),
so let's go with an approach that'll be easier to explain and implement: looking
through all _maximal_ cliques for the largest one.

---

A classic algorithm for finding all maximal cliques in a graph is the
[Bron-Kerbosch algorithm](https://en.wikipedia.org/wiki/Bron%E2%80%93Kerbosch_algorithm).
It's a recursive algorithm that tracks its progress using three non-overlapping
sets of nodes:

- $R$, the **R**esulting clique so far.
- $P$, the set of nodes we could **P**otentially extend the clique with (because
they connect to every node in $R$).
- $X$, the set of nodes we've already processed from $P$ that we should now
e**X**clude (to avoid reporting duplicate cliques).

The algorithm proceeds like this, with a **base case**, a **recursive case**,
_and_ an **initial condition** we must use in order to find _all_ cliques
throughout the whole graph:

- **Base case**: If both $P$ and $X$ are empty -- i.e. if _no_ nodes at all
could possibly extend the clique -- report $R$ as a maximal clique.
- **Recursive case**: For each node $v$ from $P$ that we could add to the
clique:
    - Find cliques where $R$ has node $v$ added to it, and $P$ and $X$ are
    restricted to the nodes in them that also connect to $v$. (That way,
    everything in $P$ and $X$ connects to $v$ _and_ to the rest of the nodes in
    $R$.)
    - Once those cliques are found, remove node $v$ from $P$ and add it to $X$.
    (That way, the cliques we found won't be found again later.)
- **Initial condition**:
    - $R$ starts empty. (We have an empty clique.)
    - $P$ starts containing _every_ node in the graph. (Every node could
    _potentially_ be in a clique.)
    - $X$ starts empty. (We're not yet excluding any nodes.)

```py title="2024\day23\solution.py" ins=", Iterator" "Base case:" "Recursive case:" "Initial condition:"
from collections.abc import Iterable, Iterator

def iter_maximal_cliques[Node](graph: Graph[Node]) -> Iterator[set[Node]]:
    """
    Iterate through all "maximal cliques" in the graph (i.e. cliques
    that cannot be extended by adding a node to them).
    """
    def bron_kerbosch(
            clique: set[Node],
            potential: set[Node],
            excluded: set[Node],
    ) -> Iterator[set[Node]]:
        # Base case: if no nodes could be added to the clique, yield it
        if not potential and not excluded:
            yield clique
            return

        nodes_to_try = potential.copy()

        # For each node that could potentially be added to the clique
        for node in nodes_to_try:
            neighbors = graph[node]
            # Recursive case: find cliques with this node added
            # NOTE To ensure the clique remains valid, further potential
            # nodes to add must be neighbors of this one.
            yield from bron_kerbosch(
                clique=clique | {node},
                potential=potential & neighbors,
                excluded=excluded & neighbors,
            )
            # Exclude this node from future cliques (to avoid finding
            # duplicate cliques)
            potential.remove(node)
            excluded.add(node)

    # Initial condition: the clique is empty, all nodes are potential
    # clique members, and no nodes are excluded
    yield from bron_kerbosch(
        clique=set(),
        potential=set(graph.keys()),
        excluded=set(),
    )
```

The description isn't too difficult to implement in my opinion; it simply
requires you to be careful about the way you use your set operations. But I want
to point out two things about my own implementation above:

- I made it a generator function, because it's convenient to report the cliques
with `yield` and `yield from`, rather than to try and collect them in a list
before returning them all.
- The nodes we want to try adding to the clique come from the `potential` set,
so I used the [`set.copy`](https://docs.python.org/3/builtins/stdtypes.html#set.copy)
method to copy the nodes from `potential` into a new variable called
`nodes_to_try`.

    Why didn't I just loop over the nodes in `potential` directly? If I did, I'd
    get a `RuntimeError` -- because I remove nodes from `potential` _while_ in
    that loop, and Python doesn't like when you change the size of a collection
    of things _while_ iterating over it. The simplest solution is to create a
    _copy_ of the `potential` set and loop over that instead.

---

Now we have a function that finds all the _maximal_ cliques of a graph. The last
thing to do is use that function to find the maximal clique with the most nodes
-- in other words, the _maximum_ clique.

The [`max`](https://docs.python.org/3/builtins/functions.html#max) function has
an optional `key` argument, which specifies _how_ you're ordering the items
you're trying to find the maximum of. Because we want the clique with the
biggest _length_, we can specify the key as the `len` function to find the
clique for which `len(clique)` is the biggest.

```py title="2024\day23\solution.py"
...

class Solution(StrSplitSolution):
    ...
    def part_2(self) -> str:
        graph = create_graph(self.input)
        # - A "maximal clique" is a clique that can't be extended by
        # adding a node to it
        # - A "maximum clique" is a maximal clique of the largest size
        # (i.e. the largest set of nodes that all connect to each other)
        maximum_clique = max(iter_maximal_cliques(graph), key=len)
        return ",".join(sorted(maximum_clique))
```

The output is expected to be comma-separated, with each computer name sorted in
alphabetical order. We can handle this easily with [`sorted`](https://docs.python.org/3/builtins/functions.html#sorted)
and [`str.join`](https://docs.python.org/3/builtins/stdtypes.html#str.join).

And with that, we have an answer for Part 2... but before I call it a day, I
want to share a simple optimization we can do to make the Bron-Kerbosch
algorithm a bit faster.

---

Think back to Part 1, where I presented a way to reduce the search space of
triplets of computers to make the specialized clique search go faster. In
general, it's a good problem-solving technique to try eliminating things you
know you don't need to search through before searching through them. And in
fact, the Bron-Kerbosch algorithm is usually presented with a simple
optimization that does just that: **pivoting**.

Pivoting involves selecting some node, called the **pivot**, from either the $P$
set or the $X$ set -- in other words, the pivot is some arbitrary node that
_could_ extend the clique.[^pivot-selection] The idea is that _all_ maximal
cliques in the graph are in one of two categories:

[^pivot-selection]: A few strategies exist for determining the best pivot to
select at each pivoting step. For example, a common strategy is to choose the
pivot with the _most_ nodes connected to it, as this would minimize the number
of non-connected nodes to check through.

    In this specific problem, it takes _slightly_ more time to use this
    selection strategy than to select an arbitrary pivot, so I chose not to use
    it.

1. Cliques that include the pivot.
2. Cliques that include at least one node _not connected_ to the pivot.

Why must this be true? Well, consider what a maximal clique _not_ fitting these
categories would look like: it would have to include only nodes that _are
connected_ to the pivot, but _not_ the pivot itself. This turns out to be
impossible, because if the clique includes only nodes connected to the pivot, it
could just as well include _the pivot itself_ (which means it wasn't a maximal
clique after all).

So when we're determining which nodes to try adding to the clique, we can
exclude all nodes connected to the pivot;[^pivot-self-loop] as I just
demonstrated, we will still be able to find all maximal cliques this way. This
is simple to substitute into our existing function.

[^pivot-self-loop]: If the pivot were connected to _itself_ (forming a
self-loop), we would have to take care to ensure the pivot itself is still
tried. But this graph has no self-loops, so we're okay.

- `next(iter(iterable))` selects one arbitrary element of an iterable; we have
to select our pivot from the _union_ of $P$ and $X$, or `potential | excluded`
in terms of our function.
- The nodes we want to try adding to the clique still come from $P$, but this
time we _don't_ include the nodes connected to the pivot. We can find this set
of nodes with `potential - graph[pivot]`.

```py title="2024\day23\solution.py" del={10} ins={11-18}
...

def iter_maximal_cliques[Node](graph: Graph[Node]) -> Iterator[set[Node]]:
    def bron_kerbosch(
            clique: set[Node],
            potential: set[Node],
            excluded: set[Node],
    ) -> Iterator[set[Node]]:
        ...
        nodes_to_try = potential.copy()
        # Choose an arbitrary pivot node
        pivot = next(iter(potential | excluded))
        # NOTE A maximal clique will either contain the pivot, or at
        # least one of its non-neighbors. (If a clique contains only the
        # pivot's neighbors but not the pivot, you could add the pivot
        # to it, meaning it wasn't maximal.) So we can skip trying the
        # pivot's neighbors, and still find all maximal cliques.
        nodes_to_try = potential - graph[pivot]

        # For each node that could potentially be added to the clique
        for node in nodes_to_try:
            ...
    ...
```

We found _another_ slightly smarter way of searching for cliques. And this time,
it cuts the time for both parts down from about 175 milliseconds to about _5.6_
milliseconds on my machine -- about 30 times faster than before. I'm very happy
that this level of simple speedup could be found.
