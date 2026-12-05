# https://adventofcode.com/2026/day/5

from collections.abc import Callable
from collections import deque

from ...base import TextSolution, answer


type Button = Callable[[int], int]
# NOTE The microwave ignores presses that produce more than 4 digits
MAX_VALUE = 9999


def parse_buttons(text: str) -> list[Button]:
    # Brackets are around each label, so strip them first
    return [create_button(label[1:-1]) for label in text.split()]


def create_button(label: str) -> Button:
    """
    Return a function that simulates pressing the button with the
    provided label.
    """
    match label:
        # [oct]: convert to octal
        case "oct":
            return lambda value: int(oct(value).removeprefix("0o"))
        # [bksp]: backspace
        case "bksp":
            return lambda value: value // 10
        # [*A]: multiply by A
        case st if st.startswith("*"):
            a = int(st.removeprefix("*"))
            return lambda value: value * a
        # [/A]: divide by A
        case st if st.startswith("/"):
            a = int(st.removeprefix("/"))
            return lambda value: value // a
        # [A->B]: replace A with B
        case st if "->" in st:
            a_str, b_str = st.split("->")
            return lambda value: int(str(value).replace(a_str, b_str))
        # [A]: append A
        case st if st.isdigit():
            a = int(st)
            return lambda value: 10 * value + a
        # Any other label
        case _:
            raise ValueError(f"invalid button label: {label}")


class Solution(TextSolution):
    """
    Solution for Advent of Code 2026 Day 5.
    """
    _year = 2026
    _day = 5

    @answer((19096, 40829482))
    def solve(self) -> tuple[int, int]:
        buttons = parse_buttons(self.input)

        # 0 is reachable with zero presses
        reachable: dict[int, int] = {0: 0}  # value: num_presses
        unseen = deque(reachable.items())
        while unseen:
            value, num_presses = unseen.popleft()

            for button in buttons:
                # Do nothing for resulting values that are too large
                if (result := button(value)) > MAX_VALUE:
                    continue
                # If this resulting value is new, mark it as reachable
                # in one more press and not yet seen
                if result not in reachable:
                    reachable[result] = num_presses + 1
                    unseen.append((result, num_presses + 1))

        reachable_in_up_to_3 = (
            value
            for value, num_presses in reachable.items()
            if num_presses <= 3
        )
        return sum(reachable_in_up_to_3), sum(reachable)
