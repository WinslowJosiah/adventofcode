---
year: 2026
day: 1
title: "Dusty Shed"
slug: 2026/day/1
pub_date: "2026-12-01"
# concepts: []
---
Welcome to my Advent of Code solution blog! The season has come fast, and shows
_no_ signs of slowing down, so I'll try not to waste any more time. I recommend
that you read [the homepage](/) if you're new to this site so you know what to
expect, and that you visit [my AoC GitHub repo](https://github.com/WinslowJosiah/adventofcode)
if you want to run these solutions directly.

'Tis the season to be coding!

## Part 1

Looks like the Elves need help sorting through ID numbers. They're looking for
the _three most common_ IDs in a giant list of them. This looks like a job for
[`collections.Counter`](https://docs.python.org/3/library/collections.html#collections.Counter),
which is _made_ for counting things (as the name suggests); in fact, `Counter`
objects _literally_ have a method called [`most_common()`](https://docs.python.org/3/library/collections.html#collections.Counter.most_common),
which lists the `n` most common elements of the `Counter` and their counts.

```py
>>> from collections import Counter
>>> counts = Counter("cabbagefeed")
>>> counts.most_common(3)
[('b', 3), ('e', 3), ('a', 2)]
```

Let's try using this method and see how far it can take us.

My solution framework allows me to automatically convert the puzzle input into a
list of `int`s; you'll want to do that manually using some list comprehension.
But once we have our list of IDs, we'll want to create a `Counter` from it and
get its 3 most common IDs -- which, because each ID is paired with its count
here, we'll want to access by themselves using some _other_ list comprehension.

```py title="2026\day01\solution.py"
from collections import Counter

class Solution(IntSplitSolution):
    def part_1(self) -> int:
        counts = Counter(self.input)
        three_most_common = [id_ for id_,_ in counts.most_common(3)]
        ...
```

Once these IDs have been obtained, we're asked to multiply them together, which
we can do using [`math.prod()`](https://docs.python.org/3/library/math.html#math.prod).

```py title="2026\day01\solution.py" ins={2,8}
from collections import Counter
from math import prod

class Solution(IntSplitSolution):
    def part_1(self) -> int:
        counts = Counter(self.input)
        three_most_common = [id_ for id_,_ in counts.most_common(3)]
        return prod(three_most_common)
```

What a nice and easy start to the day!

## Part 2

Turns out the elves also want the three _least_ common IDs. Oof, `Counter`
doesn't have a `least_common()` method for _that_.[^most-common-no-args]

[^most-common-no-args]: As it turns out, `Counter.most_common()` _can_ give us
the least common items in the counter; if you call that method with no
arguments, then _all_ items and counts from the `Counter` are returned from most
common to least common. Indeed, many Python solutions I saw for today's Part 2
ended up taking the last three items from the full `most_common()` list.

    I could've just done this myself, and I heavily considered it. But I liked
    the [beautiful](https://pep20.org/#beautiful) symmetry of the names
    `nlargest()` and `nsmallest()`, and I don't talk about those functions (or
    indeed, the `heapq` module) often enough.

So instead, let's turn our attention to an underrated part of the Python
standard library: the [`heapq`](https://docs.python.org/3/library/heapq.html)
module. `heapq` provides a number of algorithms you can use with a [heap](https://en.wikipedia.org/wiki/Heap_(data_structure)),
a tree-like data structure that can be used to [efficiently sort](https://en.wikipedia.org/wiki/Heapsort)
items.

A full introduction to the ins and outs of the heap data structure is way beyond
the scope of this puzzle; the only two functions we need to know about for our
purposes are [`heapq.nlargest()`](https://docs.python.org/3/library/heapq.html#heapq.nlargest)
and [`heapq.nsmallest()`](https://docs.python.org/3/library/heapq.html#heapq.nsmallest).
They do exactly what they say they do: they list the `n` largest/smallest items
of an iterable. And just like similar functions such as `sorted()`, `min()`, and
`max()`, they let you provide an optional `key` argument to order the items by a
custom comparison key instead of their actual value.

In this case, we want to order the _keys_ from our `Counter` by their associated
_values_ from that `Counter`. We can create the necessary `key` function using
the `lambda` keyword,[^counter-get] which does the job nice and succinctly.

[^counter-get]: The `Counter.get` method would've worked all the same, but the
static type checker I use is _very_ unhappy with the idea that this method
_could_ return `None` instead of an `int`.

```py
>>> from collections import Counter
>>> from heapq import nlargest, nsmallest
>>> counts = Counter("beefcabbage")
>>> nlargest(3, counts, key=lambda n: counts[n])
['b', 'e', 'a']
>>> nsmallest(3, counts, key=lambda n: counts[n])
['f', 'c', 'g']
```

Now to rework our solution to use these two functions instead (remembering that
we want to return _both_ ID lists' products as the answers)...

```py title="2026\day01\solution.py" ins={2,9} ins="solve" ins="tuple[int, int]" ins="nlargest(3, counts, key=lambda n: counts[n])" ins=", prod(three_least_common)"
from collections import Counter
from heapq import nlargest, nsmallest
from math import prod

class Solution(IntSplitSolution):
    def solve(self) -> tuple[int, int]:
        counts = Counter(self.input)
        three_most_common = nlargest(3, counts, key=lambda n: counts[n])
        three_least_common = nsmallest(3, counts, key=lambda n: counts[n])
        return prod(three_most_common), prod(three_least_common)
```

...and would you look at that, we're _already_ finished with Day 1! How
refreshing, especially since it gave me a chance to showcase two functions I
like from `heapq`.
