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

# ---------------------------------------------------------------------------------------------- lessons 1 and 2, notebooks
# Lessons 1 and 2 are notebooks (tools/notebooks/src/lesson_1.py, lesson_2.py). check("1.3") in the notebook and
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
LESSON_FOLDERS = {"0": "l00_setup", "1": "l01_testing", "2": "l02_tdd", "13": "l13_bonus_do178c"}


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
