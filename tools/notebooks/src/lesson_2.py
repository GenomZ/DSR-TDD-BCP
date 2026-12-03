"""Lesson 2 · Test driven development, as a notebook. Build: python tools/notebooks/nb.py. Checks: tools/steps.py.

Named cells are what the check reads: "calculator_2_3.py" is the calculator of step 2.3, "test_2_3.py" its tests.
The first line of each of them (# Step 2.3: ...) is how the check finds the cell in the notebook: keep it unique.
see(when="red") is TDD's red moment: the tests written, the code not yet (tools/notebooks/run.py runs it).
"""

from nb import code, exercise, md, see

LESSON = "l02_tdd"
NAME = "lesson_2"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import start, check
start("lesson_2")
'''

CELLS = [
    md("""
    # Lesson 2 · Test driven development (TDD)

    **About 60 minutes.** In lesson 1 the code was there and you tested it. Now you turn it around:
    **first the test, then the code.** Step by step you build the whole calculator.

    TDD is a cycle of three small moves:

    | Move | What you do | The test is |
    |---|---|---|
    | 1. **Red** | write a test for something the code cannot do yet, and run it | red |
    | 2. **Green** | write just enough code | green |
    | 3. **Refactor** | tidy up the code, nothing new | stays green |

    Then you start again with the next small thing.

    **How this notebook works:** as in lesson 1. Every step has two cells: the **calculator** first, its **tests**
    (`%%ipytest`) below it. After you change the calculator, run both cells again: **Shift+Enter, Shift+Enter**.
    Then run the check. Stuck for 10 minutes? The answers are in
    [lesson_2_solution.ipynb](../../solutions/l02_tdd/lesson_2_solution.ipynb).

    ## Start

    Run this cell first.
    """),
    code(SETUP),
    see("""
    Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.
    """, when="both"),

    # -------------------------------------------------------------------------------------------------- step 2.1
    md("""
    ## Step 2.1 · Red, green: add

    **Why.** You must see the test red first. A test that was never red may not test anything.

    The tests cell is complete. The calculator cell is not.

    **1. Red.** Run the two cells.
    """),
    exercise('''
    # Step 2.1: the calculator. Write the code that turns the test green.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return «None⇒a + b»     # YOUR CODE: replace None
    ''', name="calculator_2_1.py"),
    code('''
    %%ipytest
    # Step 2.1: the test comes first. It is complete: do not change it.

    def test_add():
        calc = Calculator()
        assert calc.add(2, 3) == 5
    ''', name="test_2_1.py"),
    see("""
    lesson_2.py::test_add FAILED                                                                 [100%]
    ...
    E       assert None == 5
    ...
    """, when="student"),
    md("""
    `None` is Python's word for *nothing*. The method gives nothing back yet.

    **2. Green.** Your turn, in the calculator cell above.

    | The line now | Make it |
    |---|---|
    | `return None` | `return a + b` |

    Run both cells again.
    """),
    see("""
    lesson_2.py::test_add PASSED                                                                 [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("2.1")'),

    # -------------------------------------------------------------------------------------------------- step 2.2
    md("""
    ## Step 2.2 · Red, green: subtract

    The same cycle once more, now with two tests.

    **1. Red.** Run the two cells. Both tests are red.
    """),
    exercise('''
    # Step 2.2: the calculator. Write the code that turns both tests green.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return «None⇒a - b»     # YOUR CODE: replace None
    ''', name="calculator_2_2.py"),
    code('''
    %%ipytest
    # Step 2.2: the tests are complete: do not change them.

    def test_subtract():
        calc = Calculator()
        assert calc.subtract(10, 5) == 5


    def test_subtract_below_zero():
        calc = Calculator()
        assert calc.subtract(5, 10) == -5
    ''', name="test_2_2.py"),
    see("""
    lesson_2.py::test_subtract FAILED                                                            [ 50%]
    lesson_2.py::test_subtract_below_zero FAILED                                                 [100%]
    """, when="student"),
    md("""
    **2. Green.** Your turn, in the calculator cell.

    | The line now | Make it |
    |---|---|
    | `return None` in `subtract` | `return a - b` |

    Run both cells again.
    """),
    see("""
    lesson_2.py::test_subtract PASSED                                                            [ 50%]
    lesson_2.py::test_subtract_below_zero PASSED                                                 [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("2.2")'),

    # -------------------------------------------------------------------------------------------------- step 2.3
    md("""
    ## Step 2.3 · One test is not enough

    **Why.** Somebody was lazy. Look at `multiply` in the calculator cell below: it always gives 6. The first test
    asks for 2 times 3, so it is green!
    """),
    exercise('''
    # Step 2.3: the calculator. Somebody cheated in multiply.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def multiply(self, a, b):
            """Return the product of a and b."""
            return «6⇒a * b»        # YOUR CODE: replace 6
    ''', name="calculator_2_3.py"),
    md("""
    **1. Red.** Your turn, in the tests cell: a second test with other numbers. One blank.

    | Test | What you expect |
    |---|---|
    | `test_multiply_other_numbers` | 3 times 7, so `21` |

    Run the two cells. The cheat is caught:
    """),
    exercise('''
    %%ipytest
    # Step 2.3: your tests. One test is not enough.

    def test_multiply():                      # given
        calc = Calculator()
        assert calc.multiply(2, 3) == 6


    def test_multiply_other_numbers():
        calc = Calculator()
        assert calc.multiply(3, 7) == «21»    # YOUR CODE: what is 3 times 7 ?
    ''', name="test_2_3.py"),
    see("""
    lesson_2.py::test_multiply PASSED                                                            [ 50%]
    lesson_2.py::test_multiply_other_numbers FAILED                                              [100%]
    ...
    E       assert 6 == 21
    ...
    """, when="red"),
    md("""
    **2. Green.** Now write the real code, in the calculator cell.

    | The line now | Make it |
    |---|---|
    | `return 6` | `return a * b` |

    Run both cells again: two green ticks.
    """),
    see("""
    lesson_2.py::test_multiply PASSED                                                            [ 50%]
    lesson_2.py::test_multiply_other_numbers PASSED                                              [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("2.3")'),

    # -------------------------------------------------------------------------------------------------- step 2.4
    md("""
    ## Step 2.4 · You write the tests first

    **Why.** This is real TDD: there is nothing yet, neither test nor code. The calculator cell has a `divide` that
    gives nothing back.
    """),
    exercise('''
    # Step 2.4: the calculator. Write the code after your tests are red.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b

        def divide(self, a, b):
            """Return the division of a by b."""
            return «None⇒a / b»     # YOUR CODE: replace None
    ''', name="calculator_2_4.py"),
    md("""
    **1. Red.** Your turn, in the tests cell. Two blanks.

    | Test | What you expect |
    |---|---|
    | `test_divide` | 10 divided by 2, so `5` |
    | `test_divide_with_a_remainder` | 5 divided by 2, so `2.5` (with a dot) |

    Run the two cells **before** you write the code:
    """),
    exercise('''
    %%ipytest
    # Step 2.4: your tests. You write them first.

    def test_divide():
        calc = Calculator()
        assert calc.divide(10, 2) == «5»      # YOUR CODE: what is 10 divided by 2 ?


    def test_divide_with_a_remainder():
        calc = Calculator()
        assert calc.divide(5, 2) == «2.5»     # YOUR CODE: what is 5 divided by 2 ?
    ''', name="test_2_4.py"),
    see("""
    lesson_2.py::test_divide FAILED                                                              [ 50%]
    lesson_2.py::test_divide_with_a_remainder FAILED                                             [100%]
    ...
    E       assert None == 5
    ...
    """, when="red"),
    md("""
    `None` again: red for the right reason. The code is missing.

    **2. Green.** In the calculator cell:

    | The line now | Make it |
    |---|---|
    | `return None` in `divide` | `return a / b` (one slash) |

    Run both cells again: two green ticks.

    **Check:**
    """),
    code('check("2.4")'),

    # -------------------------------------------------------------------------------------------------- step 2.5
    md("""
    ## Step 2.5 · Expect an error

    **Why.** Nobody can divide by zero. A good calculator says so clearly. In Python, code complains by **raising an
    error**, and a test can expect one:

    ```python
    with pytest.raises(NameOfTheError):
        do_something_forbidden()
    ```

    This test is green **if** the error comes, and red if it does not.

    | Error | When |
    |---|---|
    | `ZeroDivisionError` | what Python raises by itself |
    | `ValueError` | what **we** want: *this value is not allowed* |

    In the calculator cell, `divide` already has a line that raises our error, but its condition is never true:
    """),
    exercise('''
    # Step 2.5: the calculator. Refuse to divide by zero.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b

        def divide(self, a, b):
            """Return the division of a by b.

            Raises:
                ValueError: If b is zero.
            """
            if «False⇒b == 0»:                        # YOUR CODE: replace False
                raise ValueError("Cannot divide by zero")
            return a / b
    ''', name="calculator_2_5.py"),
    md("""
    **1. Red.** Your turn, in the tests cell. One blank: `ValueError`. Run the two cells.
    """),
    exercise('''
    %%ipytest
    # Step 2.5: your tests. Test that an error is raised.
    import pytest


    def test_divide():                        # given
        calc = Calculator()
        assert calc.divide(10, 2) == 5


    def test_divide_by_zero():
        calc = Calculator()
        with pytest.raises(«ValueError»):     # YOUR CODE: the name of the error from the table
            calc.divide(10, 0)
    ''', name="test_2_5.py"),
    see("""
    lesson_2.py::test_divide PASSED                                                              [ 50%]
    lesson_2.py::test_divide_by_zero FAILED                                                      [100%]
    ...
    E       ZeroDivisionError: division by zero
    ...
    """, when="red"),
    md("""
    An error came, but the wrong one.

    **2. Green.** In the calculator cell:

    | The line now | Make it |
    |---|---|
    | `if False:` | `if b == 0:` (two equal signs) |

    Run both cells again: two green ticks.

    **Check:**
    """),
    code('check("2.5")'),

    # -------------------------------------------------------------------------------------------------- step 2.6
    md("""
    ## Step 2.6 · Refactor

    **Why.** The third move of the cycle. **Refactor** means: make the code nicer **without changing what it does**.
    The tests watch over you.

    Run the two cells: three green ticks. The code works. But it needs four lines to subtract two numbers.
    """),
    exercise('''
    # Step 2.6: the calculator. This code works, but it is ugly. Tidy it up.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            «result = a
            minus_b = -1 * b
            result = result + minus_b
            return result⇒return a - b»
    ''', name="calculator_2_6.py"),
    code('''
    %%ipytest
    # Step 2.6: these tests stay green the whole time. Do not change them.

    def test_subtract():
        calc = Calculator()
        assert calc.subtract(10, 5) == 5


    def test_subtract_below_zero():
        calc = Calculator()
        assert calc.subtract(5, 10) == -5


    def test_subtract_negative_numbers():
        calc = Calculator()
        assert calc.subtract(-1, 1) == -2
    ''', name="test_2_6.py"),
    md("""
    **Your turn.** In the calculator cell, delete these four lines:

    ```python
            result = a
            minus_b = -1 * b
            result = result + minus_b
            return result
    ```

    Write this one instead (keep the 8 spaces in front):

    ```python
            return a - b
    ```

    Run both cells again: **still** three green ticks. You changed the code and you know that nothing broke.
    """),
    see("""
    lesson_2.py::test_subtract PASSED                                                            [ 33%]
    lesson_2.py::test_subtract_below_zero PASSED                                                 [ 66%]
    lesson_2.py::test_subtract_negative_numbers PASSED                                           [100%]
    """, when="both"),
    md("""
    **Try it.** Write `return b - a` instead, run both cells, see red. Change it back.

    **Check:**
    """),
    code('check("2.6")'),

    # -------------------------------------------------------------------------------------------------- step 2.7
    md("""
    ## Step 2.7 · The whole cycle

    **Why.** Now red and green without help in between. The calculator learns `power`: 2 to the power of 3 is
    2 * 2 * 2.

    | Move | Cell | Type |
    |---|---|---|
    | 1. Red | tests, `test_power` | `8` |
    | | tests, `test_power_of_zero` | `1` (any number to the power of 0 is 1) |
    | | run the two cells: two red crosses | |
    | 2. Green | calculator, `power` | `a ** b` instead of `None` |
    | | run the two cells again: two green ticks | |
    """),
    exercise('''
    # Step 2.7: the calculator. ... then this method.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b

        def divide(self, a, b):
            """Return the division of a by b.

            Raises:
                ValueError: If b is zero.
            """
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b

        def power(self, a, b):
            """Return a to the power of b."""
            return «None⇒a ** b»    # YOUR CODE: replace None (in Python, to the power of is **)
    ''', name="calculator_2_7.py"),
    exercise('''
    %%ipytest
    # Step 2.7: your tests. The whole cycle, on your own. First these two tests...

    def test_power():
        calc = Calculator()
        assert calc.power(2, 3) == «8»        # YOUR CODE: what is 2 * 2 * 2 ?


    def test_power_of_zero():
        calc = Calculator()
        assert calc.power(5, 0) == «1»        # YOUR CODE: any number to the power of 0 is ...
    ''', name="test_2_7.py"),
    see("""
    lesson_2.py::test_power FAILED                                                               [ 50%]
    lesson_2.py::test_power_of_zero FAILED                                                       [100%]
    """, when="red"),
    md("""
    **Check:**
    """),
    code('check("2.7")'),
    see("""
    Step 2.7: The whole cycle
      [PASS] test_power is green
      [PASS] test_power_of_zero is green
      [PASS] it also works for other numbers
      [PASS] your test notices when power only multiplies
      [PASS] your test notices when power of zero gives 0
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- step 2.8
    md("""
    ## Step 2.8 · Make it yours

    Here is the finished calculator with its tests, all green. Give it one new ability of your own. There is no
    table, no check and no solution for this step. Ideas:

    * `average(a, b)`: the number in the middle
    * `percent(a, b)`: a percent of b
    * `bigger(a, b)`: the bigger of the two numbers

    The only rule is the cycle: **write the test, see it red, write the code, see it green.**
    """),
    code('''
    # Step 2.8: the calculator. Your own method goes at the end of this class.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b

        def divide(self, a, b):
            """Return the division of a by b.

            Raises:
                ValueError: If b is zero.
            """
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
    '''),
    code('''
    %%ipytest
    # Step 2.8: your tests. Your own test goes at the end of this cell. Write it first!
    import pytest


    def test_add():
        calc = Calculator()
        assert calc.add(2, 3) == 5


    def test_subtract():
        calc = Calculator()
        assert calc.subtract(10, 5) == 5


    def test_multiply():
        calc = Calculator()
        assert calc.multiply(3, 7) == 21


    def test_divide():
        calc = Calculator()
        assert calc.divide(10, 2) == 5


    def test_divide_by_zero():
        calc = Calculator()
        with pytest.raises(ValueError):
            calc.divide(10, 0)
    '''),
    see("""
    ...
    ============================== 5 passed in 0.02s ==============================
    """, when="both"),
    md("""
    ## The cycle on one line

    > Red: a test that fails. Green: just enough code. Refactor: tidy up. Again.

    | Good about TDD | Hard about TDD |
    |---|---|
    | you always know whether it works | you must know what you want before you start |
    | every line of code has a test | tests that are too strict get in the way of changes |
    | you dare to tidy up | many tests need tidying too |

    Next: lesson 3, TDD with a test list: you write whole tests, starting from empty ones.
    """),
]
