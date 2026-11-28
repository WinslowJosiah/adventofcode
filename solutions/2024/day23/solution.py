# https://adventofcode.com/2024/day/23

from collections import defaultdict
from collections.abc import Iterable, Iterator
from itertools import combinations

from ...base import StrSplitSolution, answer


type Graph[Node] = dict[Node, set[Node]]


def create_graph(lines: Iterable[str]) -> Graph[str]:
    graph: Graph[str] = defaultdict(set)
    for line in lines:
        a, b = line.split("-")
        graph[a].add(b)
        graph[b].add(a)
    return graph


def iter_maximal_cliques[Node](graph: Graph[Node]) -> Iterator[set[Node]]:
    """
    Iterate through all "maximal cliques" in the graph (i.e. cliques
    that cannot be extended by adding a node to them).
    """
    def bron_kerbosch(
            result: set[Node],
            potential: set[Node],
            excluded: set[Node],
    ) -> Iterator[set[Node]]:
        # Base case: if no nodes could be added to the clique, yield it
        if not potential and not excluded:
            yield result
            return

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
            neighbors = graph[node]
            # Recursive case: find cliques with this node added
            # NOTE To ensure the clique remains valid, further potential
            # nodes to add must be neighbors of this one.
            yield from bron_kerbosch(
                result=result | {node},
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
        result=set(),
        potential=set(graph.keys()),
        excluded=set(),
    )


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2024 Day 23.
    """
    _year = 2024
    _day = 23

    @answer(1046)
    def part_1(self) -> int:
        graph = create_graph(self.input)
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
            if a in graph[b]
        )
        return len(t_cliques)

    @answer("de,id,ke,ls,po,sn,tf,tl,tm,uj,un,xw,yz")
    def part_2(self) -> str:
        graph = create_graph(self.input)
        # - A "maximal clique" is a clique that can't be extended by
        # adding a node to it
        # - A "maximum clique" is a maximal clique of the largest size
        # (i.e. the largest set of nodes that all connect to each other)
        maximum_clique = max(iter_maximal_cliques(graph), key=len)
        return ",".join(sorted(maximum_clique))
