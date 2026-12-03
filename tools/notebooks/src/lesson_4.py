"""Lesson 4 · BDD: Gherkin, generated steps, examples, as a notebook. Build: python tools/notebooks/nb.py.
Checks: tools/steps.py (runner="pytest": the check writes the cells as files and runs pytest-bdd on them).

A cell that starts with %%writefile calculator_4_1.feature writes that feature file next to the notebook; its name
"calculator_4_1.feature" is what the check reads. The steps live in the %%ipytest cell "test_4_1.py". notebook_kit
makes pytest-bdd work in notebook cells (_connect_bdd) and has generate(), the command pytest-bdd generate.
The first line of each named cell (# Step 4.1: ...) is how the check finds it: keep it unique.
"""

from nb import code, exercise, md, see

LESSON = "l04_bdd"
NAME = "lesson_4"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import start, check, generate
start("lesson_4")
'''

GIVEN = '''

    @given("a calculator", target_fixture="calc")
    def _():
        return Calculator()
'''                                     # indented like the cells it is pasted into (they are dedented as a whole)

CELLS = [
    md("""
    # Lesson 4 · BDD: tests in plain words

    **About 50 minutes.** You need lessons 2 and 3. **BDD** (behaviour driven development) is TDD where every test
    starts as a few sentences that everybody can read: the customer, the tester, the programmer. The sentences are
    written in a small language called **Gherkin**:

    ```gherkin
    Feature: Calculator
        Scenario: Add two numbers
            Given a calculator
            When I add 2 and 3
            Then the result is 5
    ```

    | Gherkin | Means |
    |---|---|
    | `Feature:` | what the file is about |
    | `Scenario:` | one example: it becomes one test |
    | `Given` | the situation before |
    | `When` | what somebody does |
    | `Then` | what must come out |
    | `And` | one more of the line above |
    | `Scenario Outline:` with `Examples:` | the same scenario with a table: one test for every row |

    The sentences live in a **feature file** (`.feature`). The package **pytest-bdd** connects every sentence to a
    small Python function, a **step**, and runs each scenario as a test.

    **How this notebook works:** a cell that starts with `%%writefile calculator_4_1.feature` writes that feature
    file next to this notebook (open it in VS Code to see it). The `%%ipytest` cell below it holds the steps and
    runs the scenarios. After a change, run the cells of the step again from the top: **Shift+Enter** on each.
    Stuck for 10 minutes? The answers are in
    [lesson_4_solution.ipynb](../../solutions/l04_bdd/lesson_4_solution.ipynb).

    ## Start

    Run this cell first.
    """),
    code(SETUP),
    see("""
    Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.
    """, when="both"),

    # -------------------------------------------------------------------------------------------------- step 4.1
    md("""
    ## Step 4.1 · From a sentence to a test

    **Why.** pytest-bdd finds the step of a sentence by its **text**. The text in Python must be exactly the text in
    the feature, letter for letter.

    Run the three cells: the feature (the customer wrote it), the calculator, and the steps.
    """),
    code('''
    %%writefile calculator_4_1.feature
    # Step 4.1: the feature, in Gherkin. The customer wrote it.
    Feature: Calculator
        The calculator of lessons 1 to 3, described for the customer.

        Scenario: Add two numbers
            Given a calculator
            When I add 2 and 3
            Then the result is 5
    ''', name="calculator_4_1.feature"),
    see("""
    ...calculator_4_1.feature
    """, when="both"),
    code('''
    # Step 4.1: the calculator (only what this feature needs)
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b
    ''', name="calculator_4_1.py"),
    md("""
    The steps cell, line by line:

    | Python | Means |
    |---|---|
    | `scenarios("calculator_4_1.feature")` | make a test of every scenario in the file: *Add two numbers* becomes `test_add_two_numbers` |
    | `@given("a calculator", target_fixture="calc")` | the function below is the step of the sentence *Given a calculator*. What it returns is called `calc` from now on |
    | `def _(calc):` | this step needs `calc`: pytest-bdd hands it over |
    | `_` | the name of a step does not matter: the sentence is its name |

    `@` is a decorator: it hangs the sentence on the function. Lesson 9 explains how; here you only use it.

    **Your turn**, in the steps cell. Two blanks:

    | Blank | Type |
    |---|---|
    | in the sentence of `@then` | `5`, so that it reads `"the result is 5"`, as in the feature |
    | after `assert result ==` | `5` |
    """),
    exercise('''
    %%ipytest
    # Step 4.1: the steps. One Python function for every sentence of the feature.
    from pytest_bdd import given, scenarios, then, when

    scenarios("calculator_4_1.feature")             # every scenario of the file becomes a test
    ''' + GIVEN + '''

    @when("I add 2 and 3", target_fixture="result")
    def _(calc):
        return calc.add(2, 3)


    @then("the result is «5»")                      # YOUR CODE: the number, as in the Then sentence of the feature
    def _(result):
        assert result == «5»                        # YOUR CODE: the number the Then sentence wants
    ''', name="test_4_1.py"),
    see("""
    lesson_4.py::test_add_two_numbers FAILED                                                     [100%]
    ...
    E   pytest_bdd.exceptions.StepDefinitionNotFoundError: Step definition is not found: Then "the result is 5"...
    ...
    """, when="student"),
    md("""
    `StepDefinitionNotFoundError`: no step has the text *the result is 5*. Fill in the blanks, run the cell again.
    """),
    see("""
    lesson_4.py::test_add_two_numbers PASSED                                                     [100%]
    """),
    md("""
    **Try it.** Change `the result is 5` in the feature cell to `the result is 6`, run the feature cell and the steps
    cell: `StepDefinitionNotFoundError` again. Change it back.

    **Check:**
    """),
    code('check("4.1")'),

    # -------------------------------------------------------------------------------------------------- step 4.2
    md("""
    ## Step 4.2 · Let pytest-bdd write the Python

    **Why.** Typing every sentence again is slow, and one wrong letter makes it red. pytest-bdd can **generate** the
    Python from the feature: a test function for every scenario, an empty step for every sentence. In a terminal the
    command is `pytest-bdd generate calculator_4_2.feature`; in this notebook it is `generate("calculator_4_2.feature")`.

    Run the feature cell, the calculator cell, and then `generate`.
    """),
    code('''
    %%writefile calculator_4_2.feature
    # Step 4.2: the feature. There is no Python for it yet.
    Feature: Calculator
        Scenario: Multiply two numbers
            Given a calculator
            When I multiply 3 and 7
            Then the result is 21
    ''', name="calculator_4_2.feature"),
    code('''
    # Step 4.2: the calculator (only what this feature needs)
    class Calculator:
        """A simple calculator class."""

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b
    ''', name="calculator_4_2.py"),
    code('generate("calculator_4_2.feature")'),
    see('''
    $ pytest-bdd generate calculator_4_2.feature
    """Calculator feature tests."""
    ...
    @scenario('calculator_4_2.feature', 'Multiply two numbers')
    def test_multiply_two_numbers():
        """Multiply two numbers."""
    ...
    @given('a calculator')
    def _():
        """a calculator."""
        raise NotImplementedError
    ...
    @when('I multiply 3 and 7')
    ...
    @then('the result is 21')
    ...
    ''', when="both"),
    md("""
    Read what it wrote:

    | Generated | Means |
    |---|---|
    | `@scenario('calculator_4_2.feature', 'Multiply two numbers')` and `def test_multiply_two_numbers():` | the **test function** of the scenario: this is what pytest runs |
    | `@given('a calculator')` ... `raise NotImplementedError` | an empty **step**: it stops with an error that says *not written yet* |

    An empty test is green and lies (lesson 3). An empty generated step is red: it cannot lie.

    The cell below holds exactly the generated code, pasted. Run it: red, `NotImplementedError`.
    """),
    exercise('''
    %%ipytest
    # Step 4.2: the steps, as pytest-bdd generate wrote them. Make them work (see the table).
    """Calculator feature tests."""

    from pytest_bdd import (
        given,
        scenario,
        then,
        when,
    )


    @scenario('calculator_4_2.feature', 'Multiply two numbers')
    def test_multiply_two_numbers():
        """Multiply two numbers."""


    @given('a calculator'«⇒, target_fixture="calc"»)
    def _():
        """a calculator."""
        «raise NotImplementedError⇒return Calculator()»


    @when('I multiply 3 and 7'«⇒, target_fixture="result"»)
    def _(«⇒calc»):
        """I multiply 3 and 7."""
        «raise NotImplementedError⇒return calc.multiply(3, 7)»


    @then('the result is 21')
    def _(«⇒result»):
        """the result is 21."""
        «raise NotImplementedError⇒assert result == 21»
    ''', name="test_4_2.py"),
    see("""
    lesson_4.py::test_multiply_two_numbers FAILED                                                [100%]
    ...
    E       NotImplementedError
    ...
    """, when="student"),
    md("""
    A red step starts with a long piece of pytest's own code (`def call_fixture_func ...`): pytest-bdd runs steps
    through pytest's fixtures. Skip it. What matters is below the `_ _ _ _` line: the `>` line and the `E` line.

    **Your turn.** Make the three steps look like the steps of 4.1. Seven small changes, top to bottom:

    | Step | The line now | Make it |
    |---|---|---|
    | given | `@given('a calculator')` | `@given('a calculator', target_fixture="calc")` |
    | | `raise NotImplementedError` | `return Calculator()` |
    | when | `@when('I multiply 3 and 7')` | `@when('I multiply 3 and 7', target_fixture="result")` |
    | | `def _():` | `def _(calc):` |
    | | `raise NotImplementedError` | `return calc.multiply(3, 7)` |
    | then | `def _():` | `def _(result):` |
    | | `raise NotImplementedError` | `assert result == 21` |

    Run the cell again.
    """),
    see("""
    lesson_4.py::test_multiply_two_numbers PASSED                                                [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("4.2")'),

    # -------------------------------------------------------------------------------------------------- step 4.3
    md("""
    ## Step 4.3 · Numbers in sentences

    **Why.** The generated step `'I multiply 3 and 7'` fits one sentence only. *When I multiply 4 and 5* would need
    another function. A **parser** reads the numbers out of the sentence, so one step fits them all:

    | In the sentence of the step | Means |
    |---|---|
    | `parsers.parse("I add {a:d} and {b:d}")` | any sentence *I add ... and ...* |
    | `{a:d}` | here stands a whole number (`d`: digits, also `-4`); the step gets it as `a` |
    | `{expected:d}` | the number after *the result is*, as `expected` |

    Other kinds: `{x:g}` a number with a dot (2.5), `{name}` any text.

    The feature has three scenarios with different numbers. Run the feature and the calculator.
    """),
    code('''
    %%writefile calculator_4_3.feature
    # Step 4.3: the feature. Three scenarios, each with its own numbers.
    Feature: Calculator
        Scenario: Add two numbers
            Given a calculator
            When I add 2 and 3
            Then the result is 5

        Scenario: Add a negative number
            Given a calculator
            When I add 10 and -4
            Then the result is 6

        Scenario: Add zeros
            Given a calculator
            When I add 0 and 0
            Then the result is 0
    ''', name="calculator_4_3.feature"),
    code('''
    # Step 4.3: the calculator (only what this feature needs)
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b
    ''', name="calculator_4_3.py"),
    md("""
    **Your turn**, in the steps cell. Three blanks:

    | Blank | Type |
    |---|---|
    | the two numbers of `calc.add(____, ____)` | `a` and `b`: the numbers from the sentence |
    | after `assert result ==` | `expected` |
    """),
    exercise('''
    %%ipytest
    # Step 4.3: the steps. One step for every sentence "I add ... and ...".
    from pytest_bdd import given, parsers, scenarios, then, when

    scenarios("calculator_4_3.feature")
    ''' + GIVEN + '''

    @when(parsers.parse("I add {a:d} and {b:d}"), target_fixture="result")
    def _(calc, a, b):                              # a and b: the numbers from the sentence
        return calc.add(«a», «b»)                   # YOUR CODE: the two numbers from the sentence


    @then(parsers.parse("the result is {expected:d}"))
    def _(result, expected):
        assert result == «expected»                 # YOUR CODE: the number from the sentence
    ''', name="test_4_3.py"),
    see("""
    lesson_4.py::test_add_two_numbers PASSED                                                     [ 33%]
    lesson_4.py::test_add_a_negative_number PASSED                                               [ 66%]
    lesson_4.py::test_add_zeros PASSED                                                           [100%]
    """),
    md("""
    Three tests, two steps with numbers. A new scenario with other numbers now needs no new Python at all.

    **Check:**
    """),
    code('check("4.3")'),

    # -------------------------------------------------------------------------------------------------- step 4.4
    md("""
    ## Step 4.4 · One scenario, many examples

    **Why.** Three scenarios that differ only in their numbers are a lot of text. A **Scenario Outline** writes the
    sentences once, with `<a>`, `<b>` and `<result>` as gaps, and a table of **Examples** below: every row becomes
    one test.

    **Your turn**, in the feature cell. Two more rows for the table, one blank for every gap:

    | a | b | result | Why this row |
    |---|---|---|---|
    | `0` | `5` | `0` | zero is the classic edge case |
    | `-2` | `4` | `-8` | a negative number |

    Keep the `|` between the numbers. Then run the feature, the calculator and the steps.
    """),
    exercise('''
    %%writefile calculator_4_4.feature
    # Step 4.4: the feature. One scenario and a table of examples: every row is a test.
    Feature: Calculator
        Scenario Outline: Multiply two numbers
            Given a calculator
            When I multiply <a> and <b>
            Then the result is <result>

            Examples:
                | a  | b | result |
                | 2  | 3 | 6      |
                | 3  | 7 | 21     |
                # YOUR CODE: two more rows: 0 times 5, and -2 times 4
                «| ____ | ____ | ____ |
                | ____ | ____ | ____ |⇒| 0  | 5 | 0      |
                | -2 | 4 | -8     |»
    ''', name="calculator_4_4.feature"),
    code('''
    # Step 4.4: the calculator (only what this feature needs)
    class Calculator:
        """A simple calculator class."""

        def multiply(self, a, b):
            """Return the product of a and b."""
            return a * b
    ''', name="calculator_4_4.py"),
    code('''
    %%ipytest
    # Step 4.4: the steps. They are complete: run them.
    from pytest_bdd import given, parsers, scenarios, then, when

    scenarios("calculator_4_4.feature")
    ''' + GIVEN + '''

    @when(parsers.parse("I multiply {a:d} and {b:d}"), target_fixture="result")
    def _(calc, a, b):
        return calc.multiply(a, b)


    @then(parsers.parse("the result is {expected:d}"))
    def _(result, expected):
        assert result == expected
    ''', name="test_4_4.py"),
    see("""
    lesson_4.py::test_multiply_two_numbers[2-3-6] PASSED                                         [ 25%]
    lesson_4.py::test_multiply_two_numbers[3-7-21] PASSED                                        [ 50%]
    lesson_4.py::test_multiply_two_numbers[0-5-0] PASSED                                         [ 75%]
    lesson_4.py::test_multiply_two_numbers[-2-4--8] PASSED                                       [100%]
    """),
    md("""
    One scenario, four tests. pytest names each row by its values: `[0-5-0]`. With the blanks still empty, the
    sentence reads *When I multiply ____ and ____*, and no step fits it. Lesson 8 shows the same table trick
    without Gherkin: `@pytest.mark.parametrize`.

    **Check:**
    """),
    code('check("4.4")'),

    # -------------------------------------------------------------------------------------------------- step 4.5
    md("""
    ## Step 4.5 · BDD first: a new wish of the customer

    **Why.** Now the whole BDD cycle, on a feature the calculator does not have yet: the memory buttons of lesson 3.

    | Move | What you do |
    |---|---|
    | 1. The customer writes the scenario | the feature cell, given |
    | 2. Generate | `generate(...)` prints the Python |
    | 3. Paste and fill in | the steps cell |
    | 4. Red | the calculator has no memory |
    | 5. Green | write the memory into the calculator |

    Run the feature cell and `generate`.
    """),
    code('''
    %%writefile calculator_4_5.feature
    # Step 4.5: the feature. A new wish of the customer: the memory buttons.
    Feature: Memory buttons
        Scenario: M+ adds up
            Given a calculator
            When I press M+ with 5
            And I press M+ with 3
            Then MR shows 8
    ''', name="calculator_4_5.feature"),
    code('generate("calculator_4_5.feature")'),
    see('''
    $ pytest-bdd generate calculator_4_5.feature
    """Memory buttons feature tests."""
    ...
    @scenario('calculator_4_5.feature', 'M+ adds up')
    def test_m_adds_up():
    ...
    @then('MR shows 8')
    ...
    ''', when="both"),
    md("""
    `And I press M+ with 3` became a `@when` step: `And` repeats the kind of the line above.

    The calculator has no memory yet. Run its cell.
    """),
    exercise('''
    # Step 4.5: the calculator. It has no memory yet.
    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b

        «# YOUR CODE: the memory goes here, after your scenario is red⇒def __init__(self):
            """Runs once for every new calculator, when you write Calculator()."""
            self.memory = 0

        def memory_add(self, number):
            """M+: add a number to the memory."""
            self.memory = self.memory + number

        def memory_recall(self):
            """MR: what is in the memory."""
            return self.memory»
    ''', name="calculator_4_5.py"),
    md("""
    **Your turn, 3. Paste and fill in.** Copy everything that `generate` printed below the `$` line, paste it into
    the steps cell below its first line, and change it as in step 4.2:

    | Step | Make it |
    |---|---|
    | given | `@given('a calculator', target_fixture="calc")`, and inside: `return Calculator()` |
    | when ... with 3 | `def _(calc):`, and inside: `calc.memory_add(3)` |
    | when ... with 5 | `def _(calc):`, and inside: `calc.memory_add(5)` |
    | then | `def _(calc):`, and inside: `assert calc.memory_recall() == 8` |

    The when steps return nothing: they change the memory of `calc`, and the then step looks into it.
    """),
    exercise('''
    %%ipytest
    # Step 4.5: the steps. Paste what generate printed below this line, then fill it in.
    «⇒"""Memory buttons feature tests."""

    from pytest_bdd import (
        given,
        scenario,
        then,
        when,
    )


    @scenario('calculator_4_5.feature', 'M+ adds up')
    def test_m_adds_up():
        """M+ adds up."""


    @given('a calculator', target_fixture="calc")
    def _():
        """a calculator."""
        return Calculator()


    @when('I press M+ with 3')
    def _(calc):
        """I press M+ with 3."""
        calc.memory_add(3)


    @when('I press M+ with 5')
    def _(calc):
        """I press M+ with 5."""
        calc.memory_add(5)


    @then('MR shows 8')
    def _(calc):
        """MR shows 8."""
        assert calc.memory_recall() == 8»
    ''', name="test_4_5.py"),
    see("""
    lesson_4.py::test_m_adds_up FAILED                                                           [100%]
    ...
    E       AttributeError: 'Calculator' object has no attribute 'memory_add'
    ...
    """, when="red"),
    md("""
    **4. Red**, for the right reason: the scenario is ready, the calculator is not.

    **5. Green.** In the calculator cell, replace the line `# YOUR CODE: ...` with the memory of lesson 3
    (4 spaces in front of `def`):

    ```python
        def __init__(self):
            self.memory = 0

        def memory_add(self, number):
            self.memory = self.memory + number

        def memory_recall(self):
            return self.memory

    ```

    Run the calculator cell and the steps cell again.
    """),
    see("""
    lesson_4.py::test_m_adds_up PASSED                                                           [100%]
    """),
    md("""
    **Check:**
    """),
    code('check("4.5")'),

    # -------------------------------------------------------------------------------------------------- examples
    md("""
    ## More Gherkin: examples to read and run

    No blanks and no check here. Run each pair of cells and compare the feature with its steps.

    ### An error, and a Background

    `Background:` holds the sentences that every scenario of the file starts with. A step can also catch an error
    and hand it to the next step.
    """),
    code('''
    %%writefile dividing.feature
    Feature: Dividing
        Background:
            Given a calculator

        Scenario: Divide two numbers
            When I divide 10 by 4
            Then the result is 2.5

        Scenario: Dividing by zero is refused
            When I divide 10 by 0
            Then I see the message "Cannot divide by zero"
    '''),
    code('''
    class Calculator:
        """A simple calculator class."""

        def divide(self, a, b):
            """Return the division of a by b. Raises ValueError if b is zero."""
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b
    '''),
    code('''
    %%ipytest
    from pytest_bdd import given, parsers, scenarios, then, when

    scenarios("dividing.feature")
    ''' + GIVEN + '''

    @when(parsers.parse("I divide {a:d} by {b:d}"), target_fixture="result")
    def _(calc, a, b):
        try:
            return calc.divide(a, b)
        except ValueError as error:                 # the error is the result of this step
            return error


    @then(parsers.parse("the result is {expected:g}"))
    def _(result, expected):
        assert result == expected


    @then(parsers.parse('I see the message "{message}"'))
    def _(result, message):
        assert str(result) == message
    '''),
    see("""
    lesson_4.py::test_divide_two_numbers PASSED                                                  [ 50%]
    lesson_4.py::test_dividing_by_zero_is_refused PASSED                                         [100%]
    """, when="both"),
    md("""
    ### Tags: run only some scenarios

    A tag (`@smoke`) above a scenario becomes a pytest mark. `-m smoke` runs only the scenarios with that tag;
    `%%ipytest` takes the same options as `pytest` in a terminal. In a project, pytest warns about a mark it does not
    know (`PytestUnknownMarkWarning`): you list your marks in `pytest.ini` (lesson 8).
    """),
    code('''
    %%writefile tags.feature
    Feature: Tags
        @smoke
        Scenario: Add two numbers
            Given a calculator
            When I add 2 and 3
            Then the result is 5

        Scenario: Add many numbers
            Given a calculator
            When I add 1 and 2
            And I add 3 to the result
            Then the result is 6
    '''),
    code('''
    %%ipytest -m smoke
    from pytest_bdd import given, parsers, scenarios, then, when


    class Calculator:
        """A simple calculator class."""

        def add(self, a, b):
            """Return the sum of a and b."""
            return a + b


    scenarios("tags.feature")
    ''' + GIVEN + '''

    @when(parsers.parse("I add {a:d} and {b:d}"), target_fixture="result")
    def _(calc, a, b):
        return calc.add(a, b)


    @when(parsers.parse("I add {b:d} to the result"), target_fixture="result")
    def _(calc, result, b):
        return calc.add(result, b)


    @then(parsers.parse("the result is {expected:d}"))
    def _(result, expected):
        assert result == expected
    '''),
    see("""
    ...1 deselected / 1 selected
    ...
    lesson_4.py::test_add_two_numbers PASSED                                                     [100%]
    """, when="both"),
    md("""
    Remove `-m smoke` from the first line and run the cell again: both scenarios run.

    ### BDD in a project, with files

    In a project, features and steps are files, and the Testing panel of VS Code shows the scenarios:

    | File | Holds |
    |---|---|
    | `features/calculator.feature` | the scenarios, in Gherkin |
    | `tests/test_calculator.py` | `scenarios("../features/calculator.feature")` and the steps |

    In a terminal: `pytest-bdd generate features/calculator.feature > tests/test_calculator.py` writes the Python into
    a file; `pytest --generate-missing --feature features tests` lists the sentences that have no step yet.

    ## What you learned

    | Words | Meaning |
    |---|---|
    | Gherkin | `Feature`, `Scenario`, `Given`, `When`, `Then`, `And`: tests in sentences |
    | step | the Python function of one sentence; pytest-bdd finds it by its text |
    | `target_fixture="calc"` | gives what a step returns a name; later steps ask for it by that name |
    | `pytest-bdd generate` | writes the test functions and empty steps of a feature |
    | `parsers.parse("I add {a:d} and {b:d}")` | one step for every sentence of that form, numbers handed over |
    | `Scenario Outline` + `Examples` | one scenario, one test for every row of the table |

    Next: lesson 5, more tools of pytest: fixtures, numbers with a dot, fakes, files, and unittest.
    """),
]
