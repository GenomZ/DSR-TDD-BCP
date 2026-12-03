"""What check.py knows about every step. One Step per exercise folder.

A Mutant is a planted bug: the checker puts it into the (correct) calculator and runs the student's tests again.
They must turn red. A test that stays green did not test anything.
"""

from __future__ import annotations

import ast
from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Mutant:
    file: str            # the file that gets the bug
    old: str             # text of the correct (solution) file ...
    new: str             # ... and the buggy text instead
    what: str            # the bug in plain words; completes "your test notices when ..."
    hint: str            # what to look at when the test stays green


@dataclass(frozen=True)
class Step:
    id: str                                   # "1.3"
    folder: str                               # "l01_testing/step_3"
    title: str
    kind: str = "tests"                       # tests | script | catch (catch: a named test must be red)
    main: str = ""                            # the file that is run, default test_<id>.py
    given: tuple[str, ...] = ()               # files the student does not change; the check uses the originals
    hints: dict[str, str] = field(default_factory=dict)       # test name -> hint when it is red
    mutants: tuple[Mutant, ...] = ()
    hidden: str = ""                          # extra tests the checker adds (students do not see them)
    hidden_hint: str = ""
    hidden_what: str = "it also works for other numbers"
    prints: str = ""                          # kind "script": the lines the script must print
    red_test: str = ""                        # kind "catch": the test that must be red on the shipped code ...
    fix: tuple[str, str, str] | None = None   # ... and green after this (file, old, new)
    fix_what: str = "the same test is green on a correct calculator"
    shared: tuple[str, ...] = ()              # files of the lesson folder (not the step) the tests import
    # (ok, what, hint) for other properties. Gets the step folder, or {cell name: text} for a notebook step.
    extra: Callable[..., list[tuple[bool, str, str]]] | None = None
    # Notebook steps only. fill: tests the student writes from an empty function, {test name: hint while it is still
    # empty} (an empty test is green, so it gets a [FAIL] of its own). runner: "call" runs the test functions
    # directly (fast); "pytest" writes the cells as files and runs pytest on them, for fixtures and pytest-bdd.
    fill: dict[str, str] = field(default_factory=dict)
    runner: str = "call"

    @property
    def number(self) -> str:
        return self.id.replace(".", "_")

    @property
    def run(self) -> str:
        return self.main or f"test_{self.number}.py"


def _calc(step: str) -> str:
    return f"calculator_{step}.py"


def _subtract_is_one_line(cells: dict[str, str]) -> list[tuple[bool, str, str]]:
    """Step 2.6 (a notebook step, so it gets {cell name: text}): after the docstring, subtract holds a single return."""
    tree = ast.parse(cells[_calc("2_6")])
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "subtract":
            body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            ok = len(body) == 1 and isinstance(body[0], ast.Return)
            return [(ok, "subtract is tidy: one return line",
                     "delete the four lines below the docstring and write one line: return a - b")]
    return [(False, "subtract is still there", "the method subtract is gone; python check.py --reset 2.6 brings it back")]


NEXT = "read the line that starts with E in the red test: left is what came out, right is what you typed"

STEPS: tuple[Step, ...] = (
    # ------------------------------------------------------------------------------------------ lesson 0
    Step("0.1", "l00_setup/step_1", "One green and one red test",
         hints={"test_this_one_is_red": "2 + 2 is 4: change the number on the right"}),
)

# ---------------------------------------------------------------------------------------------- lessons 1 to 5, notebooks
# Lessons 1 to 5 are notebooks (tools/notebooks/src/lesson_1.py to lesson_5.py). check("1.3") in the notebook and
# python check.py 1.3 check them with tools/notebook_kit.py, by the same rules. A "file" here is the name of a cell
# ("calculator_1_3.py", "test_1_3.py"); the folder only names the step.
NOTEBOOK_STEPS: tuple[Step, ...] = (
    # ------------------------------------------------------------------------------------------ lesson 1
    Step("1.2", "l01_testing/step_2", "Let Python check", kind="script", main="assert_1_2.py",
         given=(_calc("1_2"),), prints="All asserts are true."),
    Step("1.3", "l01_testing/step_3", "Your first test functions", given=(_calc("1_3"),),
         hints={"test_add": "2 + 3 is 5", "test_subtract": "10 - 5 is 5"},
         mutants=(
             Mutant(_calc("1_3"), "return a + b", "return a * b", "add multiplies instead",
                    "type the number 5 in test_add, not a call of the calculator"),
             Mutant(_calc("1_3"), "return a - b", "return a + b", "subtract adds instead",
                    "type the number 5 in test_subtract, not a call of the calculator"),
         )),
    Step("1.4", "l01_testing/step_4", "Read a red test", given=("test_1_4.py",),
         hints={"test_subtract": "10 - 5 must give 5 but gave -5: in the calculator cell of step 1.4 the two letters "
                                 "are swapped. Run that cell again after the change",
                "test_add": "add was fine: only change the return line of subtract"},
         hidden="def test_hidden():\n    assert Calculator().subtract(5, 10) == -5\n",
         hidden_hint="subtract must work for all numbers: return a - b"),
    Step("1.5", "l01_testing/step_5", "Arrange, Act, Assert", given=(_calc("1_5"),),
         hints={"test_multiply": "copy the three lines of test_add and change add to multiply, 2 to 3, 3 to 7, 5 to 21"},
         mutants=(
             Mutant(_calc("1_5"), "return a * b", "return a + b", "multiply adds instead",
                    "the Act line must be calc.multiply(3, 7) and the Assert line must compare with the number 21"),
         )),
    Step("1.6", "l01_testing/step_6", "Edge cases", given=(_calc("1_6"),),
         hints={"test_add_zeros": "0 + 0 is 0", "test_add_negative_numbers": "-5 + -5 is -10, with the minus sign",
                "test_add_huge_numbers": "999999999 + 1 is 1000000000 (a 1 and nine zeros)"},
         mutants=(
             Mutant(_calc("1_6"), "return a + b", "return a + b or 1", "add never gives 0",
                    "test_add_zeros must compare with the number 0"),
             Mutant(_calc("1_6"), "return a + b", "return abs(a) + abs(b)", "add forgets the minus signs",
                    "test_add_negative_numbers must compare with the number -10"),
             Mutant(_calc("1_6"), "return a + b", "return min(a + b, 999999999)", "add stops counting at 999999999",
                    "test_add_huge_numbers must compare with the number 1000000000"),
         )),
    Step("1.7", "l01_testing/step_7", "Catch the bug", kind="catch", given=(_calc("1_7"),),
         red_test="test_multiply_by_a_negative_number",
         hints={"test_multiply_by_a_negative_number":
                "use the numbers from the table: 3 times -2, and a correct calculator gives -6"},
         fix=(_calc("1_7"),
              "        total = 0\n        for _ in range(b):\n            total = total + a\n        return total\n",
              "        return a * b\n")),

    # ------------------------------------------------------------------------------------------ lesson 2
    Step("2.1", "l02_tdd/step_1", "Red, green: add", given=("test_2_1.py",),
         hints={"test_add": "in the calculator cell, replace None with a + b, and run that cell again"},
         hidden="def test_hidden():\n    assert Calculator().add(-1, 1) == 0\n    assert Calculator().add(10, 20) == 30\n",
         hidden_hint="add must work for all numbers, not only for 2 and 3: a + b"),
    Step("2.2", "l02_tdd/step_2", "Red, green: subtract", given=("test_2_2.py",),
         hints={"test_subtract": "in the calculator cell, replace None with a - b, and run that cell again",
                "test_subtract_below_zero": "5 - 10 is -5: the order is a - b"},
         hidden="def test_hidden():\n    assert Calculator().subtract(-1, 1) == -2\n",
         hidden_hint="subtract must work for all numbers: a - b"),
    Step("2.3", "l02_tdd/step_3", "One test is not enough",
         hints={"test_multiply_other_numbers": "the test must compare with 21; then replace the 6 in multiply with a * b"},
         mutants=(
             Mutant(_calc("2_3"), "return a * b", "return 6", "multiply cheats and always gives 6",
                    "test_multiply_other_numbers must compare with the number 21"),
         ),
         hidden="def test_hidden():\n    assert Calculator().multiply(-1, 1) == -1\n    assert Calculator().multiply(5, 0) == 0\n",
         hidden_hint="multiply must work for all numbers: a * b"),
    Step("2.4", "l02_tdd/step_4", "You write the tests first",
         hints={"test_divide": "10 divided by 2 is 5; then replace None in divide with a / b",
                "test_divide_with_a_remainder": "5 divided by 2 is 2.5 (with a dot); the code is a / b with ONE slash"},
         mutants=(
             Mutant(_calc("2_4"), "return a / b", "return a * b", "divide multiplies instead",
                    "test_divide must compare with the number 5"),
             Mutant(_calc("2_4"), "return a / b", "return a // b", "divide throws away what is after the dot",
                    "test_divide_with_a_remainder must compare with the number 2.5"),
         ),
         hidden="def test_hidden():\n    assert Calculator().divide(-6, 3) == -2\n",
         hidden_hint="divide must work for all numbers: a / b"),
    Step("2.5", "l02_tdd/step_5", "Expect an error",
         hints={"test_divide": "10 / 2 must still work: the condition is b == 0 (two equal signs)",
                "test_divide_by_zero": "the test needs ValueError, the code needs the condition b == 0"},
         mutants=(
             Mutant(_calc("2_5"), "if b == 0:", "if False:", "divide forgets to check for zero",
                    "type ValueError in the test, exactly as in the table"),
         ),
         hidden="def test_hidden():\n    with pytest.raises(ValueError, match='Cannot divide by zero'):\n"
                "        Calculator().divide(-3, 0)\n    assert Calculator().divide(0, 5) == 0\n",
         hidden_hint="only b may not be zero: 0 divided by 5 is fine. The condition is b == 0"),
    Step("2.6", "l02_tdd/step_6", "Refactor", given=("test_2_6.py",),
         hints={name: "tidying must not change the result: the one line is return a - b" for name in
                ("test_subtract", "test_subtract_below_zero", "test_subtract_negative_numbers")},
         extra=_subtract_is_one_line),
    Step("2.7", "l02_tdd/step_7", "The whole cycle",
         hints={"test_power": "2 * 2 * 2 is 8; in power, replace None with a ** b",
                "test_power_of_zero": "any number to the power of 0 is 1; in power, replace None with a ** b"},
         mutants=(
             Mutant(_calc("2_7"), "return a ** b", "return a * b", "power only multiplies",
                    "test_power must compare with the number 8"),
             Mutant(_calc("2_7"), "return a ** b", "return a ** b if b else 0", "power of zero gives 0",
                    "test_power_of_zero must compare with the number 1"),
         ),
         hidden="def test_hidden():\n    assert Calculator().power(3, 2) == 9\n",
         hidden_hint="power must work for all numbers: a ** b"),

    # ------------------------------------------------------------------------------------------ lesson 3, a test list
    # Every step hands out an empty test (fill): an empty test is green, so it gets a [FAIL] of its own.
    Step("3.1", "l03_test_list/step_1", "The first test of the list",
         fill={"test_memory_starts_at_zero": "replace the line # YOUR CODE with two lines: calc = Calculator() and "
                                             "assert calc.memory_recall() == 0"},
         hints={"test_memory_starts_at_zero": "a new calculator must give 0: in the calculator cell, self.memory = 0 "
                                              "instead of None. Run that cell again"},
         mutants=(
             Mutant(_calc("3_1"), "self.memory = 0", "self.memory = None", "a new memory holds nothing (None)",
                    "the test must end with: assert calc.memory_recall() == 0"),
         )),
    Step("3.2", "l03_test_list/step_2", "M+: the simplest code that works",
         fill={"test_memory_add": "replace the line # YOUR CODE with the three lines of the table: calc = Calculator(), "
                                  "calc.memory_add(5), assert calc.memory_recall() == 5"},
         hints={"test_memory_add": "M+ 5 must leave 5 in the memory: in memory_add, replace pass with "
                                   "self.memory = number",
                "test_memory_starts_at_zero": "this test was green in step 3.1: is self.memory = 0 still in __init__?"},
         mutants=(
             Mutant(_calc("3_2"), "self.memory = number", "pass", "M+ does nothing",
                    "after calc.memory_add(5), the test must check: assert calc.memory_recall() == 5"),
         ),
         hidden="def test_hidden():\n    calc = Calculator()\n    calc.memory_add(7)\n    assert calc.memory_recall() == 7\n",
         hidden_hint="M+ must work for every number: self.memory = number"),
    Step("3.3", "l03_test_list/step_3", "M+ twice: the next test forces the real code",
         fill={"test_memory_add_adds_up": "four lines: calc = Calculator(), calc.memory_add(5), calc.memory_add(3), "
                                          "assert calc.memory_recall() == 8"},
         hints={"test_memory_add_adds_up": "the memory must keep what was there: self.memory = self.memory + number",
                "test_memory_add": "M+ 5 on a new calculator must still give 5: self.memory = self.memory + number"},
         mutants=(
             Mutant(_calc("3_3"), "self.memory = self.memory + number", "self.memory = number",
                    "M+ forgets what was in the memory", "M+ 5, then M+ 3, then check that MR gives 8"),
         ),
         hidden="def test_hidden():\n    calc = Calculator()\n    for n in (1, 2, 3):\n        calc.memory_add(n)\n"
                "    assert calc.memory_recall() == 6\n",
         hidden_hint="M+ adds to what is there: self.memory = self.memory + number"),
    Step("3.4", "l03_test_list/step_4", "M-: red, because the method is missing",
         fill={"test_memory_subtract": "four lines: calc = Calculator(), calc.memory_add(10), calc.memory_subtract(4), "
                                       "assert calc.memory_recall() == 6"},
         hints={"test_memory_subtract": "write the method memory_subtract into the calculator cell (see the box "
                                        "under the red test), then run that cell again"},
         mutants=(
             Mutant(_calc("3_4"), "self.memory = self.memory - number", "self.memory = self.memory + number",
                    "M- adds instead", "M+ 10, M- 4, then check that MR gives 6"),
         ),
         hidden="def test_hidden():\n    calc = Calculator()\n    calc.memory_subtract(5)\n    assert calc.memory_recall() == -5\n",
         hidden_hint="M- takes the number away from what is there: self.memory = self.memory - number"),
    Step("3.5", "l03_test_list/step_5", "MC, on your own",
         fill={"test_memory_clear": "four lines: calc = Calculator(), calc.memory_add(7), calc.memory_clear(), "
                                    "assert calc.memory_recall() == 0"},
         hints={"test_memory_clear": "write the method memory_clear into the calculator cell: def memory_clear(self): "
                                     "and inside it self.memory = 0. Run that cell again"},
         mutants=(
             Mutant(_calc("3_5"), '"""MC: set the memory back to 0."""\n        self.memory = 0',
                    '"""MC: set the memory back to 0."""\n        pass', "MC does nothing",
                    "M+ 7, then MC, then check that MR gives 0"),
         ),
         hidden="def test_hidden():\n    calc = Calculator()\n    calc.memory_add(3)\n    calc.memory_clear()\n"
                "    calc.memory_add(2)\n    assert calc.memory_recall() == 2\n",
         hidden_hint="MC sets the memory to 0, and M+ still works after it"),
    Step("3.6", "l03_test_list/step_6", "A test from the list finds a real bug",
         fill={"test_each_calculator_has_its_own_history": "four lines: first = Calculator(), second = Calculator(), "
                                                           "first.add(2, 3), assert second.history == []"},
         hints={name: "delete the line history = [] from the class, write self.history = [] in __init__, then run "
                      "the calculator cell and the tests cell again"
                for name in ("test_each_calculator_has_its_own_history", "test_history_remembers_results")},
         mutants=(
             Mutant(_calc("3_6"),
                    'def __init__(self):\n        """Runs once for every new calculator, when you write Calculator()."""\n'
                    '        self.memory = 0\n        self.history = []',
                    'history = []\n\n    def __init__(self):\n        """Runs once for every new calculator, when you '
                    'write Calculator()."""\n        self.memory = 0',
                    "all calculators share one history (the bug)",
                    "make two calculators, add with the first one, and check that the history of the second one "
                    "is still []"),
         ),
         hidden="def test_hidden():\n    calc = Calculator()\n    calc.add(1, 1)\n    calc.add(2, 2)\n"
                "    assert calc.history == [2, 4]\n",
         hidden_hint="the history is still a list that add appends to: self.history = []"),

    # ------------------------------------------------------------------------------------------ lesson 4, BDD
    # runner="pytest": the cells become calculator_4_1.py, calculator_4_1.feature and test_4_1.py in a temporary
    # folder, and pytest-bdd runs them as in a project.
    Step("4.1", "l04_bdd/step_1", "From a sentence to a test", runner="pytest",
         given=("calculator_4_1.feature", _calc("4_1")),
         hints={"test_add_two_numbers": "the sentence of @then must be exactly the Then sentence of the feature, "
                                        "the result is 5, and the assert compares with 5"},
         mutants=(
             Mutant(_calc("4_1"), "return a + b", "return a * b", "add multiplies instead",
                    "the then step must check: assert result == 5"),
         )),
    Step("4.2", "l04_bdd/step_2", "Let pytest-bdd write the Python", runner="pytest",
         given=("calculator_4_2.feature", _calc("4_2")),
         hints={"test_multiply_two_numbers": "make the steps as in the table: target_fixture in @given and @when, "
                                             "calc and result in the brackets, no raise NotImplementedError left"},
         mutants=(
             Mutant(_calc("4_2"), "return a * b", "return a + b", "multiply adds instead",
                    "the then step must check: assert result == 21"),
         )),
    Step("4.3", "l04_bdd/step_3", "Numbers in sentences", runner="pytest",
         given=("calculator_4_3.feature", _calc("4_3")),
         hints={name: "use the numbers from the sentence: calc.add(a, b), and assert result == expected"
                for name in ("test_add_two_numbers", "test_add_a_negative_number", "test_add_zeros")},
         mutants=(
             Mutant(_calc("4_3"), "return a + b", "return abs(a) + abs(b)", "add forgets the minus signs",
                    "the then step must compare with the number from the sentence: assert result == expected"),
             Mutant(_calc("4_3"), "return a + b", "return a + b or 1", "add never gives 0",
                    "the then step must compare with the number from the sentence: assert result == expected"),
         )),
    Step("4.4", "l04_bdd/step_4", "One scenario, many examples", runner="pytest",
         given=("test_4_4.py", _calc("4_4")),
         hints={"test_multiply_two_numbers": "check your new rows of the table: 0 times 5 is 0, -2 times 4 is -8. "
                                             "Run the feature cell again, then the steps cell"},
         mutants=(
             Mutant(_calc("4_4"), "return a * b", "return abs(a * b)", "multiply forgets the minus sign",
                    "add the row | -2 | 4 | -8 | to the table"),
             Mutant(_calc("4_4"), "return a * b", "return a * b or 1", "multiply never gives 0",
                    "add the row | 0 | 5 | 0 | to the table"),
         )),
    Step("4.5", "l04_bdd/step_5", "BDD first: a new wish of the customer", runner="pytest",
         given=("calculator_4_5.feature",),
         hints={"no tests": "copy everything generate printed (below the $ line) into the steps cell, below its "
                            "first line, and run that cell",
                "test_m_adds_up": "fill in the steps as in the table, then write the memory into the calculator cell "
                                  "and run both cells again"},
         mutants=(
             Mutant(_calc("4_5"), "self.memory = self.memory + number", "self.memory = number",
                    "M+ forgets what was in the memory", "the then step must check: assert calc.memory_recall() == 8"),
         )),

    # ------------------------------------------------------------------------------------------ lesson 5, advanced
    # runner="pytest": fixtures (calc, capsys, monkeypatch, tmp_path) only exist while pytest runs.
    Step("5.1", "l05_advanced/step_1", "Fixtures: a new calculator for every test", runner="pytest",
         given=(_calc("5_1"),),
         hints={"test_memory_starts_at_zero": "ask for the fixture, def test_memory_starts_at_zero(calc):, and a new "
                                              "memory holds 0"},
         mutants=(
             Mutant(_calc("5_1"), "self.memory = 0", "self.memory = 5", "a new calculator starts with 5 in its memory",
                    "the test must check: assert calc.memory_recall() == 0"),
         )),
    Step("5.2", "l05_advanced/step_2", "Numbers with a dot: pytest.approx", runner="pytest",
         given=(_calc("5_2"),),
         hints={"test_add_tenths": "pytest.approx(0.3)", "test_divide_by_three": "pytest.approx(0.333, rel=0.01)"},
         mutants=(
             Mutant(_calc("5_2"), "return a + b", "return round(a + b)", "add rounds to whole numbers",
                    "the first test must compare with pytest.approx(0.3)"),
             Mutant(_calc("5_2"), "return a / b", "return round(a / b, 1)", "divide rounds to one decimal",
                    "rel=0.01 means 1%: a wider tolerance lets 0.3 pass for 0.333"),
         )),
    Step("5.3", "l05_advanced/step_3", "The right error, with the right message", runner="pytest",
         given=(_calc("5_3"),),
         hints={"test_divide_by_zero": 'match="Cannot divide by zero", exactly as in the calculator'},
         mutants=(
             Mutant(_calc("5_3"), 'raise ValueError("Cannot divide by zero")', 'raise ValueError("Error 17")',
                    "divide gives a message nobody understands", 'match= must hold the message: "Cannot divide by zero"'),
         )),
    Step("5.4", "l05_advanced/step_4", "Test what is printed: capsys", runner="pytest",
         given=(_calc("5_4"),),
         hints={"test_show": 'show(5) prints = 5 and a line break: "= 5\\n" (with the quotes)'},
         mutants=(
             Mutant(_calc("5_4"), 'print(f"= {number}")', 'print(f"= {number + 1}")', "show prints a wrong number",
                    'compare the printed text with exactly "= 5\\n"'),
         )),
    Step("5.5", "l05_advanced/step_5", "A fake instead of the internet: monkeypatch", runner="pytest",
         given=(_calc("5_5"),),
         hints={"test_convert": 'replace the method "rate" (in quotes); 10 euro at a rate of 4 are 40'},
         mutants=(
             Mutant(_calc("5_5"), "return amount * self.rate(currency)", "return amount / self.rate(currency)",
                    "convert divides by the rate", "10 times the fake rate 4 is 40"),
         )),
    Step("5.6", "l05_advanced/step_6", "A fake that remembers: Mock", runner="pytest",
         given=(_calc("5_6"),),
         hints={"test_convert_asks_for_the_currency": 'convert(10, "EUR") must ask for "EUR"'},
         mutants=(
             Mutant(_calc("5_6"), "self.rate(currency)", 'self.rate("USD")', "convert always asks for dollars",
                    'assert_called_once_with("EUR")'),
         )),
    Step("5.7", "l05_advanced/step_7", "Files, without a mess: tmp_path", runner="pytest",
         given=(_calc("5_7"),),
         hints={"test_save_memory": 'after M+ 42 the file holds the text "42" (with the quotes)'},
         mutants=(
             Mutant(_calc("5_7"), "path.write_text(str(self.memory))", 'path.write_text("0")',
                    "save_memory always writes 0", 'compare what the file holds with "42"'),
         )),
    Step("5.8", "l05_advanced/step_8", "unittest: the other way to write tests", runner="pytest",
         given=(_calc("5_8"),),
         hints={"test_subtract": "10 - 5 is 5", "test_divide_by_zero": "self.assertRaises(ValueError)"},
         mutants=(
             Mutant(_calc("5_8"), "return a - b", "return a + b", "subtract adds instead",
                    "assertEqual(self.calc.subtract(10, 5), 5)"),
             Mutant(_calc("5_8"), "if b == 0:", "if False:", "divide forgets to check for zero",
                    "assertRaises(ValueError): the exact error, not Exception"),
         )),
)

STEPS += (
    # ------------------------------------------------------------------------------------------ bonus lesson 13
    Step("13.1", "l13_bonus_do178c/step_1", "Trace tests to requirements",
         given=(_calc("13_1"), "requirements_13_1.py"),
         hints={"test_every_requirement_has_a_test": "read requirements_13_1.py: each REQ must appear once in trace()"},
         hidden="from test_13_1 import trace\n\ndef test_hidden():\n    assert trace() == {'test_divide': 'REQ-1', "
                "'test_divide_negative_number': 'REQ-2', 'test_divide_by_zero': 'REQ-3'}\n",
         hidden_what="every test points to the right requirement",
         hidden_hint="REQ-2 is about negative numbers, REQ-3 is about zero"),
    Step("13.2", "l13_bonus_do178c/step_2", "Find the gap",
         given=(_calc("13_2"), "requirements_13_2.py"),
         hints={"test_every_requirement_has_a_test": "in trace(), replace None with \"REQ-3\" (with the quotes)",
                "test_divide_by_zero": "REQ-3 names the error: ValueError"},
         hidden="from test_13_2 import trace\n\ndef test_hidden():\n    assert trace()['test_divide_by_zero'] == 'REQ-3'\n"
                "    assert trace()['test_divide_negative_number'] == 'REQ-2'\n",
         hidden_what="every test points to the right requirement",
         hidden_hint="only change the None in trace(), to \"REQ-3\"",
         mutants=(
             Mutant(_calc("13_2"), "if b == 0:", "if False:", "divide forgets to check for zero",
                    "type ValueError in test_divide_by_zero, exactly as in REQ-3"),
         )),
    Step("13.3", "l13_bonus_do178c/step_3", "Statement and decision coverage", given=(_calc("13_3"),),
         hints={"test_divide_by_zero": "divide 10 by 0 and expect 0: both blanks are 0"},
         mutants=(
             Mutant(_calc("13_3"), "result = 0", "result = 1", "the result for b = 0 is wrong",
                    "both blanks of test_divide_by_zero are 0"),
         )),
    Step("13.4", "l13_bonus_do178c/step_4", "Every condition matters (MC/DC)", given=("warning_13_4.py",),
         hints={"test_slow_matters": "the last row must be like row 2, but with slow = True: (True, False, True, True)",
                "test_the_warning_is_right_in_every_row": "wheels up and slow: the warning (the last value) is True",
                "test_gear_up_matters": "only change the last row",
                "test_low_matters": "only change the last row"},
         mutants=(
             Mutant("warning_13_4.py", "gear_up and (low or slow)", "gear_up and low", "the warning forgets slow",
                    "the last row must be (True, False, True, True)"),
             Mutant("warning_13_4.py", "gear_up and (low or slow)", "low or slow", "the warning forgets the wheels",
                    "leave the third row as it was"),
         )),
)

# Lesson 6, the water meter, has no steps: students write their own tests. python check.py 6 runs them on the meter
# and on a perfect one (tools/meter_check.py).
STEPS = tuple(sorted(STEPS, key=lambda s: tuple(int(x) for x in s.id.split("."))))

ALL_STEPS = tuple(sorted(STEPS + NOTEBOOK_STEPS, key=lambda s: tuple(int(x) for x in s.id.split("."))))
BY_ID = {s.id: s for s in ALL_STEPS}
LESSON_FOLDERS = {"0": "l00_setup", "1": "l01_testing", "2": "l02_tdd", "3": "l03_test_list", "4": "l04_bdd",
                  "5": "l05_advanced", "13": "l13_bonus_do178c"}


def find(name: str) -> list[Step]:
    """'1.3' -> that step; '1' -> all steps of lesson 1; a file path -> the step it belongs to (a notebook: all its
    steps)."""
    name = name.strip().replace("\\", "/")
    if name in BY_ID:
        return [BY_ID[name]]
    if name in LESSON_FOLDERS:
        return [s for s in ALL_STEPS if s.id.split(".")[0] == name]
    parts = name.split("/")
    if name.endswith(".ipynb"):
        return [s for s in NOTEBOOK_STEPS if s.folder.split("/")[0] in parts]
    return [s for s in STEPS if s.folder.split("/")[0] in parts and s.folder.split("/")[1] in parts]
