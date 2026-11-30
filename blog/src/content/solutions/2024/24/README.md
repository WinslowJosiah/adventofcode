---
year: 2024
day: 24
title: "Crossed Wires"
slug: 2024/day/24
pub_date: "2026-11-30"
# concepts: []
---
## Part 1

We're analyzing a series of wires in a complex arrangement of wires and logic
gates. And we have to start _somewhere_, so let's start with parsing the input
so we know what sort of wire arrangement we're looking at.

The input is separated into two "blocks", input wires and gate connections, by a
double newline (which I get my solution framework to separate for me; you'll
want to use `str.split` for this). Each block is also made up of multiple lines,
which we can split up with `str.splitlines`.

```py title="2024\day24\solution.py"
class Solution(StrSplitSolution):
    separator = "\n\n"

    def part_1(self) -> int:
        wires_block, gates_block = map(str.splitlines, self.input)
        ...
```

From here, we have to think about how we want to represent the wires. There are
a few different choices we could make, each with their own benefits and
drawbacks; for instance, my [initial solution](https://github.com/WinslowJosiah/adventofcode/blob/02cb694657855a17ade48dc1229712aa95692bbb/aoc/2024/day24/__init__.py#L44-L72)
used a `deque` to process each gate connecting the wires and propagate the
signals going through them, which helped me understand the process but led to
some mildly clunky code. So now that I'm revisiting this problem, I want to
choose a data structure that will make it _easy_ to ask what value a wire has.

```py title="2024\day24\solution.py" ins={1,3}
from collections.abc import Callable

type Wire = Callable[[], int]

class Solution(StrSplitSolution):
    ...
    def part_1(self) -> int:
        ...
        wires: dict[str, Wire] = {}
        ...
```

Let's try to represent wires with _functions_ which return the value of the
wire; we can use a `dict` which we call `wires` to map the name of each wire to
its corresponding function. For example, if `x00` should have a value of `1`,
then calling `wires["x00"]()` should return `1`. This will be convenient once we
get to processing the gates and their output wires, because the function for a
gate's output wire can simply call the functions of its input wires and combine
them with an AND (`&`), OR (`|`), or XOR (`^`).

We can create small anonymous functions using the `lambda` keyword, which we
will use to create all of our wire functions.

```py
>>> wires = {}
>>> # Input wires
>>> wires["x00"] = lambda: 1
>>> wires["x01"] = lambda: 1
>>> wires["x02"] = lambda: 1
>>> wires["y00"] = lambda: 0
>>> wires["y01"] = lambda: 1
>>> wires["y02"] = lambda: 0
>>> # Gate connections
>>> wires["z00"] = lambda: wires["x00"]() & wires["y00"]()
>>> wires["z01"] = lambda: wires["x01"]() ^ wires["y01"]()
>>> wires["z02"] = lambda: wires["x02"]() | wires["y02"]()
>>> # Output signals
>>> [wires[z_name]() for z_name in ("z00", "z01", "z02")]
[0, 0, 1]
```

But before we put this into practice, we need to be aware of a pesky behavior of
Python functions which will lead us to shoot ourselves in the foot if we're not
careful: [late binding](https://jellis18.github.io/post/2022-11-23-late-binding-python).

:::caution[How _not_ to shoot yourself in the foot with late binding]
Python will allow a function to use variables that are defined outside of its
[scope](https://en.wikipedia.org/wiki/Scope_(computer_programming)); these
variables then become "captured" (allowing the function to use them even _after_
the outside scope stops running), creating what is called a [closure](https://en.wikipedia.org/wiki/Closure_(computer_programming)).
This can be a very helpful feature if used well, and there are indeed many
interesting [use cases for closures in Python](https://realpython.com/python-closure).

But closures in Python are **late binding**, meaning the value of a captured
variable is only looked up when the function is called -- _not_ when it is
created! Consider what happens when creating many closures within a loop like
so:

```py
>>> funcs = []
>>> for i in range(5):
...     funcs.append(lambda: i)
...
>>> # FIXME We do NOT get [0, 1, 2, 3, 4] here!
>>> [f() for f in funcs]
[4, 4, 4, 4, 4]
```

We might have _expected_ the result here to be `[0, 1, 2, 3, 4]`, because those
were the values of `i` when each closure was created. But in fact, each
`lambda: i` function only looks up the value of `i` when it is _called_ -- at
which point `i` is equal to `4`![^late-binding-def]

[^late-binding-def]: By the way, this late binding behavior has _nothing_ to do
with the fact that we used `lambda` instead of `def`; the same behavior happens
when using `def` to create each function.

    ```py
    >>> funcs = []
    >>> for i in range(5):
    >>>     def new_func():
    ...         return i
    ...     funcs.append(new_func)
    ...
    >>> # FIXME Same issue; we do NOT get [0, 1, 2, 3, 4]!
    >>> [f() for f in funcs]
    [4, 4, 4, 4, 4]
    ```

So how do we ensure that the `i` value seen by these closures is different each
time we create a new function? There are a few ways to get around it, such as
using [`functools.partial`](https://docs.python.org/3/library/functools.html#functools.partial)
or supplying default argument values. But the [obvious](https://pep20.org/#obvious)
way to do it is to use a separate "[factory function](https://en.wikipedia.org/wiki/Factory_(object-oriented_programming))"
to create each of these closures, like this:

```py
>>> def create_new_func(arg):
...     return lambda: arg
...
>>> funcs = []
>>> for i in range(5):
...     funcs.append(create_new_func(i))
...
>>> # Now we get the expected result
>>> [f() for f in funcs]
[0, 1, 2, 3, 4]
```

Why does this work? Well, the problem was that each time `i` was read by each
closure, they were reading `i` from the same scope; _this_ is why they all saw
the same value. But Python creates a new local scope whenever a function is
called, meaning different invocations of the same function will create different
scopes. So creating each closure in a factory function will create different
scopes to read `i` from, which allows the `i` value for each closure to be
different like we want!

**Bottom line**: when creating multiple closures in a loop, create each one in a
factory function.
:::

It's not too difficult to handle this late binding quirk; long story short, we
just need to create each wire function from within a _separate_ function, and
we're good to go. First, we'll create the input wire functions, which return
some constant value (0 or 1).

```py title="2024\day24\solution.py"
...

class Solution(StrSplitSolution):
    ...
    def part_1(self) -> int:
        ...
        def create_input_wire(value: int) -> Wire:
            return lambda: value

        # Parse starting wires with initial values (e.g. x00: 1)
        for line in wires_block:
            wire, value_str = line.split(": ")
            # HACK We can't create the lambda function we want in this
            # scope, or else the value isn't captured the way we expect.
            # Hence, we bring the value to another scope (in a separate
            # function), and create the lambda function there instead.
            wires[wire] = create_input_wire(int(value_str))
        ...
```

Next, we'll create the gated wire functions, which return the result of a gate
being applied to two input wires. The values of the input wires can be read by
simply calling their functions from `wires`, and the gate can be applied to
those values using the `and_`, `or_`, and `xor` functions from the builtin
[`operator`](https://docs.python.org/3/library/operator.html#module-operator)
module.[^bitwise-and-or-xor]

[^bitwise-and-or-xor]: These functions don't do a _logical_ AND/OR/XOR, which
returns a boolean (i.e. `a and b`, `a or b`, `bool(a) != bool(b)`); instead,
they do a _bitwise_ AND/OR/XOR, which does the logical operator to each pair of
_bits_ from both integers and returns an integer (i.e. `a & b`, `a | b`,
`a ^ b`). This is okay, because the inputs and outputs are only ever 0 and 1
anyway.

```py title="2024\day24\solution.py"  ins={2,5-6}
...
from operator import and_, or_, xor  # pyright: ignore[reportUnknownVariableType]
...

type GateFunction = Callable[[int, int], int]
GATE_FUNCTIONS: dict[str, GateFunction] = {"AND": and_, "OR": or_, "XOR": xor}

class Solution(StrSplitSolution):
    ...
    def part_1(self) -> int:
        ...
        def create_gated_wire(a: str, gate: str, b: str) -> Wire:
            gate_func = GATE_FUNCTIONS[gate]
            return lambda: gate_func(wires[a](), wires[b]())

        # Parse wires that are the output of a gate
        # (e.g. x00 AND y00 -> z00)
        for line in gates_block:
            a, gate, b, _, c = line.split()
            # HACK Same capturing workaround as before.
            wires[c] = create_gated_wire(a, gate, b)
        ...
```

The gated wire functions allow for all of the different wires -- input wires
_or_ other gated wires -- to functionally connect to each other and transmit
their own signals. Now if we want to propagate the input signals through the
wires and determine the status of any wire in particular, all we have to do is
run its wire function!

Now all that's left to do is use these wires to get our answer. The wires with
names starting with Z will represent a binary number, where `z00` is the
rightmost bit, `z01` is the first bit to the left, `z02` is the second bit to
the left, and so on up to the leftmost bit. To make the code a bit more [sparse](https://pep20.org/#sparse)
and [readable](https://pep20.org/#readability), I break it up into a few simple
steps:

1. Collect the names of the wires starting with Z.
2. Sort the names of the wires in ascending order (`z00`, `z01`, `z02`, etc.),
and call each corresponding function from `wires` to get their bits.
3. Convert each bit to a string, and join them together in reverse order (so
`z00` is on the right, and the rest of the bits go leftward).
4. Use the `base` argument of [`int`](https://docs.python.org/3/builtins/functions.html#int)
to convert from a base-2 string to an integer.

```py title="2024\day24\solution.py" {"1":8} {"2":9} {"3":10} {"4":11}
...

class Solution(StrSplitSolution):
    ...
    def part_1(self) -> int:
        ...
        # What binary number is represented by the Z wires?
        z_wires = [wire for wire in wires if wire[0] == "z"]
        z_bits = [wires[wire]() for wire in sorted(z_wires)]
        z_str = "".join(str(bit) for bit in reversed(z_bits))
        z_value = int(z_str, 2)
        return z_value
```

The representation of the wires took some care to get right, but I'd say it
ended up being fairly elegant, both in theory and in practice. I'm much happier
with this solution than with my initial solution.

## Part 2

It's one thing for Part 2 to be harder than Part 1. It's another thing entirely
for Part 2 to be easier to work out _by hand_ than with a computer program.

When I completed this puzzle back in 2024, I had solved it by inspecting the
structure of my puzzle input and untangling it manually -- which, believe it or
not, was relatively simple (yet mind-numbingly repetitive). And when I finally
whipped up my [initial solution](https://github.com/WinslowJosiah/adventofcode/blob/02cb694657855a17ade48dc1229712aa95692bbb/aoc/2024/day24/__init__.py#L75-L214)
for Part 2 in _code_, I did my best to replicate the exact manual process I
used. This is often a decent way to come up with an algorithmic solution to a
problem... but in this case, the code I wrote felt like some of the _clunkiest_
code I had ever written.

With the benefit of hindsight, however, I think I'm ready to distill the
relevant observations into a simpler algorithm for untangling Part 2. I'm sure
my reworked solution will be much shorter, simpler, and more reliable for it.

---

Before we continue, it's immediately clear that we should be storing the
structure of the gate connections, in addition to wiring them up. So back in the
gates-block parsing step, we can create a `dict` called `gates` to store these
connections: it will map each output wire name to the names of the input wires
and gate it's connected to (e.g. if `x00 AND y00 -> z00` is a connection, then
the key `"z00"` will map to the value `("x00", "AND", "y00")`).

```py title="2024\day24\solution.py" ins="solve" ins="tuple[int, str]" ins={13}
...

class Solution(StrSplitSolution):
    ...
    def solve(self) -> tuple[int, str]:
        ...
        gates: dict[str, tuple[str, str, str]] = {}  # out: (a, gate, b)
        ...
        # Parse wires that are the output of a gate
        # (e.g. x00 AND y00 -> z00)
        for line in gates_block:
            a, gate, b, _, c = line.split()
            gates[c] = (a, gate, b)
            # HACK Same capturing workaround as before.
            wires[c] = create_gated_wire(a, gate, b)
        ...
```

It turns out that the structure of these connections is supposed to form an
"adder", which takes two numbers in binary and adds them together. In fact, it's
specifically a [ripple-carry adder](https://en.wikipedia.org/wiki/Adder_(electronics)#Ripple-carry_adder),
which follows a process similar to grade school addition: each corresponding
pair of bits is added from least significant to most significant, and each carry
bit "ripples" to the next pair of bits in line. The exact form of the adder can
be gleamed by examining the puzzle input in enough detail; I've prepared a
diagram below of what the general structure of logic gates looks like (truncated
to 4 bits).

:::image-figure[The adder circuit will have a structure like this. :br (In this image, the adder is calculating 11 + 13 = 24.)]
![A 4-bit adder circuit with many logic gates. The circuit takes bits x00 through x03 and y00 through y03 as input, and returns bits z00 through z04 as output.](adder.png)
:::

The most basic component of an adder like this is a "half adder", which takes
two single bits $A$ and $B$ as input and gives a sum bit $S$ and a carry bit
$C_{out}$ as output. The structure of a half adder is almost as simple as it
gets:

- $S$ is calculated as $A$ XOR $B$.
- $C_{out}$ is calculated as $A$ AND $B$.

The least significant bits `x00` and `y00` are added using a half adder, which
produces one sum bit and one carry bit. And because we now have a carry bit that
will ripple across the whole sum, each pair of bits must handle it with a "full
adder", which takes three bits $A$, $B$, and $C_{in}$ as input and gives a sum
bit $S$ and a carry bit $C_{out}$ as output. The structure of a half adder can
be described using two half adders and an OR gate[^full-adder-or-gate] like so:

- $A$ and $B$ are sent to a half adder, outputting sum bit $T_1$ and carry bit
$T_2$.
- $T_1$ and $C_{in}$ are sent to another half adder, outputting sum bit $S$ and
carry bit $T_3$.
- $C_{out}$ is calculated as $T_2$ OR $T_3$.

[^full-adder-or-gate]: Because only one of the inputs to the full adder's OR
gate will be true at a time, the OR gate _could_ be replaced with an XOR gate
without affecting how it works. (In this puzzle, an OR gate is used.)

Each pair of bits after the least significant (`x01` and `y01`, `x02` and `y02`,
etc.) are added using a full adder, which produces one sum bit and one carry
bit; the carry bit is then fed as input to the next full adder, on and on until
the most significant pair of bits. When all is said and done, the _final_ sum
bit will be the carry bit from the _most significant_ pair of bits.

This is how the ripple-carry adder we're repairing is _supposed_ to work... but
as the puzzle prompt tells us, the output wires of 4 pairs of its gates have
been swapped with each other, and we have to figure out which gates have had its
output wires swapped. In the end, we're supposed to report the output wires of
these bad gates, joined by commas in alphabetical order.

```py title="2024\day24\solution.py" /(\.\.\.)  #TODO/ ins=', ",".join(sorted(bad_wires))'
...

class Solution(StrSplitSolution):
    ...
    def solve(self) -> tuple[int, str]:
        ...
        # NOTE Part 2 reveals that the system of wires is an adder; it
        # is in fact a ripple-carry adder. We must detect any gates that
        # do not follow the exact structure the puzzle is looking for
        # (which can be gleamed by staring at the input long enough).
        def validate_gate(a: str, gate: str, b: str, c: str) -> bool:
            """
            Validate that a gate fits a ripple-carry adder structure.
            """
            ...  # TODO Add validate-gate-structure code

        # Which gates' output wires are invalid according to the adder's
        # expected structure?
        bad_wires = [
            c
            for c, (a, gate, b) in gates.items()
            if not validate_gate(a, gate, b, c)
        ]
        return z_value, ",".join(sorted(bad_wires))
```

The only question is, how do we validate whether any gate in particular is where
it's supposed to be and hasn't been swapped? Let's spell out the specific
expected structure of the adder's logic gates, and see if we can spot any
helpful patterns.

- For bit 0 (special case):
    - `x00 XOR y00 -> z00`
    - `x00 AND y00 -> carry_out`
- For bit `N` (general case, `N` &geq; 1):
    - `xN XOR yN -> temp1`
    - `xN AND yN -> temp2`
    - `temp1 XOR carry_in -> zN`
    - `temp1 AND carry_in -> temp3`
    - `temp2 OR temp3 -> carry_out`
        - Note that the very last `carry_out` wire is also the most significant
        output bit of the adder.

Here are the patterns I was able to spot, which ended up detecting every invalid
gate in my own puzzle input:[^more-patterns-needed]

- For each XOR gate:
    - If the inputs are X/Y wires, then the output is either `z00` or some input
    wire of a half adder.
    - Otherwise, the output is a Z wire.
- For each AND gate:
    - If the inputs are `x00` and `y00`, the output is some input wire of a half
    adder.
    - Otherwise, the output is some input wire of an OR gate.
- For each OR gate:
    - The output is either the most significant Z wire or some input wire of a
    half adder.

[^more-patterns-needed]: While my reworked solution is _much_ more robust than
my initial solution, it's not infallible; in testing, I've found that I can make
certain swaps in a valid adder which _aren't_ detected through use of these
patterns. I suppose more patterns would be needed before this would work in
_every_ situation; I'll have to get back to this later.

After writing a small `is_input_of` function to check whether a wire is an input
of a given type of gate, these patterns translate pretty directly to code. My
`validate_gate` function ends up looking like this:

```py title="2024\day24\solution.py" ins={7-11,21-47}
...

class Solution(StrSplitSolution):
    ...
    def solve(self) -> tuple[int, str]:
        ...
        def is_input_of(wire: str, gate: str) -> bool:
            return any(
                wire in (a, b) and g == gate
                for a, g, b in gates.values()
            )

        # NOTE Part 2 reveals that the system of wires is an adder; it
        # is in fact a ripple-carry adder. We must detect any gates that
        # do not follow the exact structure the puzzle is looking for
        # (which can be gleamed by staring at the input long enough).
        def validate_gate(a: str, gate: str, b: str, c: str) -> bool:
            """
            Validate that a gate fits a ripple-carry adder structure.
            """
            # NOTE Most wires are inputs of an XOR gate and an AND gate
            # (which output the low bit and high bit of a two-bit sum).
            # For brevity's sake, let's call such a wire "half-added".
            c_is_halfadded = is_input_of(c, "XOR") and is_input_of(c, "AND")

            if gate == "XOR":
                # If this XOR gate's inputs are X/Y wires...
                if {a[0], b[0]} == {"x", "y"}:
                    # ...the output should be either z00 or half-added
                    return c == "z00" or c_is_halfadded
                else:
                    # Otherwise, the output should be a Z wire
                    return c[0] == "z"
            elif gate == "AND":
                # If this AND gate's inputs are x00 and y00...
                if {a, b} == {"x00", "y00"}:
                    # ...the output should be half-added
                    return c_is_halfadded
                else:
                    # Otherwise, the output should be an input of an OR gate
                    return is_input_of(c, "OR")
            elif gate == "OR":
                # If this is an OR gate, the output should be either the
                # most significant Z wire or half-added
                return c == max(z_wires) or c_is_halfadded

            assert False, f"unexpected gate: {gate}"
        ...
```

Thinking about this puzzle is _very_ tricky (and I'm not entirely convinced my
solution is perfect), but I think this solution is definitely robust enough to
present. Onward to Day 25!
