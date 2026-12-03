"""Step 13.1: which test proves which requirement?"""

import pytest

from calculator_13_1 import Calculator
from requirements_13_1 import REQUIREMENTS


def test_divide():
    calc = Calculator()
    assert calc.divide(10, 2) == 5


def test_divide_negative_number():
    calc = Calculator()
    assert calc.divide(-6, 3) == -2


def test_divide_by_zero():
    calc = Calculator()
    with pytest.raises(ValueError):
        calc.divide(10, 0)


def trace():
    """The name of a test, and the requirement it proves."""
    return {
        "test_divide": "REQ-1",                            # the example
        "test_divide_negative_number": "REQ-2",          # YOUR CODE: "REQ-2" or "REQ-3" (with the quotes)
        "test_divide_by_zero": "REQ-3",                  # YOUR CODE: "REQ-2" or "REQ-3" (with the quotes)
    }


def test_every_requirement_has_a_test():  # given: compares the trace with the list of requirements
    missing = [req for req in REQUIREMENTS if req not in trace().values()]
    assert missing == []
