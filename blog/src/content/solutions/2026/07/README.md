---
year: 2026
day: 7
title: "Lava Flows"
slug: 2026/day/7
pub_date: "2026-12-09"
# concepts: []
---
## Part 1

Lava flows? Yes, it most certainly does.

I'll just cut to the chase: Part 2 of this puzzle is _hard_. Hard enough that I
legitimately didn't know how to proceed for _hours_. And even when I checked out
[the Reddit solution thread](https://reddit.com/comments/1yeuk5m), most people
had just used external libraries with capabilities _far_ beyond my ability to
replicate within a single day.

Part 1 is easy enough that there is _very much_ more than one way to do it -- my
initial approach was similar to my approach for [2024 Day 24](/solutions/2024/day/24),
for example. But Part 2, though it asks the same fundamental question, _cannot_
be solved with the same easy approaches as Part 1. As I scrolled through other
people's solutions and sat as deep in thought as I ever had for Advent of Code,
it dawned on me that the [obvious](https://pep20.org/#obvious) solution was one
I had been dreading for about a year...[^2025-day-10] and thus, that approach is
the one I will explain.

[^2025-day-10]: Specifically, I'm referring to Advent of Code [2025 Day 10](/solutions/2025/day/10),
when I was narrowly able to _avoid_ explaining the "Gaussian elimination"
approach that was so common that day. But it's more work than it's worth to
avoid explaining that technique now.

But let's back up a bit first. What are we being asked to _do_? And more
importantly, how might we try to _model_ this task, in a way that we could write
a program to complete?

### Approach

The puzzle input is in the form of instructions, which are meant to help us find
several named 2D locations. To illustrate, I'll be using the following example
input:[^example-credit]

```text
A is at 6,8
B is +10,-4 from C
A is between B and C
```

- `A is at 6,8` means that the coordinates of `A` are exactly $(6, 8)$.
- `B is +10,-4 from C` means that `B`'s coordinates can be found by starting at
`C`'s coordinates, and going `+10,-4` from there.
    - For example, if `C` were at $(7, 5)$, then `B` would be at
    $(7 + 10, 5 - 4)$, or $(17, 1)$.
- `A is between B and C` means that `A` is at the _exact midpoint_ between `B`
and `C`.
    - For example, if `B` were at $(7, 5)$ and `C` were at $(1, 13)$, then `A`
    would be at $(\frac{7 + 1}{2}, \frac{5 + 13}{2})$, or $(4, 9)$.

[^example-credit]: This example is inspired by the one in [this Reddit comment](https://reddit.com/comments/1yez2i0/comment/19trcety8xjdv)
by `u/Zefick`. In my opinion, it's a particularly elegant way to see that simply
following the instructions may not be enough to determine the locations, even if
there _is_ a unique solution.

Given these instructions relating these locations together, what are the
coordinates of `B`? What are the coordinates of `C`? Here, it's _not_ enough to
simply follow the instructions to directly locate `B` and `C`; we must use some
more powerful approach.

The instructions set up numerical relationships between the coordinates, in a
way that feels similar to _equations_. In fact, `is` can be thought of as
"equals", and `from` and `between` directly describe mathematical operations
_between_ coordinates. Let's set up equations corresponding to our example; for
the purpose of this walkthough, we will focus on equations for only the _X
coordinates_.

| Instruction            | Equation for X coordinate | Why?                                      |
| ---------------------- | ------------------------- | ----------------------------------------- |
| `A is at 6,8`          | A = 6                     | `A`'s X coordinate is 6                   |
| `B is +10,-4 from C`   | B = C + 10                | `B`'s X coordinate is +10 away from `C`'s |
| `A is between B and C` | A = (B + C) &divide; 2    | `A` is at the midpoint of `B` and `C`     |

Performing some simple algebra on these equations to get all variables on the
left-hand side and leave all constant terms on the right-hand side, we arrive at
the following [system of linear equations](https://en.wikipedia.org/wiki/System_of_linear_equations),
with one equation per row:

$$
\begin{alignedat}{3}
 A &       &   &       &   & = 6 \\
   &       & B & {}-{} & C & = 10 \\
2A & {}-{} & B & {}-{} & C & = 0
\end{alignedat}
$$

To get the solutions for $A$, $B$, and $C$, we'll want to manipulate these
equations so that each variable stands alone in each equation. One easy way to
do this is **elimination** -- also known as [Gaussian elimination](https://en.wikipedia.org/wiki/Gaussian_elimination),
or Gauss-Jordan elimination.[^gaussian-elimination] I'll use that technique to
solve this example; if you want a more thorough walkthrough of this general
technique, I recommend watching [this YouTube tutorial](https://youtu.be/T2Gtt8WygiU&list=PLybg94GvOJ9FoGQeUMFZ4SWZsr30jlUYK&index=139)
on Gauss-Jordan elimination from Professor Dave Explains.

[^gaussian-elimination]: Technically speaking, these three terms refer to
slightly different things:

    - "Elimination" is a general name for the process of solving a system of
    linear equations by repeatedly eliminating variables.
    - "Gaussian elimination" is the name for doing this process with a [matrix](https://en.wikipedia.org/wiki/Matrix_(mathematics))
    of coefficients, rather than equations themselves. The rows of the matrix
    will correspond to equations, and the final equations will be easy to solve
    using back-substitution.
    - "Gauss-Jordan elimination" is the name for doing both Gaussian elimination
    _and_ back-substitution using the matrix of coefficients. That way, the
    solutions for each variable can be read directly from the final matrix.

During elimination, we're allowed to apply two basic operations to the
equations:[^swapping-rows]

[^swapping-rows]: Three, if you count swapping rows of equations (which would
matter in the context of doing this using matrices).

1. We can multiply or divide both sides of an equation by any (nonzero) value.
For instance, we can take $2X + 4Y = 14$, divide by 2, and get $X + 2Y = 7$.
2. We can add or subtract any two equations; this happens termwise on both sides
of the equation, and like terms on the same side are combined. For instance, we
can add $X + 2Y = 7$ and $3X + Y = 11$, and get $4X + 3Y = 18$.

    - In fact, if you consider both of these operations together, we can actually
    add or subtract _any_ scaled version of an equation with _any other_ scaled
    version of an equation. For instance, we can multiply $X + 2Y = 7$ by 3,
    subtract it from $3X + Y = 11$, and get $0X - 5Y = -10$ (or just $-5Y = -10$
    after simplifying).

Going back to our example equations...

$$
\begin{alignedat}{3}
 A &       &   &       &   & = 6 \\
   &       & B & {}-{} & C & = 10 \\
2A & {}-{} & B & {}-{} & C & = 0
\end{alignedat}
$$

...let's use them to perform elimination. First, we must choose a variable term
with some _nonzero_ coefficient; this variable term is called the "**pivot**",
and we proceed by eliminating the pivot from the rest of the equations. Let's
start with the first equation; here, we have no choice but to use its $A$ term
(just $A$, in this case) as the pivot.

Now we want to eliminate $A$ from the other equations -- which we'll do by
adding/subtracting a scaled version of this equation to each other equation,
chosen so that their $A$ terms become 0. Notice that the third equation contains
the term $2A$; we can eliminate it by subtracting 2 times the first equation
from the third equation, which zeros out its $A$ term and affects the rest of it
like so.

$$
\begin{alignedat}{4}
 A &       &   &       &   & = 6   & & \\
   &       & B & {}-{} & C & = 10  & & \\
   & {}-{} & B & {}-{} & C & = -12 & \quad L_3 \leftarrow L_3 - 2L_1 &
\end{alignedat}
$$

Now let's move on to the second equation; we'll choose its $B$ term (just $B$)
as the pivot this time. We now want to eliminate the $B$ terms from the rest of
the equations. Notice that the third equation contains the term $-B$; we can
eliminate it by adding the second equation to the third equation.

$$
\begin{alignedat}{4}
 A & \phantom{{}-{}} &   &       &    & = 6  & & \\
   &                 & B & {}-{} & C  & = 10 & & \\
   &                 &   & {}-{} & 2C & = -2 & \quad L_3 \leftarrow L_3 + L_2 &
\end{alignedat}
$$

Now let's move on to the third equation -- which you'll notice only has a
_single_ variable term, because the others were eliminated! We have to choose
the $C$ term ($-2C$) as the pivot this time, and our final elimination step will
be to eliminate the $C$ terms from the rest of the equations.

Before that, though, let's scale the third equation so its $C$ term has a
coefficient of 1, and becomes just $C$ -- as we want our results to be in the
form of the bare variables and their values. We can do this here by dividing the
whole equation by -2.

$$
\begin{alignedat}{4}
 A & \phantom{{}-{}} &   &       &   & = 6  & & \\
   &                 & B & {}-{} & C & = 10 & & \\
   &                 &   &       & C & = 1  & \quad L_3 \leftarrow L_3 \div -2 &
\end{alignedat}
$$

Notice that the second equation contains the term $-C$; we can eliminate it by
adding the third equation to the second equation.

$$
\begin{alignedat}{4}
 A & \phantom{{}-{}} &   &                 &   & = 6  & & \\
   &                 & B & \phantom{{}-{}} &   & = 11 & \quad L_2 \leftarrow L_2 + L_3 & \\
   &                 &   &                 & C & = 1  & &
\end{alignedat}
$$

And now we've solved our system of equations: $A = 6$, $B = 11$, and $C = 1$. By
design, these are the X coordinates of each of the three locations in our
example! We could also imagine doing the same process with new equations to
solve for the Y coordinates -- in fact, try it yourself! -- to find that `A` is
at `6,8`, `B` is at `11,6`, and `C` is at `1,10`.

:::attention
A system of linear equations will fall into one of three categories:

1. It could have _exactly one solution_, as with the example we walked through.
2. It could have _infinitely many solutions_, with some equations having "free
variables" that can't be eliminated without breaking our progress.
3. It could have _no solutions at all_, in the case that one of the equations
becomes something nonsensical like $0 = 1$. This would make the system of
equations **inconsistent**.

For an Advent of Code puzzle, it's pretty safe to assume that whatever system of
equations we come up with to describe the puzzle will at least be _consistent_.
But it is definitely worth keeping in mind for real-world use cases.
:::

This elimination approach ends up being _extremely_ helpful for us today. Once
we implement it, we can use it to solve both Part 1 _and_ Part 2 -- once we turn
the natural-language instructions we're given into equations, that is. And now
that I've worked on and iterated upon my own implementation for _multiple_ days,
I'm ready to show you just how manageable -- even [beautiful](https://pep20.org/#beautiful)
-- this seemingly scary elimination approach can be.

### Implementation

Quickly before I dive into the implementation, let's talk about what the
coordinates will look like in code, and how they will be manipulated. I would
normally break out the `GridPoint` type from my custom [`grids` module](https://github.com/WinslowJosiah/adventofcode/tree/main/solutions/utils/grids.py)
for this, but that assumes the coordinates are all integers -- thanks to that
"is between" instruction, they _could_ be fractions! To handle this, the X and Y
coordinates of a location should be represented with the [`fractions.Fraction`](https://docs.python.org/3/library/fractions.html#fractions.Fraction)
type from the standard library,[^complex-numbers] which behaves pretty much like
you'd expect a fraction to behave.

[^complex-numbers]: It is sometimes convenient to instead represent a coordinate
pair as a single [complex number](https://en.wikipedia.org/wiki/Complex_number),
with a "real" and "imaginary" part that are handled separately during addition;
Python provides the built-in type [`complex`](https://docs.python.org/3/builtins/functions.html#complex)
for these complex numbers. But I chose not to do that this time, because Python
represents them internally with a pair of floating-point numbers, which are
generally [not as accurate](https://0.30000000000000004.com) as people expect
them to be -- and especially for applications such as equation solving, this can
lead to numerical instability [in extreme cases](https://youtu.be/T7qQzQsYb_c).

So let's create two small helper functions that convert to and from a pair of
`Fraction` coordinates (my code calls these coordinate pairs `FractionPoint`s).
And when converting the coordinates to a string for the final answer, we can
validate that both coordinates are integers using the `Fraction.is_integer()`
method.

```py title="2026\day07\solution.py"
from fraction import Fraction

type FractionPoint = tuple[Fraction, Fraction]

def parse_point(text: str) -> FractionPoint:
    x, y = map(Fraction, text.split(","))
    return (x, y)

def format_point(point: FractionPoint) -> str:
    if not all(dim.is_integer() for dim in point):
        raise ValueError(f"non-integer coordinates: {point}")
    return ",".join(map(str, point))
```

Now let's think about how to represent each _equation_ in our linear system. The
way we were manipulating them for our example had all the variables on the left
-- each with their own coefficient -- and all the constants on the right. We
could represent an equation's _variable_ terms as a `dict` mapping a variable's
name to its coefficient, and we could represent the _constant_ term as a
coordinate pair (i.e. our `FractionPoint` type alias).

...wait, we're using a _pair_ of values instead of a _single_ value? Does that
even _work_? Believe it or not, yes it does; we just have to handle the X and Y
part of the coordinate pair separately. You can think of it like having two
parallel systems of equations, one for the X values and one for the Y values,
and solving them both at once.

```py title="2026\day07\solution.py"
...

class Equation:
    terms: dict[str, Fraction]
    const: FractionPoint
    ...
```

Now let's fill in more details of the `Equation` class we just created. We can
use the [`dataclasses.dataclass`](https://docs.python.org/3/library/dataclasses.html)
decorator to avoid writing some class-related boilerplate, such as the
`__init__()` method we would normally need to write.

And while a `dataclass` will handle simple initialization for us, any processing
we need to do afterwards should be done in a [`__post_init__()`](https://docs.python.org/3/library/dataclasses.html#dataclasses.__post_init__)
method we define on the `dataclass`. In this case, we will remove any variable
terms with a coefficient of 0 from the equation, because it's better for the
equations to be [sparse](https://pep20.org/#sparse) if each one won't have a lot
of nonzero variable terms anyway.

```py title="2026\day07\solution.py" ins={1,4,9-15}
from dataclasses import dataclass
...

@dataclass
class Equation:
    terms: dict[str, Fraction]
    const: FractionPoint

    def __post_init__(self):
        # Only store terms with nonzero coefficients
        self.terms = {
            name: coeff
            for name, coeff in self.terms.items()
            if coeff != 0
        }
    ...
```

Just like how we were able to multiply/divide an equation by a number and
add/subtract one equation with another equation, we should also be able to do
the same with our `Equation` class. Python allows us to give a class this
behavior by implementing [special methods](https://docs.python.org/3/reference/datamodel.html#specialnames)
(often called "magic methods" or "dunder methods"); let's implement a few of
these, so we can later use them to perform elimination.

- [`__mul__()`](https://docs.python.org/3/reference/datamodel.html#object.__mul__)
allows us to multiply an object with something, and returns a new instance of
that object after the multiplication.

    We'll use this to get a version of an equation multiplied by some
    `Fraction`; e.g. `eq * Fraction(2)` will give us a new equation with the
    variable coefficients and the constant term multiplied by 2.
- [`__itruediv__()`](https://docs.python.org/3/reference/datamodel.html#object.__itruediv__)
allows us to divide an object by something _in place_ (modifying itself) --
using the "augmented division" operator (`/=`) -- and returns the object itself
(`self`) after the division.

    We'll use this to in-place divide an equation by some `Fraction`; e.g.
    `eq /= Fraction(4)` will divide the equation's variable coefficients and
    constant term by 4, and store the result back into the equation itself.
- [`__isub__()`](https://docs.python.org/3/reference/datamodel.html#object.__isub__)
allows us to subtract something from an object _in place_ (modifying itself) --
using the "augmented subtraction" operator (`-=`) -- and returns the object
itself (`self`) after the subtraction.

    We'll use this to in-place subtract one equation from another equation; e.g.
    `eq -= other_eq` will subtract the variable coefficients and constant term
    for `other_eq` from the corresponding parts of `eq`, and store the result
    back into `eq`.

(We could also implement _many_ other special methods that would belong in a
more general-use class, but we'll only be using these three today.)

```py title="2026\day07\solution.py" ins={1,7-11,13-20,22-39}
from typing import Self
...

@dataclass
class Equation:
    ...
    def __mul__(self, value: Fraction) -> Self:
        return type(self)(
            terms={name: coeff * value for name, coeff in self.terms.items()},
            const=(self.const[0] * value, self.const[1] * value),
        )

    def __itruediv__(self, value: Fraction) -> Self:
        for name, coeff in self.terms.items():
            self.terms[name] = coeff / value
        self.const = (
            self.const[0] / value,
            self.const[1] / value,
        )
        return self

    def __isub__(self, other: Self) -> Self:
        # HACK This line protects against the "self is other" case;
        # otherwise, both self and other would change.
        other_terms_items = list(other.terms.items())

        for name, coeff in other_terms_items:
            result = self.terms.get(name, Fraction(0)) - coeff
            # Only keep this term if its coefficient is nonzero
            if result:
                self.terms[name] = result
            else:
                self.terms.pop(name, None)
        self.const = (
            self.const[0] - other.const[0],
            self.const[1] - other.const[1],
        )
        return self
```

Hopefully the implementations I gave are self-explanatory (for the most part).
The biggest implementation detail to point out is these few lines in the
`__isub__()` method, which are there for the purpose of removing any terms from
the equation whose coefficients become 0 -- just like in the `__post_init__()`
method from before.

```py title="2026\day07\solution.py" {10-14}
...

@dataclass
class Equation:
    ...
    def __isub__(self, other: Self) -> Self:
        ...
        for name, coeff in other_terms_items:
            result = self.terms.get(name, Fraction(0)) - coeff
            # Only keep this term if its coefficient is nonzero
            if result:
                self.terms[name] = result
            else:
                self.terms.pop(name, None)
        ...
    ...
```

We now have a usable `Equation` class! Let's use it to perform elimination on
the instructions from the puzzle.

---

To build a system of equations from the given instructions, each instruction
line must be parsed into an `Equation`. If we first use `str.split()` to split
the line by whitespace, we can use the [`match`](https://peps.python.org/pep-0636/)
statement to check which of the three expected patterns the line matches.

Each pattern will correspond to one of the three forms of equations from our
example -- which, for our process to work, must be rearranged to have all
variable terms on one side and a constant term on the other -- and we can use
the `Equation()` constructor to initialize each of them.

```py title="2026\day07\solution.py"
def parse_line(line: str) -> Equation:
    match line.split():
        case [x, "is", "at", point_text]:
            # "X is at Point": X = Point
            return Equation(
                terms={x: Fraction(1)},
                const=parse_point(point_text),
            )
        case [y, "is", offset_text, "from", x]:
            # "Y is Offset from X": X + Offset = Y
            # In linear-system form: Y - X = Offset
            return Equation(
                terms={y: Fraction(1), x: Fraction(-1)},
                const=parse_point(offset_text),
            )
        case [z, "is", "between", x, "and", y]:
            # "Z is between X and Y": (X + Y) / 2 = Z
            # In linear-system form: 2Z - X - Y = 0
            return Equation(
                terms={z: Fraction(2), x: Fraction(-1), y: Fraction(-1)},
                const=(Fraction(0), Fraction(0)),
            )
        case _:
            raise ValueError(f"cannot parse: {line}")
```

Once we use this to get equations for all given instructions, we will do these
three steps on each of them to perform the elimination:

1. Choose a nonzero term as the "pivot"; this is the term which we will
eliminate from all other equations.
2. Scale the equation so the pivot's coefficient is 1.
3. Eliminate the pivot from all other equations by subtracting a scaled copy of
this equation.

    To do this, we multiply the first equation by the pivot's coefficient in the
    _other_ equation, then we subtract this from the other equation; the pivot's
    coefficient will end up being 0, and will thus be eliminated.

```py title="2026\day07\solution.py" {"1":12} {"2":14} {"3":17-19}
...

class Solution(StrSplitSolution):
    def part_1(self) -> str:
        equations = [parse_line(line) for line in self.input]

        for pivot_eq in equations:
            # If this equation has no nonzero terms, skip it
            if not pivot_eq.terms:
                continue
            # Choose a nonzero term as the "pivot"; we will eliminate it
            pivot = next(iter(pivot_eq.terms))
            # Scale this equation so the pivot's coefficient is 1
            pivot_eq /= pivot_eq.terms[pivot]
            # Eliminate the pivot from all other equations by
            # subtracting a scaled copy of this equation
            for other_eq in equations:
                if other_eq is not pivot_eq and pivot in other_eq.terms:
                    other_eq -= pivot_eq * other_eq.terms[pivot]
        ...
```

Each equation will then have as many variables eliminated from them as possible.
If we're lucky, most of these equations will have _one_ variable in them, with
_one_ unique solution for that variable. We'll take a moment to go through each
equation, and pull out these solutions found in these one-variable equations.

It also pays to check that the equations with _no_ variables in them, if any,
have results that make sense; if adding _zero_ variables together results in
any coordinates other than `(0, 0)`, the system of equations is inconsistent and
our solution can be thrown out.

```py title="2026\day07\solution.py"
...

class Solution(StrSplitSolution):
    def part_1(self) -> str:
        ...
        solved: dict[str, FractionPoint] = {}
        # Check each equation for solved variables
        for eq in equations:
            if not eq.terms:
                # If no nonzero terms, constant must be 0, or else the
                # system is inconsistent
                if eq.const != (0, 0):
                    raise ValueError("inconsistent system")
            elif len(eq.terms) == 1:
                # If one nonzero term, that term is a solved variable
                (name,) = eq.terms
                solved[name] = eq.const
        ...
```

Now that we know the coordinates of as many solved locations as we can find, we
can ask for the coordinates of `SHOVEL` directly.

```py title="2026\day07\solution.py"
...

class Solution(StrSplitSolution):
    def part_1(self) -> str:
        ...
        shovel = solved["SHOVEL"]
        return format_point(shovel)
```

That felt like a lot of work to get the answer, especially since we could've
happened to get this answer with some other approach _less_ [complicated](https://pep20.org/#complex)
than elimination... but when Part 2 comes, you're going to appreciate that we
did all this work so early.

## Part 2

If you skipped my solution to Part 1, [please _don't_ have done that](https://youtu.be/4y1FYR3H_f0?t=1m8s).
The approach I used for Part 1 was intentionally powerful enough to easily solve
_both_ parts at once, so refer back to my entire [Part 1](#part-1) writeup to
catch up on the details.

As for Part 2, the only thing that changes is that we instead want the
coordinates of `X`. This can easily be added to our Part 1 solution to unify
both parts.

```py title="2026\day07\solution.py" ins=/def (solve)/ ins="tuple[str, str]" ins=", format_point(x)" ins={7}
...

class Solution(StrSplitSolution):
    def solve(self) -> tuple[str, str]:
        ...  # Part 1 code from before
        shovel = solved["SHOVEL"]
        x = solved["X"]
        return format_point(shovel), format_point(x)
```

So why did we use the elimination approach in the first place? _This_ is why:
the `X` is extremely difficult to find otherwise.

The puzzle input is specially constructed to make finding the coordinates of
`SHOVEL` a more or less direct matter of following the instructions to find it.
But even though the `X` location _exists_ in the input, it only exists
_indirectly_ (i.e. as something like `DEF is between GHI and X`), which makes
finding the coordinates of `X` a challenge with a more naive approach. And _even
if you know that_, trying to take that into account will either lead you to an
endless instruction-following loop, or just make your head spin.

Because of this, almost _everyone_ who solved the puzzle went from using some
easier approach for Part 1 to using the elimination approach for Part 2.[^no-elimination]
This was no different for me. So for this writeup, I wanted to present the more
powerful approach up front, and save us the trouble of having to completely
reframe the answer to two similar questions.

[^no-elimination]: I could only find a few solutions that _didn't_ use
elimination to solve today's puzzle, such as the ones from Redditors
[`u/_garden_gnome_`](https://reddit.com/comments/1yeuk5m/comment/19ts5hb0z7erk)
and [`u/4HbQ` on Reddit](https://reddit.com/comments/1yeuk5m/comment/19tr04e2qgghs).
Though in this case, if you know even _basic_ algebra, elimination is probably
the [easier](https://pep20.org/#easy) solution to come up with and explain.

I think this was the right call. Thanks to this, we now have elimination as a
tool in our back pocket, ready to bring out once the situation calls for it.
(And you'd be surprised how often it applies!)
