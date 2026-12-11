---
year: 2026
day: 8
title: "Word Pass"
slug: 2026/day/8
pub_date: "2026-12-10"
# concepts: [recursion]
---
## Part 1

I don't know how secure it is to store your password as the _exact_ steps needed
to derive it... but lucky for us, that's exactly what the elves have done. We
have the steps, so what is the password?

First, let's parse the password information: seed, start position, and length.

```py title="2026\day08\solution.py"
def parse_password_info(lines: list[str]) -> tuple[str, int, int]:
    seed, *numbers = (line.split()[-1] for line in lines)
    start_pos, length = map(int, numbers)
    return seed, start_pos, length
```

Once we have this information, the puzzle description tells us exactly what to
do with it. We just have to keep a few subtleties in mind to avoid any
[off-by-one errors](https://en.wikipedia.org/wiki/Off-by-one_error):

- According to Python's conventions, the first character of a string is at index
`0`, the second character is at index `1`, the third character is at index `2`,
and so on. In general, the `n`th character of a string is at index `n-1`.
- If you try slicing a string in Python (using the notation `s[start:stop]`),
the stop point is _not_ included. For example, `"Hello World"[0:4]` gets each
character from indices 0 to 4 _but not including 4_, resulting in `"Hell"` --
and not `"Hello"` like we might expect.

These behaviors make sense if you think about them, but it's also easy for them
to slip your mind if you're not careful.

In my implementation, I tried to draw a distinction between different values
that are off by one in this way. For instance, in the below code, `start_pos`
(the "Password start" value from the input) is 1 more than `start_index` (the
index "Password start" should read from), and `n` (the step number) is 1 more
than `window_start` (the index of the `n`th letter, from which to read a window
of `n` letters). Keeping this in mind, it's not too difficult to see that this
implements the algorithm from the puzzle description correctly.

```py title="2026\day08\solution.py"
...

class Solution(StrSplitSolution):
    def part_1(self) -> str:
        seed, start_pos, length = parse_password_info(self.input)
        start_index = start_pos - 1

        extended_string, n = seed, 1
        while len(extended_string) <= start_index + length:
            # Take window of N letters starting from the Nth letter
            window_start = n - 1
            window = extended_string[window_start : window_start + n]
            # Append them in reverse order
            extended_string += window[::-1]
            n += 1  # Next step!

        password = extended_string[start_index : start_index + length]
        return password
```

With that, we have the password! But if it's as easy as _this_ to derive the
password, it can't be very secure; we _must_ be missing something.

## Part 2

Increasing the password start value to a point where storing the whole extended
string would take _terabytes_ of memory? That certainly _feels_ more secure. But
there has to be some sort of catch here, right?

Indeed there is, but it requires us to think carefully about exactly how the
extended string is generated. The letters we add to the end of the string depend
on the letters from a sliding and growing window closer to the _start_ of the
string. So if we can figure out how to take any index into the string and work
backwards to the window it came from... we might just have a **recursive
algorithm** on our hands.

At each step N, a block of N letters from the start of our window is added to
the end of the string. The total number of added letters at step N, therefore,
is the sum of the numbers from 1 to N. As we do more steps, the resulting
sequence of added letter counts will grow like this:

| Step | # Added Letters |
| :--: | :-------------: |
|  1   |      **1**      |
|  2   |   3 (1+**2**)   |
|  3   |   6 (3+**3**)   |
|  4   |  10 (6+**4**)   |
|  5   |  15 (10+**5**)  |
|  6   |  21 (15+**6**)  |
|  7   |  28 (21+**7**)  |
|  8   |  36 (28+**8**)  |
|  9   |  45 (36+**9**)  |
|  10  | 55 (45+**10**)  |
|  11  | 66 (55+**11**)  |
| ...  |       ...       |

This sequence of numbers has a name: the [triangular numbers](https://en.wikipedia.org/wiki/Triangular_number).
And luckily for us, there is a well-known formula to find a term of the sequence
at _any_ index you want -- and a _less_ well-known formula to do the opposite,
to find the _index_ of any _term_ of the sequence. If $x$ is the triangular
number at index $n$ (or in other words, if $n$ is the "triangular root" of $x$),
then:

$$
\begin{gather*}
x = \frac{n (n + 1)}{2} \\
n = \frac{\sqrt{8x + 1} - 1}{2}
\end{gather*}
$$

These formulas will be very useful to us; let's take a moment to quickly
implement functions for them.

```py title="2026\day08\solution.py"
from math import isqrt

def triangular_number(index: int) -> int:
    """Triangular number at given index."""
    return index * (index + 1) // 2

def integer_triangular_root(value: int) -> int:
    """Largest integer `n` where `triangular_number(n) <= value`."""
    return (isqrt(8 * value + 1) - 1) // 2
```

:::note
I use the `//` (floor division) operator to truncate both results to integers;
this is important to point out, because the "triangular root" formula would
return a non-integer in the case of $x$ being _between_ two triangular numbers,[^isqrt]
and we just want the largest integer value that doesn't overshoot this result.
:::

[^isqrt]: This is mainly due to the square root part of the formula (i.e.
$\sqrt{8x + 1}$) not being an integer. Interestingly, this means that a number
$x$ is a triangular number _if and only if_ $8x + 1$ is a perfect square.

    I use [`math.isqrt`](https://docs.python.org/3/library/math.html#math.isqrt)
    instead of [`math.sqrt`](https://docs.python.org/3/library/math.html#math.sqrt)
    to avoid floating-point inaccuracies with the result of the square root, at
    the cost of truncating it to an integer; you'd think that truncation
    _midway_ through the formula would throw off the results, but here it turns
    out to be fine.

These functions will have a _direct_ interpretation in terms of the
string-extension algorithm:

- A window starting at index `w` of the _whole string_ will add a block starting
at index `triangular_number(w)` of the _appended portion_ of the string.
- Likewise, index `a` of the _appended portion_ of the string will have come
from a window starting at index `integer_triangular_root(a)` of the _whole
string_.

This is enough information for us to get started. As I said before, we can think
of this as a **recursive algorithm**, which finds the letter at a given index in
the extended string in terms of the letter at an _earlier_ index in the string.[^iterative-algorithm]
Let's try and come up with our **base case** and **recursive case**.

[^iterative-algorithm]: We could also think of this as an _iterative_ algorithm,
which decreases the index in that way until it's within the bounds of the seed.
That works too -- and it'll be more efficient in time and call-stack memory in
the long run -- but I thought it was easier to understand the algorithm
recursively.

- **Base case**: If the index is within the initial seed string, return the
letter at that index in the seed.
- **Recursive case**:
    - Calculate the index relative to the _appended portion_ (which we'll call
    the "appended index").
    - The window this block is from starts at `integer_triangular_root` of the
    appended index; this block starts at `triangular_number` of the window's
    starting index.
    - Calculate the index relative to the start of _this block_ (which we'll
    call the "block index").
    - Return the letter at the block index going _backwards_ from the _end_ of
    the window -- because the window was added backwards in the first place.

Don't worry if that description was a bit hard to follow; it's difficult to be
precise when talking about all this math with all these indices. But what I mean
by all of that is something akin to the following code:

```py title="2026\day08\solution.py"
def letter_at(index: int, seed: str) -> str:
    """Letter at given index of the extended password string."""
    # Retrieve letter from seed if possible
    if index < len(seed):
        return seed[index]

    appended_index = index - len(seed)
    # NOTE The total number of appended characters will be a triangular
    # number. A window starting at index i into the extended string
    # becomes a block starting at index T(i) into the appended portion,
    # and vice versa.
    window_start = integer_triangular_root(appended_index)
    block_start = triangular_number(window_start)
    block_index = appended_index - block_start

    # NOTE The window has N letters, and starts at index N - 1; thus,
    # the end of the window is at index (N - 1) + (N - 1), or
    # window_start + window_start.
    window_end = window_start + window_start
    # Retrieve letter from end of window going backwards (because it's
    # been reversed before being appended)
    return letter_at(window_end - block_index, seed)
```

With this function in hand, we can use it to quickly get the letters at every
possible index into the password -- even if it starts _100 trillion_ letters
farther out than before!

```py title="2026\day08\solution.py" ins=/def (_solve)/ ins=", offset: int = 0" ins={6,9-12,15-16,18-19}
...

class Solution(StrSplitSolution):
    def _solve(self, offset: int = 0) -> str:
        seed, start_pos, length = parse_password_info(self.input)
        start_pos += offset  # Shift start position for Part 2
        start_index = start_pos - 1

        password = "".join(
            letter_at(i, seed)
            for i in range(start_index, start_index + length)
        )
        return password

    def part_1(self) -> str:
        return self._solve()

    def part_2(self) -> str:
        return self._solve(offset=100_000_000_000_000)
```

In my opinion, this was a fun day to figure out the trick to. And because the
number crunching we're doing here is so simple, this turns out to be my
quickest-running solution so far this year -- _33 microseconds_ on my machine!
Not too shabby.
