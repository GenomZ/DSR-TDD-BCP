"""Lesson 5 · Advanced testing: the tools of pytest, fakes, files and unittest, as a notebook.
Build: python tools/notebooks/nb.py. Checks: tools/steps.py (runner="pytest": the check writes the cells as files and
runs pytest on them, because fixtures such as calc, tmp_path and monkeypatch only exist while pytest runs).

Every step has a small calculator cell ("calculator_5_3.py", given: only what the step needs) and a tests cell
("test_5_3.py") with one or two blanks. The first line of each (# Step 5.3: ...) is how the check finds the cell.
"""

from nb import code, exercise, md, see

LESSON = "l05_advanced"
NAME = "lesson_5"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import start, check
start("lesson_5")
'''

FIXTURE = '''

    @pytest.fixture
    def calc():
        """A new calculator for every test that asks for calc."""
        return Calculator()
'''                                     # indented like the cells it is pasted into (they are dedented as a whole)

CELLS = [
    md("""
    # Lesson 5 · Advanced testing

    **About 55 minutes.** You need lessons 1 to 3. So far your tools were `assert` and `pytest.raises`. Real code
    needs a few more: it prints, it asks the internet, it writes files, it computes with numbers that have a dot.
    Every step below is one tool, with one or two blanks.

    | Step | Tool | For |
    |---|---|---|
    | 5.1 | `@pytest.fixture` | the same preparation in many tests |
    | 5.2 | `pytest.approx` | numbers with a dot |
    | 5.3 | `pytest.raises(..., match=...)` | the right error with the right message |
    | 5.4 | `capsys` | what the code prints |
    | 5.5 | `monkeypatch` | a fake instead of the internet |
    | 5.6 | `Mock` | a fake that remembers how it was called |
    | 5.7 | `tmp_path` | files, without a mess |
    | 5.8 | `unittest` | the other way to write tests, built into Python |

    **How this notebook works:** as in lessons 1 to 3. Each step has a calculator cell (only what the step needs;
    you do not change it) and a tests cell with the blanks. Run both, then the check. Stuck for 10 minutes? The
    answers are in [lesson_5_solution.ipynb](../../solutions/l05_advanced/lesson_5_solution.ipynb).

    ## Start

    Run this cell first.
    """),
    code(SETUP),
    see("""
    Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.
    """, when="both"),

    # -------------------------------------------------------------------------------------------------- step 5.1
    md("""
    ## Step 5.1 · Fixtures: a new calculator for every test

    **Why.** Every test so far began with `calc = Calculator()`. A **fixture** does that once, for all tests:

    | Python | Means |
    |---|---|
    | `@pytest.fixture` above `def calc():` | `calc` is a fixture: pytest calls it, the test gets what it returns |
    | `def test_memory_add(calc):` | this test asks for the fixture by its name |

    pytest calls the fixture again for **every** test: each test gets its own new calculator. What one test puts into
    the memory cannot leak into the next one. (`@` is a decorator: lesson 9 explains it, here you only use it.)

    Run the calculator cell.
    """),
    code('''
    # Step 5.1: the calculator of lesson 3, with its memory. Nothing to do here.
    class Calculator:
        """A calculator with a memory."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = self.memory + number

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory
    ''', name="calculator_5_1.py"),
    md("""
    **Your turn**, in the tests cell. Two blanks:

    | Blank | Type |
    |---|---|
    | in the brackets of `test_memory_starts_at_zero` | `calc`: ask for the fixture, like `test_memory_add` does |
    | after `==` | `0`: what is in the memory of a new calculator |
    """),
    exercise('''
    %%ipytest
    # Step 5.1: your tests. A fixture makes a new calculator for every test.
    import pytest
    ''' + FIXTURE + '''

    def test_memory_add(calc):                      # pytest sees the name calc and calls the fixture
        calc.memory_add(5)
        assert calc.memory_recall() == 5


    def test_memory_starts_at_zero(«calc»):         # YOUR CODE: ask for the fixture by its name
        assert calc.memory_recall() == «0»          # YOUR CODE: what is in the memory of a new calculator?
    ''', name="test_5_1.py"),
    see("""
    lesson_5.py::test_memory_add PASSED                                                          [ 50%]
    lesson_5.py::test_memory_starts_at_zero ERROR                                                [100%]
    ...
    E       fixture '____' not found
    ...
    """, when="student"),
    md("""
    **ERROR**, not FAILED: pytest could not even start the test, because there is no fixture called `____`. Fill in
    the blanks, run the cell again.
    """),
    see("""
    lesson_5.py::test_memory_add PASSED                                                          [ 50%]
    lesson_5.py::test_memory_starts_at_zero PASSED                                               [100%]
    """),
    md("""
    The first test put 5 into the memory, and the second one still sees 0: it got a calculator of its own.

    In a project with many test files, fixtures live in a file called `conftest.py`: pytest gives them to every test
    file in that folder, without an import. In a notebook a fixture works in the cell that defines it.

    **Check:**
    """),
    code('check("5.1")'),

    # -------------------------------------------------------------------------------------------------- step 5.2
    md("""
    ## Step 5.2 · Numbers with a dot: pytest.approx

    **Why.** Computers store numbers with a dot in binary, and most of them are not exact there. Run this cell:
    """),
    code('''
    print(0.1 + 0.2)
    print(0.1 + 0.2 == 0.3)
    '''),
    see("""
    0.30000000000000004
    False
    """, when="both"),
    md("""
    So `assert calc.add(0.1, 0.2) == 0.3` is red on a correct calculator. `pytest.approx` means *nearly*:

    | Python | Means |
    |---|---|
    | `== pytest.approx(0.3)` | equal to 0.3, up to a millionth of it |
    | `== pytest.approx(0.333, rel=0.01)` | within 1% of 0.333 (`rel`: relative, 0.01 is 1%) |

    You will need `rel=` in lesson 6: the water meter may be off by 10%.

    **Your turn**, in the tests cell. Two blanks:

    | Blank | Type |
    |---|---|
    | in `pytest.approx(____)` of `test_add_tenths` | `0.3` |
    | after `rel=` | `0.01` |
    """),
    code('''
    # Step 5.2: the calculator. Nothing to do here.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def divide(self, a, b):
            """Return the division of a by b."""
            return a / b
    ''', name="calculator_5_2.py"),
    exercise('''
    %%ipytest
    # Step 5.2: your tests. Numbers with a dot are compared with pytest.approx.
    import pytest
    ''' + FIXTURE + '''

    def test_add_tenths(calc):
        assert calc.add(0.1, 0.2) == pytest.approx(«0.3»)              # YOUR CODE: the number you expect


    def test_divide_by_three(calc):
        assert calc.divide(1, 3) == pytest.approx(0.333, rel=«0.01»)   # YOUR CODE: 1% is 0.01
    ''', name="test_5_2.py"),
    see("""
    lesson_5.py::test_add_tenths PASSED                                                          [ 50%]
    lesson_5.py::test_divide_by_three PASSED                                                     [100%]
    """),
    md("""
    **Try it.** Replace `pytest.approx(0.3)` with `0.3` and run: `assert 0.30000000000000004 == 0.3`. Change it back.

    **Check:**
    """),
    code('check("5.2")'),

    # -------------------------------------------------------------------------------------------------- step 5.3
    md("""
    ## Step 5.3 · The right error, with the right message

    **Why.** `pytest.raises(ValueError)` is green for **any** `ValueError`, also for one with a message nobody
    understands. `match=` checks the message too:

    ```python
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calc.divide(10, 0)
    ```

    **Your turn**, in the tests cell. One blank: the message, in quotes: `"Cannot divide by zero"`.
    """),
    code('''
    # Step 5.3: the calculator. Nothing to do here.
    class Calculator:
        """A simple calculator class."""

        def divide(self, a, b):
            """Return the division of a by b.

            Raises:
                ValueError: If b is zero.
            """
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
    ''', name="calculator_5_3.py"),
    exercise('''
    %%ipytest
    # Step 5.3: your tests. The error and its message.
    import pytest
    ''' + FIXTURE + '''

    def test_divide_by_zero(calc):
        with pytest.raises(ValueError, match=«"Cannot divide by zero"»):    # YOUR CODE: the message, in quotes
            calc.divide(10, 0)
    ''', name="test_5_3.py"),
    see("""
    lesson_5.py::test_divide_by_zero PASSED                                                      [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("5.3")'),

    # -------------------------------------------------------------------------------------------------- step 5.4
    md("""
    ## Step 5.4 · Test what is printed: capsys

    **Why.** `show` prints a result the way the screen of the calculator shows it. It returns nothing, so there is
    nothing to compare. The fixture `capsys` (capture system output) catches everything that is printed during the
    test:

    | Python | Means |
    |---|---|
    | `def test_show(calc, capsys):` | the test asks for two fixtures: yours, and one that comes with pytest |
    | `capsys.readouterr().out` | everything printed so far, as one text |

    `print` ends every line with a line break, written `\\n` in Python.

    **Your turn**, in the tests cell. One blank: `"= 5\\n"` (with the quotes).
    """),
    code('''
    # Step 5.4: the calculator. Nothing to do here.
    class Calculator:
        """A simple calculator class."""

        def show(self, number):
            """Print a result the way the screen of the calculator shows it."""
            print(f"= {number}")
    ''', name="calculator_5_4.py"),
    exercise('''
    %%ipytest
    # Step 5.4: your tests. What does show print?
    import pytest
    ''' + FIXTURE + '''

    def test_show(calc, capsys):                    # capsys: pytest catches everything that is printed
        calc.show(5)
        printed = capsys.readouterr().out           # the printed text
        assert printed == «"= 5\\n"»                # YOUR CODE: "= 5\\n" (\\n: print ends the line)
    ''', name="test_5_4.py"),
    see("""
    lesson_5.py::test_show PASSED                                                                [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("5.4")'),

    # -------------------------------------------------------------------------------------------------- step 5.5
    md("""
    ## Step 5.5 · A fake instead of the internet: monkeypatch

    **Why.** `convert` changes money into another currency. It asks a bank on the internet for today's rate, through
    the method `rate`. A test must not depend on that: the rate changes every day, and the internet may be down.
    Here the bank cannot be reached at all: `rate` raises `ConnectionError`.

    The fixture `monkeypatch` swaps a part of the code for a **fake**, for one test only:

    | Python | Means |
    |---|---|
    | `def fake_rate(currency): return 4` | a fake rate: always 4, no bank needed |
    | `monkeypatch.setattr(calc, "rate", fake_rate)` | in this test, `calc.rate` is the fake. After the test it is the real one again |

    **Your turn**, in the tests cell. Two blanks:

    | Blank | Type |
    |---|---|
    | the name of the method to replace | `"rate"` (with the quotes) |
    | what 10 euro are at a rate of 4 | `40` |
    """),
    code('''
    # Step 5.5: the calculator. Nothing to do here.
    class Calculator:
        """A calculator that converts money."""

        def rate(self, currency):
            """Today's exchange rate of the currency: asks a bank on the internet."""
            raise ConnectionError("cannot reach the bank")          # like a classroom without internet

        def convert(self, amount, currency):
            """The amount in the other currency."""
            return amount * self.rate(currency)
    ''', name="calculator_5_5.py"),
    exercise('''
    %%ipytest
    # Step 5.5: your tests. A fake rate instead of the bank.
    import pytest
    ''' + FIXTURE + '''

    def test_convert(calc, monkeypatch):
        def fake_rate(currency):                    # a fake rate: always 4, no bank needed
            return 4

        monkeypatch.setattr(calc, «"rate"», fake_rate)     # YOUR CODE: the method to replace, in quotes
        assert calc.convert(10, "EUR") == «40»             # YOUR CODE: 10 times the fake rate
    ''', name="test_5_5.py"),
    see("""
    lesson_5.py::test_convert PASSED                                                             [100%]
    """),
    md("""
    **Try it.** Put a `#` in front of the `monkeypatch` line and run: `ConnectionError: cannot reach the bank`.
    That is what the test would do without the fake, on every computer without internet. Remove the `#` again.

    **Check:**
    """),
    code('check("5.5")'),

    # -------------------------------------------------------------------------------------------------- step 5.6
    md("""
    ## Step 5.6 · A fake that remembers: Mock

    **Why.** Sometimes the question is not *what comes out*, but *did the code ask the right thing?* Does `convert`
    ask the bank for the currency it was given? A `Mock` is a fake that notes every call:

    | Python | Means |
    |---|---|
    | `Mock(return_value=4)` | a fake that gives 4, whatever it is asked |
    | `calc.rate = Mock(return_value=4)` | the calculator of this test uses the fake |
    | `calc.rate.assert_called_once_with("EUR")` | red unless `rate` was called exactly once, with `"EUR"` |

    **Your turn**, in the tests cell. One blank: the currency that `convert` must ask for, `"EUR"`.
    """),
    code('''
    # Step 5.6: the calculator. Nothing to do here.
    class Calculator:
        """A calculator that converts money."""

        def rate(self, currency):
            """Today's exchange rate of the currency: asks a bank on the internet."""
            raise ConnectionError("cannot reach the bank")          # like a classroom without internet

        def convert(self, amount, currency):
            """The amount in the other currency."""
            return amount * self.rate(currency)
    ''', name="calculator_5_6.py"),
    exercise('''
    %%ipytest
    # Step 5.6: your tests. Did convert ask for the right currency?
    from unittest.mock import Mock

    import pytest
    ''' + FIXTURE + '''

    def test_convert_asks_for_the_currency(calc):
        calc.rate = Mock(return_value=4)            # a fake that notes how it was called
        calc.convert(10, "EUR")
        calc.rate.assert_called_once_with(«"EUR"»)  # YOUR CODE: the currency convert must ask for
    ''', name="test_5_6.py"),
    see("""
    lesson_5.py::test_convert_asks_for_the_currency PASSED                                       [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("5.6")'),

    # -------------------------------------------------------------------------------------------------- step 5.7
    md("""
    ## Step 5.7 · Files, without a mess: tmp_path

    **Why.** `save_memory` writes the memory into a text file. A test that writes into your project folder leaves
    files behind, and two tests may write the same file. The fixture `tmp_path` is a new, empty folder for every
    test, somewhere pytest cleans up:

    | Python | Means |
    |---|---|
    | `def test_save_memory(calc, tmp_path):` | the test asks for its own empty folder |
    | `path = tmp_path / "memory.txt"` | a file in that folder (it does not exist yet) |
    | `path.read_text()` | what the file holds, as a text |

    **Your turn**, in the tests cell. One blank: what the file must hold after M+ 42, as a text: `"42"`.
    """),
    code('''
    # Step 5.7: the calculator. Nothing to do here.
    class Calculator:
        """A calculator with a memory that it can save into a file."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = self.memory + number

        def save_memory(self, path):
            """Write the memory into a text file."""
            path.write_text(str(self.memory))
    ''', name="calculator_5_7.py"),
    exercise('''
    %%ipytest
    # Step 5.7: your tests. The memory in a file.
    import pytest
    ''' + FIXTURE + '''

    def test_save_memory(calc, tmp_path):           # tmp_path: a new, empty folder for this test only
        path = tmp_path / "memory.txt"
        calc.memory_add(42)
        calc.save_memory(path)
        assert path.read_text() == «"42"»           # YOUR CODE: what the file must hold, as a text
    ''', name="test_5_7.py"),
    see("""
    lesson_5.py::test_save_memory PASSED                                                         [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("5.7")'),

    # -------------------------------------------------------------------------------------------------- step 5.8
    md("""
    ## Step 5.8 · unittest: the other way to write tests

    **Why.** Python comes with its own test package, `unittest`. Many projects use it, also the reference project of
    lesson 7. pytest runs unittest tests too, so you can read both:

    | pytest | unittest |
    |---|---|
    | a function `def test_add():` | a method `def test_add(self):` in a class that inherits `unittest.TestCase` |
    | a fixture | `def setUp(self):` runs before every test |
    | `assert a == b` | `self.assertEqual(a, b)` |
    | `with pytest.raises(ValueError):` | `with self.assertRaises(ValueError):` |

    **Your turn**, in the tests cell. Two blanks:

    | Blank | Type |
    |---|---|
    | the second value of `assertEqual` in `test_subtract` | `5`: what is 10 - 5? |
    | in `assertRaises(____)` | `ValueError` |
    """),
    code('''
    # Step 5.8: the calculator. Nothing to do here.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b

        def divide(self, a, b):
            """Return the division of a by b.

            Raises:
                ValueError: If b is zero.
            """
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
    ''', name="calculator_5_8.py"),
    exercise('''
    %%ipytest
    # Step 5.8: your tests, the unittest way. pytest runs them too.
    import unittest


    class TestCalculator(unittest.TestCase):
        def setUp(self):                            # runs before every test, like a fixture
            self.calc = Calculator()

        def test_add(self):
            self.assertEqual(self.calc.add(2, 3), 5)

        def test_subtract(self):
            self.assertEqual(self.calc.subtract(10, 5), «5»)     # YOUR CODE: what is 10 - 5 ?

        def test_divide_by_zero(self):
            with self.assertRaises(«ValueError»):                # YOUR CODE: the error divide raises
                self.calc.divide(10, 0)
    ''', name="test_5_8.py"),
    see("""
    lesson_5.py::TestCalculator::test_add PASSED                                                 [ 33%]
    lesson_5.py::TestCalculator::test_divide_by_zero PASSED                                      [ 66%]
    lesson_5.py::TestCalculator::test_subtract PASSED                                            [100%]
    """),
    md("""
    unittest runs its tests in the order of their names: `test_divide_by_zero` before `test_subtract`. In a
    terminal, `python -m unittest` runs them without pytest.

    **Check:**
    """),
    code('check("5.8")'),

    # -------------------------------------------------------------------------------------------------- choose
    md("""
    ## Choose what runs

    No blanks and no check. When there are hundreds of tests, you often want only some of them. `%%ipytest` takes
    the same options as `pytest` in a terminal:

    | Option | Runs |
    |---|---|
    | `-k divide` | only tests with `divide` in their name (`-k "not divide"`: all others) |
    | `-x` | stops at the first red test |
    | `--lf` | in a terminal: only the tests that were red last time (*last failed*) |

    Run the cell, then change `-k divide` to `-x` and run it again.
    """),
    code('''
    %%ipytest -k divide
    import pytest


    class Calculator:
        """A calculator with a bug in add."""

        def add(self, a, b):
            return a - b                            # the bug

        def divide(self, a, b):
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
    ''' + FIXTURE + '''

    def test_add(calc):
        assert calc.add(2, 3) == 5


    def test_divide(calc):
        assert calc.divide(10, 2) == 5


    def test_divide_by_zero(calc):
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            calc.divide(10, 0)
    '''),
    see("""
    ...1 deselected / 2 selected
    ...
    lesson_5.py::test_divide PASSED                                                              [ 50%]
    lesson_5.py::test_divide_by_zero PASSED                                                      [100%]
    """, when="both"),
    md("""
    ## What you learned

    | Tool | For |
    |---|---|
    | `@pytest.fixture` | the same preparation for many tests, new for each one (`conftest.py` in a project) |
    | `pytest.approx(x, rel=0.01)` | numbers with a dot, with a tolerance |
    | `pytest.raises(E, match="...")` | the right error with the right message |
    | `capsys` | what was printed |
    | `monkeypatch.setattr(...)` | a fake for one test: no internet, no clock, no chance |
    | `Mock(...)`, `assert_called_once_with(...)` | a fake that remembers how it was called |
    | `tmp_path` | a clean folder for files |
    | `unittest.TestCase` | Python's own tests; pytest runs them too |
    | `-k`, `-x`, `--lf` | run only some tests |

    Next: lesson 6, the water meter. Your own tests, no blanks: a detective's case.
    """),
]
