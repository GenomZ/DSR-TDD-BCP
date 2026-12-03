"""Step 10.1: your first Allure report. Nothing to fill in: run these tests with --alluredir (see the guide).

Two tests have Allure decorators, two have none. Compare them in the report. Lesson 11 explains the decorators.
"""

import allure
import pytest
from calculator_10_1 import Calculator


@allure.feature("Adding")
@allure.title("2 and 3 is 5")
def test_add():
    assert Calculator().add(2, 3) == 5


def test_subtract():
    assert Calculator().subtract(10, 5) == 5


@allure.feature("Dividing")
@allure.title("Dividing by zero is refused")
def test_divide_by_zero():
    with pytest.raises(ValueError):
        Calculator().divide(1, 0)


def test_multiply():
    assert Calculator().multiply(3, 7) == 21
