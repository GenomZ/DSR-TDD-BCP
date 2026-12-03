"""Lesson 3 · TDD with a test list, as a notebook. Build: python tools/notebooks/nb.py. Checks: tools/steps.py.

The students write whole tests now: every step hands them an empty test function (a name and a docstring) and they
write its body. Named cells are what the check reads: "calculator_3_2.py" is the calculator of step 3.2, "test_3_2.py"
its tests. The first line of each of them (# Step 3.2: ...) is how the check finds the cell: keep it unique.
see(when="red") is TDD's red moment: the tests written, the code not yet (tools/notebooks/run.py runs it).
"""

from nb import code, exercise, md, see

LESSON = "l03_test_list"
NAME = "lesson_3"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import start, check
start("lesson_3")
'''

CELLS = [
    md("""
    # Lesson 3 · TDD with a test list

    **About 40 minutes.** You need lesson 2. There the tests were written for you, up to one number. Now you write
    **whole tests**, and you start the way real TDD starts: with a **test list**.

    > Before you write any code, write down everything the new feature must do: one empty test for each thing. Then
    > take them one by one: write the test, see it red, write the code, see it green. Tick it off, take the next.

    The new feature: the **memory buttons** of a pocket calculator.

    | Button | Method | What it does |
    |---|---|---|
    | MR | `memory_recall()` | gives what is in the memory |
    | M+ | `memory_add(number)` | adds the number to the memory |
    | M− | `memory_subtract(number)` | takes the number away from the memory |
    | MC | `memory_clear()` | sets the memory back to 0 |

    **How this notebook works:** as in lesson 2: the **calculator** cell first, its **tests** (`%%ipytest`) below it.
    After a change, run both cells again: **Shift+Enter, Shift+Enter**. Then run the check. Stuck for 10 minutes? The
    answers are in [lesson_3_solution.ipynb](../../solutions/l03_test_list/lesson_3_solution.ipynb).

    ## Start

    Run this cell first.
    """),
    code(SETUP),
    see("""
    Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.
    """, when="both"),

    # -------------------------------------------------------------------------------------------------- the list
    md("""
    ## The test list

    Here is the list, written as Python: one **empty test function** for each line. The name says what is tested,
    the docstring (the text in `\"\"\"`) gives the numbers. There is no calculator with a memory yet. Run the cell.
    """),
    code('''
    %%ipytest
    # The test list of lesson 3: what the memory buttons must do. Every test is still empty.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""


    def test_memory_add():
        """M+ 5, then MR gives 5."""


    def test_memory_add_adds_up():
        """M+ 5, M+ 3, then MR gives 8."""


    def test_memory_subtract():
        """M+ 10, M- 4, then MR gives 6."""


    def test_memory_clear():
        """M+ 7, MC, then MR gives 0."""
    '''),
    see("""
    lesson_3.py::test_memory_starts_at_zero PASSED                                               [ 20%]
    lesson_3.py::test_memory_add PASSED                                                          [ 40%]
    lesson_3.py::test_memory_add_adds_up PASSED                                                  [ 60%]
    lesson_3.py::test_memory_subtract PASSED                                                     [ 80%]
    lesson_3.py::test_memory_clear PASSED                                                        [100%]
    ...
    ============================== 5 passed in 0.01s ==============================
    """, when="both"),
    md("""
    **Five green ticks, and the calculator has no memory at all.** pytest only says red when something goes wrong,
    and in an empty test nothing happens. So an empty test is always green: it lies.

    That is why TDD has a rule: **never trust a test you have not seen red.** Below, you fill the tests of the list
    one by one, and every one of them must be red first.

    | Step | Test of the list | The code you write |
    |---|---|---|
    | 3.1 | `test_memory_starts_at_zero` | a memory that starts at 0 |
    | 3.2 | `test_memory_add` | M+, the simplest way |
    | 3.3 | `test_memory_add_adds_up` | M+, the right way |
    | 3.4 | `test_memory_subtract` | M−, a whole new method |
    | 3.5 | `test_memory_clear` | MC, on your own |
    | 3.6 | a new list: the history | a bug that a test finds |
    """),

    # -------------------------------------------------------------------------------------------------- step 3.1
    md("""
    ## Step 3.1 · The first test of the list

    **Why.** Start with the easiest test. It needs a memory, and the memory needs a place in the calculator.

    | In the calculator cell | Means |
    |---|---|
    | `def __init__(self):` | runs once for every new calculator, when you write `Calculator()` |
    | `self.memory = None` | every calculator gets its own memory; `None` means *nothing* |

    Run the calculator cell.
    """),
    exercise('''
    # Step 3.1: the calculator. Write the code after your test is red.
    class Calculator:
        """A calculator with a memory. (add, subtract ... of lesson 2 are left out, to keep the cell short.)"""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = «None⇒0»                       # YOUR CODE: replace None

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory
    ''', name="calculator_3_1.py"),
    md("""
    **1. Red.** Your turn, in the tests cell. The test is empty: write its body. Replace the line
    `# YOUR CODE: ...` with these two lines (keep the 4 spaces in front):

    | Line | Type | It is |
    |---|---|---|
    | 1 | `calc = Calculator()` | Arrange: a new calculator |
    | 2 | `assert calc.memory_recall() == 0` | Act and Assert: MR must give 0 |

    Run the cell:
    """),
    exercise('''
    %%ipytest
    # Step 3.1: your tests. The first test of the list.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""
        «# YOUR CODE: write this test: two lines (see the table)⇒calc = Calculator()
        assert calc.memory_recall() == 0»
    ''', name="test_3_1.py"),
    see("""
    lesson_3.py::test_memory_starts_at_zero FAILED                                               [100%]
    ...
    E       assert None == 0
    ...
    """, when="red"),
    md("""
    Red, and for the right reason: the memory holds nothing yet.

    **2. Green.** In the calculator cell:

    | The line now | Make it |
    |---|---|
    | `self.memory = None` | `self.memory = 0` |

    Run both cells again.
    """),
    see("""
    lesson_3.py::test_memory_starts_at_zero PASSED                                               [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("3.1")'),

    # -------------------------------------------------------------------------------------------------- step 3.2
    md("""
    ## Step 3.2 · M+: the simplest code that works

    **Why.** TDD says: write **only** enough code to turn the test green, even if it looks too simple. The next test
    shows what is still missing. That keeps the code small, and every line of it tested.

    The tests cell below has your test of step 3.1 and the next empty test of the list. Run the calculator cell first.
    """),
    exercise('''
    # Step 3.2: the calculator. Write the code after your test is red.
    class Calculator:
        """A calculator with a memory."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            «pass⇒self.memory = number»                          # YOUR CODE: replace pass

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory
    ''', name="calculator_3_2.py"),
    md("""
    **1. Red.** Your turn: write the body of `test_memory_add`. Three lines this time:

    | Line | Type |
    |---|---|
    | Arrange | `calc = Calculator()` |
    | Act | `calc.memory_add(5)` |
    | Assert | `assert calc.memory_recall() == 5` |
    """),
    exercise('''
    %%ipytest
    # Step 3.2: your tests. The list so far, and the next test.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""
        calc = Calculator()
        assert calc.memory_recall() == 0


    def test_memory_add():
        """M+ 5, then MR gives 5."""
        «# YOUR CODE: write this test: three lines (see the table)⇒calc = Calculator()
        calc.memory_add(5)
        assert calc.memory_recall() == 5»
    ''', name="test_3_2.py"),
    see("""
    lesson_3.py::test_memory_starts_at_zero PASSED                                               [ 50%]
    lesson_3.py::test_memory_add FAILED                                                          [100%]
    ...
    E       assert 0 == 5
    ...
    """, when="red"),
    md("""
    `pass` means *do nothing*, so the memory stays 0.

    **2. Green.** The simplest code that turns this test green:

    | The line now | Make it |
    |---|---|
    | `pass` in `memory_add` | `self.memory = number` |

    Yes, that is not how M+ works: it should **add** the number. Do it anyway. The next test will catch it.
    Run both cells again: two green ticks.

    **Check:**
    """),
    code('check("3.2")'),

    # -------------------------------------------------------------------------------------------------- step 3.3
    md("""
    ## Step 3.3 · M+ twice: the next test forces the real code

    **Why.** `self.memory = number` passed the test of step 3.2. Now the list asks: M+ 5 and then M+ 3. A real
    memory holds 8.

    Run the calculator cell. It is your code of step 3.2.
    """),
    exercise('''
    # Step 3.3: the calculator. Write the code after your test is red.
    class Calculator:
        """A calculator with a memory."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = «number⇒self.memory + number»            # YOUR CODE: the memory plus the number

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory
    ''', name="calculator_3_3.py"),
    md("""
    **1. Red.** Your turn: write the body of `test_memory_add_adds_up`. Four lines:

    | Line | Type |
    |---|---|
    | Arrange | `calc = Calculator()` |
    | Act | `calc.memory_add(5)` |
    | Act | `calc.memory_add(3)` |
    | Assert | `assert calc.memory_recall() == 8` |
    """),
    exercise('''
    %%ipytest
    # Step 3.3: your tests. The list so far, and the next test.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""
        calc = Calculator()
        assert calc.memory_recall() == 0


    def test_memory_add():
        """M+ 5, then MR gives 5."""
        calc = Calculator()
        calc.memory_add(5)
        assert calc.memory_recall() == 5


    def test_memory_add_adds_up():
        """M+ 5, M+ 3, then MR gives 8."""
        «# YOUR CODE: write this test: four lines (see the table)⇒calc = Calculator()
        calc.memory_add(5)
        calc.memory_add(3)
        assert calc.memory_recall() == 8»
    ''', name="test_3_3.py"),
    see("""
    lesson_3.py::test_memory_starts_at_zero PASSED                                               [ 33%]
    lesson_3.py::test_memory_add PASSED                                                          [ 66%]
    lesson_3.py::test_memory_add_adds_up FAILED                                                  [100%]
    ...
    E       assert 3 == 8
    ...
    """, when="red"),
    md("""
    3, not 8: the second M+ threw the 5 away. The shortcut is caught.

    **2. Green.** In the calculator cell:

    | The line now | Make it |
    |---|---|
    | `self.memory = number` | `self.memory = self.memory + number` |

    Run both cells again: three green ticks. The two old tests are still green too: nothing broke.

    **Check:**
    """),
    code('check("3.3")'),

    # -------------------------------------------------------------------------------------------------- step 3.4
    md("""
    ## Step 3.4 · M−: red, because the method is missing

    **Why.** In lesson 2 every method was already there and gave `None`. In real TDD the method does not exist
    until a test needs it. The calculator cell has no `memory_subtract` yet. Run it.
    """),
    exercise('''
    # Step 3.4: the calculator. Write the code after your test is red.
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

        «# YOUR CODE: the method memory_subtract goes here, after your test is red⇒def memory_subtract(self, number):
            """M-: take a number away from the memory."""
            self.memory = self.memory - number»
    ''', name="calculator_3_4.py"),
    md("""
    **1. Red.** Your turn: write the body of `test_memory_subtract`. The docstring says what to do:

    | Line | Type |
    |---|---|
    | Arrange | `calc = Calculator()` |
    | Act | `calc.memory_add(10)` |
    | Act | `calc.memory_subtract(4)` |
    | Assert | `assert calc.memory_recall() == 6` |
    """),
    exercise('''
    %%ipytest
    # Step 3.4: your tests. The list so far, and the next test.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""
        calc = Calculator()
        assert calc.memory_recall() == 0


    def test_memory_add():
        """M+ 5, then MR gives 5."""
        calc = Calculator()
        calc.memory_add(5)
        assert calc.memory_recall() == 5


    def test_memory_add_adds_up():
        """M+ 5, M+ 3, then MR gives 8."""
        calc = Calculator()
        calc.memory_add(5)
        calc.memory_add(3)
        assert calc.memory_recall() == 8


    def test_memory_subtract():
        """M+ 10, M- 4, then MR gives 6."""
        «# YOUR CODE: write this test: four lines (see the table)⇒calc = Calculator()
        calc.memory_add(10)
        calc.memory_subtract(4)
        assert calc.memory_recall() == 6»
    ''', name="test_3_4.py"),
    see("""
    lesson_3.py::test_memory_subtract FAILED                                                     [100%]
    ...
    E       AttributeError: 'Calculator' object has no attribute 'memory_subtract'
    ...
    """, when="red"),
    md("""
    `AttributeError`: the calculator has no method of that name. Red for the right reason.

    **2. Green.** In the calculator cell, replace the line `# YOUR CODE: ...` with the new method (4 spaces in front
    of `def`, 8 in front of the lines inside):

    ```python
        def memory_subtract(self, number):
            \"\"\"M-: take a number away from the memory.\"\"\"
            self.memory = self.memory - number
    ```

    Run both cells again: four green ticks.

    **Check:**
    """),
    code('check("3.4")'),

    # -------------------------------------------------------------------------------------------------- step 3.5
    md("""
    ## Step 3.5 · MC, on your own

    **Why.** The whole cycle, with less help. The last test of the list: *M+ 7, MC, then MR gives 0.*

    | Move | Cell | What you do |
    |---|---|---|
    | 1. Red | tests, `test_memory_clear` | four lines, like in step 3.4: a new calculator, M+ 7, MC (`calc.memory_clear()`), check that MR gives 0 |
    | | run both cells | red: `AttributeError` |
    | 2. Green | calculator, a new method `memory_clear(self)` | one line inside it: `self.memory = 0` |
    | | run both cells again | five green ticks: the list is done |
    """),
    exercise('''
    # Step 3.5: the calculator. Write the code after your test is red.
    class Calculator:
        """A calculator with a memory."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = self.memory + number

        def memory_subtract(self, number):
            """M-: take a number away from the memory."""
            self.memory = self.memory - number

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory

        «# YOUR CODE: the method memory_clear goes here, after your test is red⇒def memory_clear(self):
            """MC: set the memory back to 0."""
            self.memory = 0»
    ''', name="calculator_3_5.py"),
    exercise('''
    %%ipytest
    # Step 3.5: your tests. The whole list.

    def test_memory_starts_at_zero():
        """A new calculator has 0 in its memory: MR gives 0."""
        calc = Calculator()
        assert calc.memory_recall() == 0


    def test_memory_add():
        """M+ 5, then MR gives 5."""
        calc = Calculator()
        calc.memory_add(5)
        assert calc.memory_recall() == 5


    def test_memory_add_adds_up():
        """M+ 5, M+ 3, then MR gives 8."""
        calc = Calculator()
        calc.memory_add(5)
        calc.memory_add(3)
        assert calc.memory_recall() == 8


    def test_memory_subtract():
        """M+ 10, M- 4, then MR gives 6."""
        calc = Calculator()
        calc.memory_add(10)
        calc.memory_subtract(4)
        assert calc.memory_recall() == 6


    def test_memory_clear():
        """M+ 7, MC, then MR gives 0."""
        «# YOUR CODE: write this test: four lines⇒calc = Calculator()
        calc.memory_add(7)
        calc.memory_clear()
        assert calc.memory_recall() == 0»
    ''', name="test_3_5.py"),
    see("""
    lesson_3.py::test_memory_clear FAILED                                                        [100%]
    ...
    E       AttributeError: 'Calculator' object has no attribute 'memory_clear'
    ...
    """, when="red"),
    see("""
    lesson_3.py::test_memory_starts_at_zero PASSED                                               [ 20%]
    lesson_3.py::test_memory_add PASSED                                                          [ 40%]
    lesson_3.py::test_memory_add_adds_up PASSED                                                  [ 60%]
    lesson_3.py::test_memory_subtract PASSED                                                     [ 80%]
    lesson_3.py::test_memory_clear PASSED                                                        [100%]
    """),
    md("""
    Five green ticks again, like at the start of the lesson. But now every one of them was red first, so you know
    they test something.

    **Check:**
    """),
    code('check("3.5")'),

    # -------------------------------------------------------------------------------------------------- step 3.6
    md("""
    ## Step 3.6 · A test from the list finds a real bug

    **Why.** A test list is not only *what it must do*. Good lists also ask *what could go wrong?*

    A colleague added a **history** to the calculator: `add` remembers every result. They wrote one test, and it is
    green. Your list for the history has a second line: *two calculators must not share their history.* Run the
    calculator cell.
    """),
    exercise('''
    # Step 3.6: the calculator. A colleague added a history.
    class Calculator:
        """A calculator with a memory and a history. (The memory buttons are left out, to keep the cell short.)"""

        «history = []                       # the results of add, oldest first

        ⇒»def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0
            «# YOUR CODE: the history goes here, see the table⇒self.history = []                  # the results of add, oldest first»

        def add(self, a, b):
            """Return the sum of a and b, and remember it in the history."""
            result = a + b
            self.history.append(result)
            return result
    ''', name="calculator_3_6.py"),
    md("""
    **1. Red.** Your turn: write the body of `test_each_calculator_has_its_own_history`:

    | Line | Type |
    |---|---|
    | Arrange | `first = Calculator()` |
    | Arrange | `second = Calculator()` |
    | Act | `first.add(2, 3)` |
    | Assert | `assert second.history == []` (the second one added nothing: its history is empty) |
    """),
    exercise('''
    %%ipytest
    # Step 3.6: your tests. A new list, for the history.

    def test_history_remembers_results():
        """add(2, 3), then add(4, 5): the history holds 5 and 9."""
        calc = Calculator()
        calc.add(2, 3)
        calc.add(4, 5)
        assert calc.history == [5, 9]


    def test_each_calculator_has_its_own_history():
        """Two calculators: what the first one adds is not in the history of the second one."""
        «# YOUR CODE: write this test: four lines (see the table)⇒first = Calculator()
        second = Calculator()
        first.add(2, 3)
        assert second.history == []»
    ''', name="test_3_6.py"),
    see("""
    lesson_3.py::test_history_remembers_results PASSED                                           [ 50%]
    lesson_3.py::test_each_calculator_has_its_own_history FAILED                                 [100%]
    ...
    E       AssertionError: assert [5, 9, 5] == []
    ...
    """, when="red"),
    md("""
    The second calculator never added anything, yet its history holds 5, 9 and 5: the results of **both** tests.

    The bug: `history = []` stands in the class, outside `__init__`. A line there runs once, for the class, so
    there is only **one** list, and every calculator writes into it. `self.memory` is fine: it is made in
    `__init__`, once for every calculator.

    **2. Green.** In the calculator cell:

    | The line now | Make it |
    |---|---|
    | `history = []` (in the class, above `__init__`) | delete it |
    | `# YOUR CODE: ...` (in `__init__`) | `self.history = []` |

    Run both cells again: two green ticks.

    Without this test, the bug could have lived for years: with only one calculator, everything looks right.

    **Check:**
    """),
    code('check("3.6")'),

    # -------------------------------------------------------------------------------------------------- step 3.7
    md("""
    ## Step 3.7 · Your own list

    There is no check and no solution for this step. Pick a feature, write its test list as empty tests **first**,
    then fill them one by one: test, red, code, green. Ideas:

    * `undo()`: takes the last result out of the history
    * `memory_store(number)` (MS): puts a number into the memory, whatever was there
    * `last_result()`: the newest result of the history, or 0 when there is none

    **A trick against lying tests:** put `pytest.skip("not written yet")` into every empty test. pytest then shows
    `SKIPPED` for it, not `PASSED`, until you write it. Run the two cells to see it.
    """),
    code('''
    # Step 3.7: the calculator. Your new methods go at the end of the class.
    class Calculator:
        """A calculator with a memory and a history."""

        def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0
            self.history = []

        def add(self, a, b):
            """Return the sum of a and b, and remember it in the history."""
            result = a + b
            self.history.append(result)
            return result

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = self.memory + number

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory
    '''),
    code('''
    %%ipytest
    # Step 3.7: your test list. Write the empty tests first, then fill them one by one.
    import pytest


    def test_undo_takes_the_last_result_away():
        """add(2, 3), add(4, 5), undo(): the history holds only 5."""
        pytest.skip("not written yet")
    '''),
    see("""
    lesson_3.py::test_undo_takes_the_last_result_away SKIPPED (not written yet)                  [100%]
    """, when="both"),
    md("""
    ## What you learned

    | Words | Meaning |
    |---|---|
    | test list | everything a feature must do, written down first, as empty tests |
    | an empty test | is always green: never trust a test you have not seen red |
    | the simplest code | write only what the red test asks for; the next test shows what is missing |
    | `AttributeError` | the method does not exist yet: red for the right reason |
    | `__init__`, `self.memory` | made once for every new object: each calculator has its own |

    Next: lesson 4, BDD: tests written as sentences that everybody can read, and Python made from them.
    """),
]
