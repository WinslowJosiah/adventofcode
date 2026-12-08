# https://adventofcode.com/2026/day/7

from dataclasses import dataclass
from fractions import Fraction
from typing import Self

from ...base import StrSplitSolution, answer


type FractionPoint = tuple[Fraction, Fraction]


def parse_point(text: str) -> FractionPoint:
    x, y = map(Fraction, text.split(","))
    return (x, y)


def format_point(point: FractionPoint) -> str:
    if not all(dim.is_integer() for dim in point):
        raise ValueError(f"non-integer coordinates: {point}")
    return ",".join(map(str, point))


@dataclass
class Equation:
    """
    This class represents a linear equation involving 2D points.

    `terms` maps variable names to their coefficients, so the equation
    is `sum(variable * coefficient) = const`. Terms with a coefficient
    of zero are not stored.
    """
    terms: dict[str, Fraction]
    const: FractionPoint

    def __post_init__(self):
        # Only store terms with nonzero coefficients
        self.terms = {
            name: coeff
            for name, coeff in self.terms.items()
            if coeff != 0
        }

    def scaled(self, factor: Fraction) -> Equation:
        """
        Return another version of this equation scaled up by `factor`.
        """
        return Equation(
            terms={name: coeff * factor for name, coeff in self.terms.items()},
            const=(self.const[0] * factor, self.const[1] * factor),
        )

    def __isub__(self, other: Equation) -> Self:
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

    def __itruediv__(self, value: Fraction) -> Self:
        for name, coeff in self.terms.items():
            self.terms[name] = coeff / value
        self.const = (
            self.const[0] / value,
            self.const[1] / value,
        )
        return self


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


class Solution(StrSplitSolution):
    """
    Solution for Advent of Code 2026 Day 7.
    """
    _year = 2026
    _day = 7

    @answer(("11342,15364","11005,11361"))
    def solve(self) -> tuple[str, str]:
        # NOTE If we represent the instructions as a system of linear
        # equations, where the variables are the locations, we can use
        # Gauss-Jordan elimination to solve for the coordinates of the
        # locations. (This is necessary to find the X!)
        equations = [parse_line(line) for line in self.input]

        for pivot_eq in equations:
            # If this equation has no nonzero terms, skip it
            if not pivot_eq.terms:
                continue
            # Choose a nonzero term as the "pivot"; we will solve for it
            # NOTE In the context of matrices, selecting a pivot from
            # each row is usually done from left to right, though the
            # order doesn't matter for correctness here.
            pivot = next(iter(pivot_eq.terms))

            # Scale this equation so the pivot's coefficient is 1
            pivot_eq /= pivot_eq.terms[pivot]
            # Eliminate the pivot from all other equations by
            # subtracting a scaled copy of this equation
            for other_eq in equations:
                if other_eq is not pivot_eq and pivot in other_eq.terms:
                    other_eq -= pivot_eq.scaled(other_eq.terms[pivot])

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
        self.debug(solved, pretty=True)

        shovel = solved["SHOVEL"]
        x = solved["X"]
        return format_point(shovel), format_point(x)
