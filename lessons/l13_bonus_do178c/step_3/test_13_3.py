"""Step 13.3: every line was run. Was everything tested?"""

from calculator_13_3 import Calculator


def test_divide():                        # the example
    calc = Calculator()
    assert calc.divide_or_zero(10, 2) == 5


def test_divide_by_zero():
    calc = Calculator()
    assert calc.divide_or_zero(10, ____) == ____    # YOUR CODE: the number from the table, the result you expect
