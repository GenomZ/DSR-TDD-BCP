"""Lesson 11 · Allure on the calculator, as a notebook. Build: python tools/notebooks/nb.py.

The checks (A.check("11.2"), python check.py 11.2) read the Allure results on disk: tools/allure_kit.py.
"""

from nb import code, exercise, md, see

LESSON = "l11_allure_calculator"
NAME = "lesson_11"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

import allure                                 # the decorators: @allure.title, @allure.feature, ...
import allure_kit as A                        # the helpers of the Allure lessons
A.start("11")
'''

CALCULATOR = '''
# Step {step}: the calculator. Nothing to do here: run this cell.
class Calculator:
    """A simple calculator class."""

    def add(self, a, b):
        """Return the sum of a and b."""
        return a + b

    def subtract(self, a, b):
        """Return the difference of a and b."""
        return {subtract}

    def multiply(self, a, b):
        """Return the product of a and b."""
        return a * b

    def divide(self, a, b):
        """Return the division of a by b."""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
'''


def calculator(step: str, subtract: str = "a - b") -> dict:
    return code(CALCULATOR.format(step=step, subtract=subtract))


CELLS = [
    md("""
    # Lesson 11 · Allure on the calculator

    **About 45 minutes.** Your tests already say green or red. **Allure** turns them into a report that people
    who do not read Python can use: titles in plain words, tests sorted by feature, the steps of each test, and
    pictures. You add one kind of decorator per step and look at what changes in the report.

    You need lesson 10 first: Node and Allure installed, one report made.

    **How this notebook works**

    | | |
    |---|---|
    | run a cell | click into it, press **Shift+Enter** |
    | `____` (four underscores) | a **blank**: replace it with what the table above the cell says |
    | a cell that starts with `%%ipytest` | holds tests: running the cell runs **pytest**, and pytest writes the Allure results |
    | `A.report()` | makes the report from the results of the tests you ran last |
    | `A.check("11.2")` | checks step 11.2: `[PASS]` or `[FAIL]` with a hint |

    * Every step has its own cells. A mistake in one step never breaks another one.
    * Stuck for 10 minutes? The answers are in [lesson_11_solution.ipynb](../../solutions/l11_allure_calculator/lesson_11_solution.ipynb).

    ```
    %%ipytest cell  ->  allure-11/allure-results/  ->  A.report()  ->  allure-11/allure-report/index.html
       (pytest)          one JSON file per test       (allure generate)        your browser shows it
    ```

    ## Start

    Run this cell first. It checks Python, Node and Allure, and makes the Allure folder of this notebook,
    `allure-11`, next to it.
    """),
    code(SETUP),
    see("""
    [PASS] pytest 9.2.0
    [PASS] allure-pytest 2.16.2
    [PASS] matplotlib 3.11.2
    [PASS] Node ...
    [PASS] Allure 3.33.0
    ...allure-11
    Ready.
    """, when="both"),
    md("""
    A `[FAIL]` at Node or Allure: do [lesson 10](../l10_allure_setup/README.md), parts B and C, then restart
    VS Code and run the cell again. A `[FAIL]` at a package: pick the `.venv` kernel (top right of the notebook).

    ## Step 11.1 · Your first report from a notebook

    **Why.** pytest writes what happened into `allure-results` (one small JSON file per test). `allure generate`
    turns that folder into a web page. The first cell has set this up: every `%%ipytest` cell of this notebook
    writes its results into `allure-11/allure-results`, and empties the folder first.

    Run the calculator, then the tests. Nothing to fill in.
    """),
    calculator("11.1"),
    code('''
    %%ipytest
    # Step 11.1: three tests, no Allure decorators yet

    def test_add():
        assert Calculator().add(2, 3) == 5


    def test_subtract():
        assert Calculator().subtract(10, 5) == 5


    def test_divide_by_zero():
        with pytest.raises(ValueError):
            Calculator().divide(1, 0)
    '''),
    see("""
    lesson_11.py::test_add PASSED ...
    lesson_11.py::test_subtract PASSED ...
    lesson_11.py::test_divide_by_zero PASSED ...
    ...
    === 3 passed in 0.00s ===
    """),
    md("""
    Now the report. `A.report()` runs `allure generate` in the Allure folder and tells you what the report holds:
    """),
    code("A.report()"),
    see("""
    $ npx allure generate allure-results --clean
    ...allure-11/allure-report/index.html
    In the report: 3 tests: 3 passed
      passed  test_add
      passed  test_subtract
      passed  test_divide_by_zero
    """),
    md("""
    Open it. The report is a single file, `index.html`: it needs no server.
    """),
    code("A.open_report()"),
    see("""
    ...allure-11/allure-report/index.html in your browser.
    ...
    """),
    md("""
    **In the browser.** A green ring with **3**, and below it your three tests. Click `test_add`: you get its
    page, with its status and how long it took. The names are the names of the functions. Fine for you, not
    for your manager. That is the next step.

    **Keep the browser tab open.** After every `A.report()` of this notebook, press **F5** in that tab to see the
    new report.

    **Check:**
    """),
    code('A.check("11.1")'),
    see("""
    Step 11.1: Your first report from a notebook
      [PASS] the results of step 11.1 are there
      [PASS] the three tests are green
      [PASS] the report is made
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 11.2
    md("""
    ## Step 11.2 · A title and a description

    **Why.** `test_add` is a name for Python. A report is read by people: give each test a sentence.

    | Decorator | What it does in the report |
    |---|---|
    | `@allure.title("2 and 3 is 5")` | the name of the test |
    | `@allure.description("...")` | a longer text, on the page of the test |

    A decorator is the line with `@` right above `def`. Lesson 9 explains how it works; here you only use it.

    **Your turn.** Two blanks: the titles, with the quotes.

    | Test | Title |
    |---|---|
    | `test_add` | `"2 and 3 is 5"` |
    | `test_subtract` | `"10 minus 5 is 5"` |

    While a blank is empty, the cell stops with `NameError: name '____' is not defined`.
    """),
    exercise('''
    %%ipytest
    # Step 11.2: titles people can read

    @allure.title(«"2 and 3 is 5"»)                       # YOUR CODE: the title of test_add
    @allure.description("The first thing a calculator must do: add two numbers.")
    def test_add():
        assert Calculator().add(2, 3) == 5


    @allure.title(«"10 minus 5 is 5"»)                    # YOUR CODE: the title of test_subtract
    def test_subtract():
        assert Calculator().subtract(10, 5) == 5


    @allure.title("Dividing by zero is refused")          # the example
    def test_divide_by_zero():
        with pytest.raises(ValueError):
            Calculator().divide(1, 0)
    ''', tags=("raises-exception",)),
    see("""
    NameError: name '____' is not defined
    """, when="student"),
    see("""
    === 3 passed in 0.00s ===
    """),
    md("""
    pytest still calls them `test_add`: the title is only for the report. Make the report:
    """),
    code("A.report()"),
    see("""
    In the report: 3 tests: 3 passed
      passed  2 and 3 is 5
      passed  10 minus 5 is 5
      passed  Dividing by zero is refused
    """),
    md("""
    **In the browser** (F5): the titles. Click **2 and 3 is 5**: the description is on its page.

    **Check:**
    """),
    code('A.check("11.2")'),
    see("""
    Step 11.2: A title and a description
      [PASS] the results of step 11.2 are there
      [PASS] test_add has a title: "2 and 3 is 5"
      [PASS] test_subtract has a title: "10 minus 5 is 5"
      [PASS] test_add has a description
      All done. Go on to the next step.
    """),
    see("""
    Not finished yet. Fix the first [FAIL], run the cells of the step again, then this check.
    """, when="student"),

    # -------------------------------------------------------------------------------------------------- 11.3
    md("""
    ## Step 11.3 · Feature and severity: sort the tests

    **Why.** A real report has hundreds of tests. Two decorators sort them:

    | Decorator | What it does in the report |
    |---|---|
    | `@allure.feature("Adding")` | the group of the test. The reports of this class show the tests grouped by feature |
    | `@allure.severity(allure.severity_level.CRITICAL)` | how bad it is when this test is red |

    The severities, from bad to harmless: `BLOCKER`, `CRITICAL`, `NORMAL` (what a test without this decorator
    gets), `MINOR`, `TRIVIAL`.

    **Your turn.** Two blanks.

    | Test | Blank | Type |
    |---|---|---|
    | `test_subtract` | the feature | `"Subtracting"` (with the quotes) |
    | `test_divide_by_zero` | the severity: a division by zero must never crash the calculator | `CRITICAL` |
    """),
    exercise('''
    %%ipytest
    # Step 11.3: sort the tests by feature, and say how bad a red one is

    @allure.feature("Adding")                             # the example
    @allure.title("2 and 3 is 5")
    def test_add():
        assert Calculator().add(2, 3) == 5


    @allure.feature(«"Subtracting"»)                      # YOUR CODE: the feature of test_subtract
    @allure.title("10 minus 5 is 5")
    def test_subtract():
        assert Calculator().subtract(10, 5) == 5


    @allure.feature("Dividing")
    @allure.severity(allure.severity_level.«CRITICAL»)    # YOUR CODE: how bad is a crash?
    @allure.title("Dividing by zero is refused")
    def test_divide_by_zero():
        with pytest.raises(ValueError):
            Calculator().divide(1, 0)
    ''', tags=("raises-exception",)),
    see("""
    === 3 passed in 0.00s ===
    """),
    code("A.report()"),
    see("""
    In the report: 3 tests: 3 passed
    """),
    md("""
    **In the browser** (F5): three groups, **Adding**, **Subtracting**, **Dividing**, one test in each. Click
    **Dividing by zero is refused**: it says **Critical**. Above the list, **Severity** filters the tests.

    **Check:**
    """),
    code('A.check("11.3")'),
    see("""
    Step 11.3: Feature and severity
    ...
      [PASS] test_divide_by_zero has the severity ['critical']
      All done. Go on to the next step.
    """),
    see("""
    Not finished yet. Fix the first [FAIL], run the cells of the step again, then this check.
    """, when="student"),

    # -------------------------------------------------------------------------------------------------- 11.4
    md("""
    ## Step 11.4 · Steps, and a red test in the report

    **Why.** A longer test does several things one after the other. `with allure.step("..."):` gives a part of
    the test a name. The report lists the steps. When a test is red, it shows **in which step** it went wrong.

    ```python
    with allure.step("Add 2 and 3"):      # the name of the step, in the report
        result = calc.add(2, 3)           # what the step does: the indented lines
    ```

    This step's calculator has a bug again (do you remember lesson 1?). Run it:
    """),
    calculator("11.4", subtract="abs(a - b)"),
    md("""
    **Your turn.** Two blanks in `test_add`: the names of its first two steps.

    | Blank | Type |
    |---|---|
    | the first step | `"Make a calculator"` |
    | the second step | `"Add 2 and 3"` |
    """),
    exercise('''
    %%ipytest
    # Step 11.4: the steps of a test

    @allure.feature("Adding")
    @allure.title("2 and 3 is 5")
    def test_add():
        with allure.step(«"Make a calculator"»):            # YOUR CODE: the name of the first step
            calc = Calculator()
        with allure.step(«"Add 2 and 3"»):                  # YOUR CODE: the name of the second step
            result = calc.add(2, 3)
        with allure.step("Check that the result is 5"):    # the example
            assert result == 5


    @allure.feature("Subtracting")
    @allure.title("5 minus 10 is -5")
    def test_subtract():
        calc = Calculator()
        with allure.step("Subtract 10 from 5"):
            result = calc.subtract(5, 10)
        with allure.step("Check that the result is -5"):
            assert result == -5
    '''),
    see("""
    lesson_11.py::test_add PASSED ...
    lesson_11.py::test_subtract FAILED ...
    ...
    === 1 failed, 1 passed in 0.00s ===
    """),
    md("""
    The bug is caught: `test_subtract` is red. That is what we want here. Make the report:
    """),
    code("A.report()"),
    see("""
    In the report: 2 tests: 1 passed, 1 failed
      passed  2 and 3 is 5
      failed  5 minus 10 is -5
    """),
    md("""
    **In the browser** (F5): click **5 minus 10 is -5**. Its steps: **Subtract 10 from 5** is green,
    **Check that the result is -5** is red, with `assert 5 == -5`. Whoever reads the report sees **where** it
    failed, without reading the code.

    **Check:**
    """),
    code('A.check("11.4")'),
    see("""
    Step 11.4: Steps, and a red test in the report
      [PASS] the results of step 11.4 are there
      [PASS] test_add has 3 steps: ['Make a calculator', 'Add 2 and 3', 'Check that the result is 5']
      [PASS] test_subtract is red, and the report shows the step it failed in: ['Check that the result is -5']
      All done. Go on to the next step.
    """),
    see("""
    Not finished yet. Fix the first [FAIL], run the cells of the step again, then this check.
    """, when="student"),

    # -------------------------------------------------------------------------------------------------- 11.5
    md("""
    ## Step 11.5 · Attachments: a note and a picture

    **Why.** You can attach anything to a test: a text, a table, a screenshot, a chart. In lesson 12 the water
    meter's evidence goes into the report as charts. Here you try it on the calculator.

    ```python
    allure.attach(what, name="the name in the report", attachment_type=allure.attachment_type.TEXT)
    ```

    | What you attach | `what` | `attachment_type=` |
    |---|---|---|
    | a text | a `str` | `allure.attachment_type.TEXT` |
    | a matplotlib chart | `A.png(figure)`: the chart as a PNG picture | `allure.attachment_type.PNG` |
    | (also possible) a table, a web page, JSON | a `str` | `CSV`, `HTML`, `JSON` |

    First the calculator again, without the bug:
    """),
    calculator("11.5"),
    md("""
    The chart: `multiply(x, x)` for x from -5 to 5. Run the cell. The chart is the last line of the cell, so the
    notebook shows it.
    """),
    code('''
    # Step 11.5: a chart, drawn with the calculator. Nothing to do here: run this cell.
    from matplotlib.figure import Figure


    def square_chart():
        calc = Calculator()
        xs = list(range(-5, 6))
        figure = Figure(figsize=(6, 3), layout="constrained")
        ax = figure.subplots()
        ax.plot(xs, [calc.multiply(x, x) for x in xs], marker="o", color="#257de0", linewidth=2)
        ax.set_title("multiply(x, x)", loc="left")
        ax.set_xlabel("x")
        return figure


    square_chart()
    '''),
    see("""
    <Figure size 600x300 with 1 Axes>
    """),
    md("""
    A parabola. If `multiply` had a bug, the picture would show it at once.

    **Your turn.** Two blanks: the types of the two attachments.

    | Blank | Type |
    |---|---|
    | the first attachment is a text | `allure.attachment_type.TEXT` |
    | the second one is a picture | `allure.attachment_type.PNG` |
    """),
    exercise('''
    %%ipytest
    # Step 11.5: attach a note and a picture to the test

    @allure.feature("Multiplying")
    @allure.title("x times x is never negative")
    def test_multiply():
        calc = Calculator()
        results = [calc.multiply(x, x) for x in range(-5, 6)]
        allure.attach(str(results), name="the results",
                      attachment_type=«allure.attachment_type.TEXT»)     # YOUR CODE: a text
        allure.attach(A.png(square_chart()), name="x times x",
                      attachment_type=«allure.attachment_type.PNG»)      # YOUR CODE: a picture
        assert min(results) >= 0
    '''),
    see("""
    lesson_11.py::test_multiply PASSED ...
    """),
    code("A.report()"),
    see("""
    In the report: 1 test: 1 passed
      passed  x times x is never negative
    """),
    md("""
    **In the browser** (F5): click **x times x is never negative**. Under its steps: **the results** (click it:
    the numbers) and **x times x** (click it: your chart). The tab **Attachments** lists both.

    **Check:**
    """),
    code('A.check("11.5")'),
    see("""
    Step 11.5: Attachments: a note and a picture
      [PASS] the results of step 11.5 are there
      [PASS] test_multiply has a text attachment
      [PASS] test_multiply has a picture (PNG)
      All done. Go on to the next step.
    """),
    see("""
    Not finished yet. Fix the first [FAIL], run the cells of the step again, then this check.
    """, when="student"),
    md("""
    ## What you know now

    | Decorator or call | In the report |
    |---|---|
    | `@allure.title("...")` | the name of the test |
    | `@allure.description("...")` | a longer text on the page of the test |
    | `@allure.feature("...")` | the group of the test |
    | `@allure.severity(allure.severity_level.CRITICAL)` | how bad a red one is |
    | `with allure.step("..."):` | a named part of the test; a red test shows the step it failed in |
    | `allure.attach(what, name=..., attachment_type=...)` | a text, a picture, a table next to the test |

    Others you can look up: `@allure.story` (a group inside a feature), `@allure.tag`, `@allure.link`,
    `@allure.issue`, `allure.dynamic.title(...)` (a title made while the test runs).

    **In a file, not a notebook,** all of this works the same: put `import allure` at the top of the test file, and
    run `pytest --alluredir=allure-results` (lesson 10). One thing is special about notebooks: `A.start` makes
    `@allure.feature` and `@allure.severity` work in cells. Without it, they would be lost without a word.

    Next: [lesson 12](../l12_allure_water_meter/12a_case_report.ipynb), the water meter's case file as an Allure
    report, with pictures of the evidence.
    """),
]
