# https://adventofcode.com/2024/day/24

from collections.abc import Callable
from operator import and_, or_, xor  # pyright: ignore[reportUnknownVariableType]

from ...base import StrSplitSolution, answer


type Wire = Callable[[], int]
type GateFunction = Callable[[int, int], int]
GATE_FUNCTIONS: dict[str, GateFunction] = {"AND": and_, "OR": or_, "XOR": xor}


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2024 Day 24.
    """
    _year = 2024
    _day = 24

    separator = "\n\n"

    @answer((66055249060558, "fcd,fhp,hmk,rvf,tpc,z16,z20,z33"))
    def solve(self) -> tuple[int, str]:
        wires_block, gates_block = map(str.splitlines, self.input)
        wires: dict[str, Wire] = {}
        gates: dict[str, tuple[str, str, str]] = {}  # out: (a, gate, b)

        def create_input_wire(value: int) -> Wire:
            return lambda: value

        # Parse input wires with initial values (e.g. x00: 1)
        for line in wires_block:
            wire, value_str = line.split(": ")
            # HACK We can't create the lambda function we want in this
            # scope, or else the value isn't captured the way we expect.
            # Hence, we bring the value to another scope (in a separate
            # function), and create the lambda function there instead.
            wires[wire] = create_input_wire(int(value_str))

        def create_gated_wire(a: str, gate: str, b: str) -> Wire:
            gate_func = GATE_FUNCTIONS[gate]
            return lambda: gate_func(wires[a](), wires[b]())

        # Parse wires that are the output of a gate
        # (e.g. x00 AND y00 -> z00)
        for line in gates_block:
            a, gate, b, _, c = line.split()
            gates[c] = (a, gate, b)
            # HACK Same capturing workaround as before.
            wires[c] = create_gated_wire(a, gate, b)

        # What binary number is represented by the Z wires?
        z_wires = [wire for wire in wires if wire[0] == "z"]
        z_bits = [wires[wire]() for wire in sorted(z_wires)]
        z_str = "".join(str(bit) for bit in reversed(z_bits))
        z_value = int(z_str, 2)

        def is_input_of(wire: str, gate: str) -> bool:
            return any(
                wire in (a, b) and g == gate
                for a, g, b in gates.values()
            )

        # NOTE Part 2 reveals that the system of wires is an adder; it
        # is in fact a ripple-carry adder. We must detect any gates that
        # do not follow the exact structure the puzzle is looking for
        # (which can be gleamed by staring at the input long enough).
        # REVIEW This is more robust than my initial solution, but not
        # infallible; I found two ways of restoring my own input which
        # validate according to this function. How do I improve this?
        def validate_gate(a: str, gate: str, b: str, c: str) -> bool:
            """
            Validate that a gate fits a ripple-carry adder structure.

            Bit 0 (special case):
            - x00 XOR y00 -> z00
            - x00 AND y00 -> carry_out

            Bit N (general case, N >= 1):
            - xN XOR yN -> temp1
            - xN AND yN -> temp2
            - temp1 XOR carry_in -> zN
            - temp1 AND carry_in -> temp3
            - temp2 OR temp3 -> carry_out

            Note that the very last `carry_out` wire is also the most
            significant output bit of the adder.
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

        # Which gates' output wires are invalid according to the adder's
        # expected structure?
        bad_wires = [
            c
            for c, (a, gate, b) in gates.items()
            if not validate_gate(a, gate, b, c)
        ]
        return z_value, ",".join(sorted(bad_wires))
