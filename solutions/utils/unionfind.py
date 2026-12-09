from collections.abc import Iterable


class UnionFind[T]:
    """
    A disjoint set ("union-find") data structure.

    Disjoint sets are stored in the form of a forest of trees. The root
    of each tree is the "representative" of that set; two items with the
    same representative are in the same set. This allows for efficient
    `union` and `find` operations in nearly O(1) amortized time.
    """

    def __init__(self, items: Iterable[T] | None = None):
        """
        Create a new union-find structure with each item in its own set.

        Parameters
        ----------
        items : iterable
            The items to be stored in the union-find structure.
        """
        self._parent: dict[T, T] = {}
        self._size: dict[T, int] = {}

        if items is None:
            items = []
        for item in items:
            self.add(item)

    def __len__(self) -> int:
        return len(self._parent)

    def __contains__(self, item: object) -> bool:
        return item in self._parent

    def add(self, item: T):
        """
        Add the set containing the single given item.

        Parameters
        ----------
        item : item
            The item to be added to the union-find structure.
        """
        if item in self:
            return
        # This item is a root; its "parent" in the tree is itself
        self._parent[item] = item
        # Its set has a size of 1
        self._size[item] = 1

    def find(self, item: T) -> T:
        """
        Find the "representative" (root of the corresponding tree) of
        the set containing the given item.

        Path compression is used to flatten the structure of the tree,
        which makes future `find` operations faster.

        Parameters
        ----------
        item : item
            The item to find the representative for.

        Returns
        -------
        item
            The representative of the set containing `item`.
        """
        if item not in self:
            raise ValueError(f"{item} not in union-find")

        # Compress the path to the root
        if self._parent[item] != item:
            self._parent[item] = self.find(self._parent[item])
        # Now the item's "parent" will be the root of its set
        return self._parent[item]

    def union(self, item1: T, item2: T):
        """
        Merge the sets containing the two given items into one set.

        Parameters
        ----------
        item1 : item
            An item from the first set.
        item2 : item
            An item from the second set.
        """
        # Add items if not already present
        for item in (item1, item2):
            self.add(item)

        # Find the roots of both sets
        root1, root2 = self.find(item1), self.find(item2)
        # Do nothing if both sets are already the same
        if root1 == root2:
            return

        # Ensure root1 is the one with more descendants
        # NOTE This merging strategy is called "union by size", and it
        # helps keep the tree height low.
        if self._size[root1] < self._size[root2]:
            root1, root2 = root2, root1
        # Make root1 the new root and update its stored size
        self._parent[root2] = root1
        self._size[root1] += self._size[root2]
        # root2 is no longer a root, so it shouldn't store a size
        del self._size[root2]

    @property
    def set_sizes(self) -> list[int]:
        """
        Get the sizes of all sets. They are returned in an arbitrary
        order.

        Returns
        -------
        list of int
            The sizes of all sets.
        """
        return list(self._size.values())


__all__ = [
    "UnionFind",
]
