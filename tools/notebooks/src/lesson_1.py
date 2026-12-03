"""Lesson 1 · Testing, as a notebook. Build: python tools/notebooks/nb.py. Checks of the steps: tools/steps.py.

Named cells are what the check reads: "calculator_1_3.py" is the calculator of step 1.3, "test_1_3.py" its tests.
The first line of each of them (# Step 1.3: ...) is how the check finds the cell in the notebook: keep it unique.
"""

from nb import code, exercise, md, see

LESSON = "l01_testing"
NAME = "lesson_1"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import start, check
start("lesson_1")
'''

CELLS = [
    md("""
    # Lesson 1 · Testing

    **About 45 minutes.** You check a small calculator: first with your eyes, then with Python, then with real tests.
    At the end you catch a bug that somebody hid in the code.

    New to the class? Do [Lesson 0](../../lessons/l00_setup/README.md) first.

    **How this notebook works**

    | | |
    |---|---|
    | run a cell | click into it, press **Shift+Enter** |
    | `____` (four underscores) | a **blank**: replace it with what the `# YOUR CODE:` comment and the table above the cell say |
    | a cell that starts with `%%ipytest` | holds tests: running the cell runs **pytest** on them |
    | `check("1.3")` | checks step 1.3: `[PASS]` or `[FAIL]` with a hint |

    * The check sees your cells as you last **ran** them. After a change: run the cell again, then the check.
    * Every step has its own cells. A mistake in one step never breaks another one.
    * Stuck for 10 minutes? The answers are in [lesson_1_solution.ipynb](../../solutions/l01_testing/lesson_1_solution.ipynb).
    * Red is not bad. Red is information.

    ## Start

    Run this cell first. It finds the class folder and loads two helpers: `start` sets up pytest for this notebook,
    `check` checks your steps.
    """),
    code(SETUP),
    see("""
    Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.
    """, when="both"),
    md("""
    Something else, like `[FAIL] ipytest is not installed`? Then the notebook uses the wrong Python: pick the `.venv`
    kernel ([how](../../lessons/l00_setup/README.md#open-a-notebook-and-pick-the-kernel)) and run the cell again.

    ## Step 1.1 · Look with your eyes

    **Why.** This is how everybody starts: print the result and look at it.

    Run the two cells. The first one makes the calculator. Do not read it yet: use it first.
    """),
    code('''
    # Step 1.1: the calculator. Run this cell. Do not read it yet: use it first.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return abs(a - b)

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b

        def divide(self, a, b):
            """Return the division of a by b."""
            return a / b
    '''),
    code('''
    # Step 1.1: print the results and check them with your eyes
    calc = Calculator()

    print("add(2, 3) gives", calc.add(2, 3))
    print("add(-1, 1) gives", calc.add(-1, 1))
    print("subtract(10, 5) gives", calc.subtract(10, 5))
    print("subtract(5, 10) gives", calc.subtract(5, 10))
    print("multiply(3, 7) gives", calc.multiply(3, 7))
    print("multiply(5, 0) gives", calc.multiply(5, 0))
    print("divide(10, 2) gives", calc.divide(10, 2))
    '''),
    see("""
    add(2, 3) gives 5
    add(-1, 1) gives 0
    subtract(10, 5) gives 5
    subtract(5, 10) gives 5
    multiply(3, 7) gives 21
    multiply(5, 0) gives 0
    divide(10, 2) gives 5.0
    """, when="both"),
    md("""
    **Quick question.** One of the seven results is wrong. Which one?

    <details><summary>Answer (click)</summary>

    `subtract(5, 10) gives 5`. The right answer is -5.

    It took you a moment, with seven lines. Imagine seven hundred, after every change. That is why we let Python look.
    </details>

    Nothing to fill in here. Go on.

    ## Step 1.2 · Let Python check

    **Why.** `assert` means: *I am sure this is true*. If it is true, nothing happens. If it is not, Python stops
    and complains.

    | In the code | it means |
    |---|---|
    | `calc.add(2, 3)` | let the calculator add 2 and 3 |
    | `==` | is equal to (two equal signs) |
    | `5` | what **you** expect |

    Run the calculator of this step:
    """),
    code('''
    # Step 1.2: the calculator. Nothing to do here: run this cell.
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
    ''', name="calculator_1_2.py"),
    md("""
    **Your turn.** Replace the two blanks `____` with the numbers you expect.

    | Line | What you expect |
    |---|---|
    | `calc.subtract(10, 5) == ____` | 10 - 5, so `5` |
    | `calc.multiply(3, 7) == ____` | 3 times 7, so `21` |

    Run the cell. While a blank is still empty, it stops with `NameError: name '____' is not defined`.
    """),
    exercise('''
    # Step 1.2: let Python check
    calc = Calculator()

    assert calc.add(2, 3) == 5                # the example
    assert calc.subtract(10, 5) == «5»        # YOUR CODE: what is 10 - 5 ?
    assert calc.multiply(3, 7) == «21»        # YOUR CODE: what is 3 times 7 ?

    print("All asserts are true.")
    ''', name="assert_1_2.py", tags=("raises-exception",)),
    see("""
    All asserts are true.
    """),
    md("""
    **Try it.** Change the `21` to `22` and run the cell again. It stops with `AssertionError`. Change it back.

    **Check:**
    """),
    code('check("1.2")'),

    # -------------------------------------------------------------------------------------------------- step 1.3
    md("""
    ## Step 1.3 · Your first test functions

    **Why.** A cell full of asserts stops at the first problem. **pytest** runs every test separately and tells you
    about all of them. It finds tests by their names:

    | pytest looks for | the name must start with | example |
    |---|---|---|
    | functions | `test` | `def test_add():` |
    | files (lesson 0, and the lessons after this notebook) | `test_` | `test_0_1.py` |

    Here the tests sit in a cell that starts with `%%ipytest`. Running the cell runs pytest on the tests in it.
    pytest calls this notebook `lesson_1.py`.

    Run the calculator of this step:
    """),
    code('''
    # Step 1.3: the calculator. Nothing to do here: run this cell.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return a - b
    ''', name="calculator_1_3.py"),
    md("""
    **Your turn.** Two blanks.

    | Test | What you expect |
    |---|---|
    | `test_add` | 2 + 3, so `5` |
    | `test_subtract` | 10 - 5, so `5` |

    Before you fill them in, run the cell once. Both tests are red:
    """),
    exercise('''
    %%ipytest
    # Step 1.3: your tests

    def test_add():
        calc = Calculator()
        assert calc.add(2, 3) == «5»          # YOUR CODE: what is 2 + 3 ?


    def test_subtract():
        calc = Calculator()
        assert calc.subtract(10, 5) == «5»    # YOUR CODE: what is 10 - 5 ?
    ''', name="test_1_3.py"),
    see("""
    lesson_1.py::test_add FAILED                                                                 [ 50%]
    lesson_1.py::test_subtract FAILED                                                            [100%]
    ...
    E       NameError: name '____' is not defined
    """, when="student"),
    md("""
    That is what an empty blank looks like. Fill in the blanks, run the cell again.
    """),
    see("""
    lesson_1.py::test_add PASSED                                                                 [ 50%]
    lesson_1.py::test_subtract PASSED                                                            [100%]
    ...
    ============================== 2 passed in 0.02s ==============================
    """),
    md("""
    **Check:**
    """),
    code('check("1.3")'),
    see("""
    Step 1.3: Your first test functions
      [PASS] test_add is green
      [PASS] test_subtract is green
      [PASS] your test notices when add multiplies instead
      [PASS] your test notices when subtract adds instead
      All done. Go on to the next step.
    """),
    md("""
    Look at the last two `[PASS]` lines. The check broke the calculator on purpose and ran your tests again. They
    turned red, as they should. **A good test is green when the code is right and red when the code is wrong.**
    """),

    # -------------------------------------------------------------------------------------------------- step 1.4
    md("""
    ## Step 1.4 · Read a red test

    **Why.** A red test tells you where to look. You only need two lines of it.

    Run the two cells: the calculator, then its tests. One test is red on purpose.
    """),
    exercise('''
    # Step 1.4: the calculator. One line in here is wrong.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        def subtract(self, a, b):
            """Return the difference of a and b."""
            return «b - a⇒a - b»
    ''', name="calculator_1_4.py"),
    code('''
    %%ipytest
    # Step 1.4: the tests. They are right: do not change them.

    def test_add():
        calc = Calculator()
        assert calc.add(2, 3) == 5


    def test_subtract():
        calc = Calculator()
        assert calc.subtract(10, 5) == 5
    ''', name="test_1_4.py"),
    see("""
    lesson_1.py::test_add PASSED                                                                 [ 50%]
    lesson_1.py::test_subtract FAILED                                                            [100%]
    ...
    >       assert calc.subtract(10, 5) == 5
    E       assert -5 == 5
    ...
    """, when="student"),
    md("""
    | The line that starts with | tells you |
    |---|---|
    | `>` | **which line** of the test went wrong |
    | `E` | **what came out** (left, `-5`) and **what you expected** (right, `5`) |

    So 10 - 5 came out as -5. The test is right. The calculator is wrong.

    **Your turn.** Go up to the calculator cell of this step (it starts with `# Step 1.4`). Find the method
    `subtract` and correct its last line.

    | The line now | Think | Make it |
    |---|---|---|
    | `return b - a` | the two letters are swapped | `return a - b` |

    Run the calculator cell again, then the tests cell (Shift+Enter, Shift+Enter): two green ticks.
    """),
    see("""
    lesson_1.py::test_add PASSED                                                                 [ 50%]
    lesson_1.py::test_subtract PASSED                                                            [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("1.4")'),

    # -------------------------------------------------------------------------------------------------- step 1.5
    md("""
    ## Step 1.5 · Arrange, Act, Assert

    **Why.** Every test has the same three parts. With the parts in order, anybody can read it.

    | Part | What it does | In our example |
    |---|---|---|
    | **Arrange** | get everything ready | `calc = Calculator()` |
    | **Act** | do the one thing you test | `result = calc.add(2, 3)` |
    | **Assert** | compare with what you expect | `assert result == 5` |

    Run the calculator of this step:
    """),
    code('''
    # Step 1.5: the calculator. Nothing to do here: run this cell.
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
    ''', name="calculator_1_5.py"),
    md("""
    The first test is the example. **Your turn.** Write the second test: 3 times 7 is 21. Three blanks.

    | Part | Type |
    |---|---|
    | Arrange | `Calculator()` |
    | Act | `calc.multiply(3, 7)` |
    | Assert | `21` |
    """),
    exercise('''
    %%ipytest
    # Step 1.5: your tests

    def test_add():                           # the example
        # Arrange: get everything ready
        calc = Calculator()
        # Act: do the one thing you want to test
        result = calc.add(2, 3)
        # Assert: compare with what you expect
        assert result == 5


    def test_multiply():
        # Arrange
        calc = «Calculator()»                 # YOUR CODE: make a calculator, like in the example
        # Act
        result = «calc.multiply(3, 7)»        # YOUR CODE: let calc multiply 3 and 7
        # Assert
        assert result == «21»                 # YOUR CODE: what is 3 times 7 ?
    ''', name="test_1_5.py"),
    see("""
    lesson_1.py::test_add PASSED                                                                 [ 50%]
    lesson_1.py::test_multiply PASSED                                                            [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("1.5")'),

    # -------------------------------------------------------------------------------------------------- step 1.6
    md("""
    ## Step 1.6 · Edge cases

    **Why.** A software tester walks into a bar. Orders a beer. Orders 0 beers. Orders 999999999 beers. Orders -5 beers.
    Bugs like to hide at such **edges**: nothing, very much, less than nothing.

    Run the calculator of this step:
    """),
    code('''
    # Step 1.6: the calculator. Nothing to do here: run this cell.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b
    ''', name="calculator_1_6.py"),
    md("""
    **Your turn.** Three blanks.

    | Test | The edge | What you expect |
    |---|---|---|
    | `test_add_zeros` | nothing | 0 + 0, so `0` |
    | `test_add_negative_numbers` | less than nothing | -5 + -5, so `-10` |
    | `test_add_huge_numbers` | very much | 999999999 + 1, so `1000000000` |
    """),
    exercise('''
    %%ipytest
    # Step 1.6: your tests. A tester walks into a bar.

    def test_add_normal_numbers():            # the example
        calc = Calculator()
        assert calc.add(2, 3) == 5


    def test_add_zeros():
        calc = Calculator()
        assert calc.add(0, 0) == «0»          # YOUR CODE: what is 0 + 0 ?


    def test_add_negative_numbers():
        calc = Calculator()
        assert calc.add(-5, -5) == «-10»      # YOUR CODE: what is -5 + -5 ?


    def test_add_huge_numbers():
        calc = Calculator()
        assert calc.add(999999999, 1) == «1000000000»    # YOUR CODE: what is 999999999 + 1 ?
    ''', name="test_1_6.py"),
    md("""
    **You should see:** four green ticks.

    **Check:**
    """),
    code('check("1.6")'),
    see("""
    Step 1.6: Edge cases
      [PASS] test_add_normal_numbers is green
      [PASS] test_add_zeros is green
      [PASS] test_add_negative_numbers is green
      [PASS] test_add_huge_numbers is green
      [PASS] your test notices when add never gives 0
      [PASS] your test notices when add forgets the minus signs
      [PASS] your test notices when add stops counting at 999999999
      All done. Go on to the next step.
    """),
    md("""
    The check planted three bugs. `test_add_normal_numbers` stayed green with every one of them. Only your edge cases
    noticed.
    """),

    # -------------------------------------------------------------------------------------------------- step 1.7
    md("""
    ## Step 1.7 · Catch the bug

    **Why.** So far you wanted green. Testers are also paid to find red. The calculator in this step has a bug in
    `multiply`. **Do not repair it. Catch it.**

    Run the calculator of this step:
    """),
    code('''
    # Step 1.7: the calculator. It has a bug. Do not fix it: catch it.
    class Calculator:
        """A simple calculator class."""

        def multiply(self, a, b):
            """Return the product of a and b."""
            total = 0
            for _ in range(b):
                total = total + a
            return total
    ''', name="calculator_1_7.py"),
    md("""
    The first test is green, so 3 times 7 works. What about the edges?

    **Your turn.** Two blanks.

    | Blank | Type |
    |---|---|
    | the negative number | `-2` |
    | what a correct calculator gives for 3 times -2 | `-6` |
    """),
    exercise('''
    %%ipytest
    # Step 1.7: your tests. Here a RED test is a success: it found something.

    def test_multiply_positive_numbers():     # the example: green
        calc = Calculator()
        assert calc.multiply(3, 7) == 21


    def test_multiply_by_a_negative_number():
        calc = Calculator()
        result = calc.multiply(3, «-2»)       # YOUR CODE: the negative number from the table
        assert result == «-6»                 # YOUR CODE: the result a correct calculator gives
    ''', name="test_1_7.py"),
    md("""
    **You should see:** one green, and one red. **This time red is the success.**
    """),
    see("""
    lesson_1.py::test_multiply_positive_numbers PASSED                                           [ 50%]
    lesson_1.py::test_multiply_by_a_negative_number FAILED                                       [100%]
    ...
    E       assert 0 == -6
    ...
    """),
    md("""
    You found it: 3 times -2 comes out as 0.

    **Check:**
    """),
    code('check("1.7")'),
    see("""
    Step 1.7: Catch the bug
      [PASS] test_multiply_positive_numbers is green
      [PASS] test_multiply_by_a_negative_number is RED: the bug is caught
      [PASS] the same test is green on a correct calculator
      All done. Go on to the next step.
    """),
    md("""
    Testers now write a short report. Say yours to your neighbour, with three facts:

    | Fact | Here |
    |---|---|
    | What I did | multiplied 3 by -2 |
    | What I expected | -6 |
    | What I got | 0 |

    Lesson 6 is a whole investigation like this.

    ## New words

    | Word | Meaning |
    |---|---|
    | `assert` | I am sure this is true; complain if it is not |
    | test | a function that checks one thing |
    | green, red | the test passed, the test failed |
    | bug | the code does something else than it should |
    | edge case | an unusual input: zero, negative, huge, empty |
    | test to pass | a test you want to see green: the code should do this (steps 1.2 to 1.6) |
    | test to fail | a test that hunts for something wrong (step 1.7) |

    Next: [Lesson 2 · Test driven development](../../lessons/l02_tdd/lesson_2.ipynb)
    """),
]
