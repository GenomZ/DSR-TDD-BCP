"""Lessons 10 to 12 check themselves: typical wrong answers must be refused (for tools/verify.py).

    python tools/notebooks/allure_checks.py

The notebook runs (tools/notebooks/run.py) already prove that every untouched step fails and every solution passes.
Here a test module with a typical mistake is run with real pytest and --alluredir, as a notebook cell would be, and
the check of the step must say [FAIL] with the right hint. Lesson 12's mistakes are made with the helpers
themselves, in a temporary Allure folder.
"""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import allure_kit as A  # noqa: E402

CALCULATOR = '''
import allure
import pytest


class Calculator:
    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
'''

CASE_FILE = "solutions/l12_allure_water_meter/test_12_case_file.py"     # the teacher's, with decorators and charts
PLAIN_CASE_FILE = "solutions/l06_water_meter/test_case_file.py"         # the same tests, without any decorator

# step -> (the tests of the notebook cell, with a typical mistake; a part of the hint the check must give)
WRONG_CELLS = {
    "11.2": ('''
@allure.title("2 and 3 is 5")
@allure.description("The first thing a calculator must do: add two numbers.")
def test_add():
    assert Calculator().add(2, 3) == 5


def test_subtract():                       # forgot the title
    assert Calculator().subtract(10, 5) == 5
''', "fill the blank of @allure.title"),
    "11.3": ('''
@allure.feature("Adding")
def test_add():
    assert Calculator().add(2, 3) == 5


@allure.feature("Subtracting")
def test_subtract():
    assert Calculator().subtract(10, 5) == 5


@allure.feature("Dividing")
@allure.severity(allure.severity_level.NORMAL)          # NORMAL instead of CRITICAL
def test_divide_by_zero():
    with pytest.raises(ValueError):
        Calculator().divide(1, 0)
''', "severity_level.CRITICAL"),
    "11.4": ('''
def test_add():
    with allure.step("Add 2 and 3"):        # one step only: the two blanks were deleted
        result = Calculator().add(2, 3)
    assert result == 5


def test_subtract():
    with allure.step("Check"):
        assert Calculator().subtract(5, 10) == -5
''', "fill the blanks of the two allure.step lines"),
    "11.5": ('''
def test_multiply():
    results = [Calculator().multiply(x, x) for x in range(-5, 6)]
    allure.attach(str(results), name="the results", attachment_type=allure.attachment_type.TEXT)
    allure.attach(str(results), name="x times x", attachment_type=allure.attachment_type.TEXT)    # TEXT, not PNG
    assert min(results) >= 0
''', "attachment_type=allure.attachment_type.PNG"),
}


def _run_cell(module: str, tests: str, folder: Path) -> None:
    """Run tests as the notebook would: a module of that name, pytest with --alluredir into the Allure folder."""
    with tempfile.TemporaryDirectory(prefix="tdd_allure_cell_") as tmp:
        (Path(tmp) / f"{module}.py").write_text(CALCULATOR + tests, encoding="utf-8")
        subprocess.run([sys.executable, "-m", "pytest", f"{module}.py", f"--alluredir={folder / 'allure-results'}",
                        "--clean-alluredir", "-q", "-p", "no:cacheprovider"], cwd=tmp, capture_output=True,
                       env={**os.environ, "PYTEST_ADDOPTS": ""})


def _refused(step: str, hint: str) -> tuple[bool, str]:
    rep = A.check_report(step)
    text = rep.text()
    return (not rep.ok and hint in text), text


def verify(expect: Callable[[bool, str, str], None]) -> None:
    with tempfile.TemporaryDirectory(prefix="tdd_allure_checks_") as tmp:
        old = os.environ.get("TDD_ALLURE_HOME")
        os.environ["TDD_ALLURE_HOME"] = tmp
        try:
            for step, (tests, hint) in WRONG_CELLS.items():
                _run_cell("lesson_11", tests, A.home("11"))
                ok, text = _refused(step, hint)
                expect(ok, f"{step}: a typical mistake should be refused with {hint!r}:\n{text}", "allure checks")
            with contextlib.redirect_stdout(io.StringIO()):
                A.start("12a")
                A.use_case_file(PLAIN_CASE_FILE)                       # 12.2: tests without any decorator
                A.run_case_file()
                A.report(show=False)
            ok, text = _refused("12.2", "@allure.feature")
            expect(ok, f"12.2: a case file without decorators should be refused:\n{text}", "allure checks")
            ok, text = _refused("12.5", "no test with a picture")
            expect(ok, f"12.5: a case file without pictures should be refused:\n{text}", "allure checks")
            with contextlib.redirect_stdout(io.StringIO()):
                A.start("12b")
                A.use_case_file(CASE_FILE)
                A.settings(history="./allure-history.jsonl")
                A.run_case_file(clean=False)                           # 12.8 without --clean-alluredir
                A.report(show=False)
            ok, text = _refused("12.8", "clean=True")
            expect(ok, f"12.8: clean=False should be refused:\n{text}", "allure checks")
            with contextlib.redirect_stdout(io.StringIO()):
                for _ in range(2):                                     # 12.9 with three runs in all, not five
                    A.run_case_file()
                    A.report(show=False)
            ok, text = _refused("12.9", "5 or more needed")
            expect(ok, f"12.9: three runs should be refused:\n{text}", "allure checks")
            with contextlib.redirect_stdout(io.StringIO()):
                A.settings(history=None)                               # the history line taken out again
            ok, text = _refused("12.10", 'A.settings(history="./allure-history.jsonl")')
            expect(ok, f"12.10: settings without historyPath should be refused:\n{text}", "allure checks")
        finally:
            with contextlib.redirect_stdout(io.StringIO()):
                A.use_case_file(A.CASE_FILE)
            if old is None:
                os.environ.pop("TDD_ALLURE_HOME", None)
            else:
                os.environ["TDD_ALLURE_HOME"] = old


if __name__ == "__main__":
    problems = []
    verify(lambda ok, what, group: None if ok else problems.append(what))
    print("\n\n".join(problems) or "ok: every typical mistake is refused")
    sys.exit(1 if problems else 0)
