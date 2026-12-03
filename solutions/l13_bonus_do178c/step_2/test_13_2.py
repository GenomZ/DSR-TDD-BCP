"""Step 13.2: one requirement has no test."""

import pytest

from calculator_13_2 import Calculator
from requirements_13_2 import REQUIREMENTS


def test_divide():
    calc = Calculator()
    assert calc.divide(10, 2) == 5


def test_divide_negative_number():
    calc = Calculator()
    assert calc.divide(-6, 3) == -2


def test_divide_by_zero():
    calc = Calculator()
    with pytest.raises(ValueError):     # YOUR CODE: the error from the requirement
        calc.divide(10, 0)


def trace():
    """The name of a test, and the requirement it proves."""
    return {
        "test_divide": "REQ-1",
        "test_divide_negative_number": "REQ-2",
        "test_divide_by_zero": "REQ-3",             # YOUR CODE: replace None
    }


def test_every_requirement_has_a_test():  # given: compares the trace with the list of requirements
    missing = [req for req in REQUIREMENTS if req not in trace().values()]
    assert missing == []
