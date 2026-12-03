"""The helpers inside the notebooks of lessons 1 to 5 (the calculator).

    start("lesson_1")    first cell: from now on a cell that starts with %%ipytest runs pytest on the tests in it
    check("1.3")         after each step: [PASS] / [FAIL] with a hint, the same rules as python check.py for .py steps
    generate("x.feature")  lesson 4: what the command pytest-bdd generate x.feature prints

How the check works: it takes the cells of the step as you last RAN them (IPython keeps a history), runs them again
on its own, away from your notebook, and then plants bugs in a correct calculator. Your tests must turn red on every
bug. Cells the student must not change ("given") are always taken from the original. Steps with runner="pytest"
(fixtures, pytest-bdd) are written as files into a temporary folder and run by pytest itself: a cell that starts
with %%writefile x.feature becomes the file x.feature there.

python check.py 1.3 in a terminal does the same with the SAVED notebook: check_saved(). The notebooks themselves
are built by tools/notebooks/nb.py from tools/notebooks/src/lesson_1.py to lesson_5.py.
"""

from __future__ import annotations

import ast
import contextlib
import functools
import io
import json
import os
import re
import sys
import tokenize
import traceback
from pathlib import Path

import checker
import steps
from steps import Step

TOOLS = Path(__file__).resolve().parent
NOTEBOOKS = {"l01_testing": "lesson_1", "l02_tdd": "lesson_2", "l03_test_list": "lesson_3", "l04_bdd": "lesson_4",
             "l05_advanced": "lesson_5"}                                          # lesson folder -> notebook NAME
MAGIC = "%%ipytest"
WRITEFILE = "%%writefile"
# -W: pytest warns that pytest-bdd was imported before it could rewrite its asserts (the second run in a kernel)
PYTEST_OPTIONS = ["-o", "addopts=", "-v", "--no-header", "-p", "no:cacheprovider", "--color=yes",
                  "-W", "ignore::pytest.PytestAssertRewriteWarning"]


class Report(checker.Report):
    """The [PASS] / [FAIL] lines of one step, with the advice of a notebook at the end."""

    again = "run that cell again (Shift+Enter), then this check."

    def text(self) -> str:
        end = "  All done. Go on to the next step." if self.ok else f"  Not finished yet. Fix the first [FAIL], {self.again}"
        return "\n".join([*self.lines, end])


def _why(step: Step, name: str, reason: str) -> str:
    """The hint for a red test. When it stopped with an error, not with a wrong number, say which error too."""
    hint = step.hints.get(name, "")
    if not hint or reason.startswith(("assert", "AssertionError")):
        return hint or reason
    return f"{hint} (it stopped with {reason})"


# ------------------------------------------------------------------------------------------ inside the notebook
def start(name: str) -> None:
    """Make %%ipytest cells run pytest. The tests then show up as lesson_1.py::test_add PASSED."""
    try:
        import ipytest
        import ipytest._impl as impl
        import pytest
        from IPython import get_ipython
    except ImportError as exc:
        print(f"[FAIL] {exc.name} is not installed in the Python of this notebook:")
        print(f"       {sys.executable}")
        print("       Hint: top right of the notebook, Select Kernel, choose the one with .venv (lesson 0, part B).")
        return
    home = os.environ.get("TDD_NOTEBOOK_HOME")
    if home:                                 # tools/notebooks/run.py: files the cells write go there, not to lessons/
        Path(home).mkdir(parents=True, exist_ok=True)
        os.chdir(home)
    module = Path.cwd() / f"{name}.py"
    if module.is_file() and module.stat().st_size == 0:
        module.unlink()                      # left behind by a kernel that was stopped in the middle of a test run
    if hasattr(impl, "random_module_path"):  # without this, pytest calls the notebook t_3fa9c1....py
        impl.random_module_path._filename = module.name
    ipytest.autoconfig(addopts=PYTEST_OPTIONS)
    shell = get_ipython()
    if shell is not None:
        shell.user_ns["pytest"] = pytest
    _connect_bdd(shell)
    print("Ready. Run the cells from top to bottom: click into a cell, press Shift+Enter.")


class _NotebookSettings:
    """What pytest-bdd asks pytest's settings while a cell defines scenarios, before pytest runs (see _connect_bdd)."""

    notebook_stand_in = True

    @property
    def rootpath(self) -> Path:
        return Path.cwd()

    def getini(self, name: str) -> str:
        return "." if name == "bdd_features_base_dir" else ""     # feature files: next to the notebook

    class hook:                                                    # noqa: N801  (pytest's name)
        @staticmethod
        def pytest_bdd_apply_tag(tag, function):                   # @smoke in a feature: the mark pytest.mark.smoke
            import pytest
            return getattr(pytest.mark, tag)(function)


def _forget_steps(info) -> None:
    """Before a %%ipytest cell runs: forget the pytest-bdd steps of earlier cells (see _connect_bdd)."""
    from IPython import get_ipython
    shell = get_ipython()
    if shell is not None and (getattr(info, "raw_cell", "") or "").lstrip().startswith(MAGIC):
        for name in [n for n in shell.user_ns if n.startswith("pytestbdd_")]:
            del shell.user_ns[name]


def _connect_bdd(shell) -> None:
    """pytest-bdd in notebook cells (lesson 4).

    scenarios("x.feature") and @scenario read pytest's settings (where are the feature files? what is a tag?) at the
    moment the cell runs. In a .py file pytest is already running then; in a notebook pytest only runs after the cell,
    so they would stop with IndexError. This puts a stand-in for the settings at the bottom of pytest-bdd's list:
    feature files are found next to the notebook, tags become marks. A real pytest run puts its own on top.

    pytest-bdd also keeps every step function in the notebook's names. ipytest forgets old test functions before each
    %%ipytest cell; _forget_steps does the same for steps, so a cell runs only its own steps, like a .py file.
    """
    try:
        from pytest_bdd.utils import CONFIG_STACK
    except ImportError:
        return
    if not any(getattr(c, "notebook_stand_in", False) for c in CONFIG_STACK):
        CONFIG_STACK.insert(0, _NotebookSettings())
    if shell is not None and _forget_steps not in shell.events.callbacks["pre_run_cell"]:
        shell.events.register("pre_run_cell", _forget_steps)


def generate(*features: str) -> None:
    """Lesson 4: print what the command pytest-bdd generate prints for these feature files: a test function for
    every scenario and an empty step function for every sentence. The files are found next to the notebook."""
    print("$ pytest-bdd generate " + " ".join(features))
    missing = [f for f in features if not Path(f).is_file()]
    if missing:
        print(f"[FAIL] {missing[0]} is not there yet.")
        print("       Hint: run the cell above that starts with %%writefile, then this one.")
        return
    from pytest_bdd.generation import generate_code, parse_feature_files
    found, scenarios, step_list = parse_feature_files(list(features))
    print(generate_code(found, scenarios, step_list).rstrip())


def check(step_id: str, folder: str = "lessons") -> None:
    """Print the check of one step: for a notebook step the cells as they were last run in this notebook, for a
    file step (such as 0.1) its saved files, the same as python check.py 0.1. folder="solutions" checks the answer."""
    step = steps.BY_ID.get(str(step_id))
    if step is None:
        print(f"There is no step {step_id}. Did you type the number as in the cell above?")
    elif is_notebook_step(step):
        print(report(step, history()).text())
    else:
        print(checker.check_step(step, TOOLS.parent / folder).text())


def terminal(command: str) -> None:
    """Run a command in the class folder, as if it was typed in a terminal there, and print what it prints.
    python, pytest and pip mean the Python of this notebook, so the class environment is used."""
    import os
    import shlex
    import subprocess
    args = shlex.split(command)
    if args and args[0] == "python":
        args[0] = sys.executable
    elif args and args[0] in ("pytest", "pip"):
        args = [sys.executable, "-m", *args]
    print(f"$ {command}")
    done = subprocess.run(args, cwd=TOOLS.parent, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env={**os.environ, "PYTHONUTF8": "1", "PYTEST_ADDOPTS": "-p no:cacheprovider"})
    print((done.stdout + done.stderr).rstrip())


def history() -> list[str]:
    """The text of every cell run in this notebook since the kernel started, oldest first."""
    from IPython import get_ipython
    shell = get_ipython()
    return list(shell.history_manager.input_hist_raw) if shell is not None else []


# ------------------------------------------------------------------------------------------ the cells of a step
def is_notebook_step(step: Step) -> bool:
    return step in steps.NOTEBOOK_STEPS


def _nb():
    folder = str(TOOLS / "notebooks")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import nb
    return nb


@functools.lru_cache(maxsize=None)
def _named_cells(lesson: str) -> dict[str, tuple[str, str]]:
    return _nb().named_cells(lesson, NOTEBOOKS[lesson])


def originals(step: Step) -> dict[str, tuple[str, str]]:
    """{cell name: (student text, solution text)} of the named cells of one step, in notebook order. A name is the
    file the cell stands for: calculator_4_1.py, test_4_1.py, calculator_4_1.feature."""
    lesson = step.folder.split("/")[0]
    return {n: t for n, t in _named_cells(lesson).items() if n.rpartition(".")[0].endswith(f"_{step.number}")}


def body(text: str) -> str:
    """A cell without its first line when that is %%ipytest (also %%ipytest -k add) or %%writefile x.feature, ending
    with one newline."""
    lines = text.splitlines()
    if lines and lines[0].strip().startswith((MAGIC, WRITEFILE)):
        lines = lines[1:]
    return "\n".join(lines).rstrip() + "\n"


def marker(text: str) -> str:
    """The first line of a cell of a step, '# Step 1.3: your tests'. The check finds the cell by it."""
    return next((ln.strip() for ln in body(text).splitlines() if ln.strip()), "")


def label(text: str) -> str:
    return marker(text).lstrip("# ").strip() or "this cell"


def last_run(history: list[str], original: str) -> str | None:
    """The newest cell in the history that starts with the same marker line as the original."""
    wanted = marker(original)
    for text in reversed(history):
        if marker(text) == wanted:
            return text
    return None


def _same(a: str, b: str) -> bool:
    def norm(t: str) -> list[str]:
        return [ln.rstrip() for ln in body(t).splitlines() if ln.strip()]
    return norm(a) == norm(b)


# ------------------------------------------------------------------------------------------ the check
def report(step: Step, history: list[str]) -> Report:
    """Check one step against a cell history (from the kernel, or the code cells of a saved notebook)."""
    rep = Report(step)
    cells = originals(step)                                  # {name: (student text, solution text)}
    texts: dict[str, str] = {}
    offsets: dict[str, int] = {}
    for name, (student, _) in cells.items():
        ran = last_run(history, student)
        if name in step.given:
            if ran is not None and name.startswith("test_") and not _same(ran, student):
                rep.note(f"the cell '{label(student)}' was changed. It is not part of your task: the check uses the original.")
            texts[name] = body(student)
            continue
        if ran is None:
            rep.add(False, f"the cell '{label(student)}' has not run yet",
                    f"run it with Shift+Enter, then this check. Its first line must stay: {marker(student)}")
            return rep
        texts[name] = body(ran)
        offsets[name] = 1 if ran.lstrip().startswith("%%") else 0

    for name, text in texts.items():
        problem = checker.syntax_error(text) if name.endswith(".py") else None
        if problem:
            rep.add(False, f"{label(text)}, line {problem[0] + offsets.get(name, 0)}: Python cannot read this line ({problem[1]})",
                    "look for a missing bracket, colon or quote in this line or the line above")
    for name, text in texts.items():
        for line, task in _blanks(name, text):
            rep.add(False, f"{label(text)}, line {line + offsets.get(name, 0)}: the blank ____ is still empty", task)
    if rep.failed:
        return rep
    for name, hint in step.fill.items():
        test = next((n for n in ast.walk(ast.parse(texts[step.run]))
                     if isinstance(n, ast.FunctionDef) and n.name == name), None)
        if test is not None and _is_empty(test):
            rep.add(False, f"{name} is still empty. An empty test is always green: it tests nothing", hint)
    if rep.failed:
        return rep

    if step.kind == "script":
        _check_script(step, texts, rep)
    elif step.runner == "pytest":
        _check_with_pytest(step, texts, cells, rep)
    else:
        _check_tests(step, texts, cells, rep)
    if step.extra and not rep.failed:
        for ok, what, hint in step.extra(texts):
            rep.add(ok, what, hint)
    return rep


def _blanks(name: str, text: str) -> list[tuple[int, str]]:
    """(line, what its YOUR CODE comment asks for) of every ____ still in a cell. A Python cell: as checker.blanks,
    and also a ____ inside quotes ("the result is ____"). A feature file: every line with ____, and the task from the
    "# YOUR CODE:" line above it (Gherkin comments stand on a line of their own)."""
    lines = text.splitlines()
    if not name.endswith(".py"):
        found, task = [], ""
        for number, line in enumerate(lines, 1):
            if line.strip().startswith("#") and "YOUR CODE:" in line:
                task = line.partition("YOUR CODE:")[2].strip()
            elif "____" in line:
                found.append((number, task))
        return found
    found = checker.blanks(text)
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError):
        return found
    for tok in tokens:
        if tok.type == tokenize.STRING and "____" in tok.string:
            found.append((tok.start[0], lines[tok.start[0] - 1].partition("# YOUR CODE:")[2].strip()))
    return sorted(found)


def _is_empty(function: ast.FunctionDef) -> bool:
    """Only a docstring, comments, pass or ... in it."""
    return all(isinstance(s, ast.Pass) or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))
               for s in function.body)


def _calculator_name(texts: dict[str, str]) -> str:
    return next(n for n in texts if n.startswith("calculator_") and n.endswith(".py"))


def _load(text: str, **names) -> dict:
    """Run the text of a cell in a fresh namespace, with pytest's readable asserts (assert -5 == 5)."""
    import pytest
    from _pytest.assertion.rewrite import rewrite_asserts
    tree = ast.parse(text)
    rewrite_asserts(tree, text.encode("utf-8"))
    namespace = {"__name__": "notebook_cell", "pytest": pytest, **names}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(tree, "<cell>", "exec"), namespace)
    return namespace


def _calculator(text: str):
    found = _load(text).get("Calculator")
    if not isinstance(found, type):
        raise LookupError("the cell does not make a class Calculator")
    return found


def _run(test) -> str:
    """'' when the test is green, else why it is red (like pytest's one-line reason)."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            test()
    except (KeyboardInterrupt, SystemExit):
        raise
    except AssertionError as exc:
        return checker._first_line(str(exc)) or "AssertionError"
    except BaseException as exc:                 # pytest.raises that did not see its error raises Failed
        return f"{type(exc).__name__}: {exc}"
    return ""


def _results(test_text: str, calculator) -> dict[str, str]:
    namespace = _load(test_text, Calculator=calculator)
    tests = {n: f for n, f in namespace.items() if n.startswith("test") and callable(f)}
    return {name: _run(test) for name, test in tests.items()}


def _check_script(step: Step, texts: dict[str, str], rep: Report) -> None:
    calculator = _calculator(texts[_calculator_name(texts)])
    code = texts[step.run]
    out, error = io.StringIO(), ""
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "<cell>", "exec"), {"__name__": "notebook_cell", "Calculator": calculator})
    except Exception as exc:
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == "<cell>"]
        line = code.splitlines()[frames[-1].lineno - 1].strip() if frames else ""
        error = type(exc).__name__ + (f" at: {line}" if line else "")
    ok = not error and step.prints in out.getvalue()
    rep.add(ok, f"the cell prints: {step.prints}", f"it stopped with {error}" if error else "run the whole cell")


def _check_tests(step: Step, texts: dict[str, str], originals: dict[str, tuple[str, str]], rep: Report) -> None:
    calc_name = _calculator_name(texts)
    try:
        calculator = _calculator(texts[calc_name])
        results = _results(texts[step.run], calculator)
    except Exception as exc:
        rep.add(False, "the cells of the step run", f"{type(exc).__name__}: {exc}")
        return

    for name in checker._test_names(body(originals[step.run][1])):
        if name not in results:
            rep.add(False, f"{name} is missing from the cell '{label(texts[step.run])}'",
                    f"the name must stay exactly {name}: pytest only runs functions whose name starts with test")
    if rep.failed:
        return

    if step.kind == "catch":
        _check_catch(step, texts, results, rep)
        return
    for name, reason in results.items():
        rep.add(not reason, f"{name} is " + ("red" if reason else "green"), _why(step, name, reason))
    if rep.failed:
        return

    if step.hidden:
        hidden = _results(step.hidden, calculator)
        rep.add(hidden.get("test_hidden") == "", step.hidden_what, step.hidden_hint)
    for m in step.mutants:
        broken = checker.replaced(body(originals[m.file][1]), m.old, m.new)
        rep.add(any(_each_alone(texts[step.run], broken).values()), f"your test notices when {m.what}", m.hint)


def _each_alone(test_text: str, calculator_text: str) -> dict[str, str]:
    """Like _results, but every test gets a Calculator class of its own: a bug that keeps something in the class
    (step 3.6) must be caught by the test itself, not by what an earlier test left behind."""
    names = [n for n, f in _load(test_text, Calculator=None).items() if n.startswith("test") and callable(f)]
    return {name: _run(_load(test_text, Calculator=_calculator(calculator_text))[name]) for name in names}


def _check_catch(step: Step, texts: dict[str, str], results: dict[str, str], rep: Report) -> None:
    for name, reason in results.items():
        if name != step.red_test:
            rep.add(not reason, f"{name} is " + ("red" if reason else "green"), _why(step, name, reason))
    reason = results[step.red_test]
    rep.add(reason.startswith(("AssertionError", "assert ")), f"{step.red_test} is RED: the bug is caught",
            _why(step, step.red_test, reason))
    if rep.failed or step.fix is None:
        return
    name, old, new = step.fix
    fixed = _results(texts[step.run], _calculator(checker.replaced(texts[name], old, new)))
    rep.add(fixed.get(step.red_test) == "", step.fix_what, step.hints.get(step.red_test, ""))


# ------------------------------------------------------------------------------------------ steps run by pytest itself
def _as_files(step: Step, texts: dict[str, str]) -> dict[str, str]:
    """The cells of a step as the files of a small project: calculator_4_1.py, calculator_4_1.feature, and
    test_4_1.py, which imports the Calculator (in the notebook it comes from the cell above)."""
    calc = _calculator_name(texts)
    return {**texts, step.run: f"import pytest\nfrom {calc[:-3]} import Calculator\n\n\n{texts[step.run]}"}


def _short(reason: str) -> str:
    """pytest-bdd's long messages, without the package name and the path of the temporary feature file."""
    reason = reason.replace("pytest_bdd.exceptions.", "")
    return re.sub(r"\. Line \d+ in scenario .*", "", reason)


def _pytest_error(output: str) -> str:
    lines = [ln[1:].strip() for ln in output.splitlines() if ln.startswith("E ")]
    return _short(lines[0] if lines else checker._first_line(output))


def _check_with_pytest(step: Step, texts: dict[str, str], originals: dict[str, tuple[str, str]], rep: Report) -> None:
    """Like _check_tests, but pytest runs the cells as files: fixtures (calc, tmp_path, monkeypatch ...) and
    pytest-bdd scenarios work as in a project. A test of a Scenario Outline is called test_x[2-3-6]."""
    files = _as_files(step, texts)
    code, results, output = checker.run_pytest(files, [step.run])
    if code == 5 or (code in checker.NOTHING_WRONG_IN_PYTEST and not results):
        rep.add(False, f"pytest finds no test in the cell '{label(texts[step.run])}'",
                step.hints.get("no tests", "a test function's name must start with test"))
        return
    if code not in checker.NOTHING_WRONG_IN_PYTEST or not results:
        rep.add(False, "pytest can run the cells of the step", _pytest_error(output))
        return
    for name in checker._test_names(body(originals[step.run][1])):
        if name not in results:
            rep.add(False, f"{name} is missing from the cell '{label(texts[step.run])}'",
                    f"the name must stay exactly {name}: pytest only runs functions whose name starts with test")
    if rep.failed:
        return
    for name, reason in results.items():
        rep.add(not reason, f"{name} is " + ("red" if reason else "green"), _why(step, name.split("[")[0], _short(reason)))
    if rep.failed:
        return

    calc = _calculator_name(texts)
    if step.hidden:
        hidden = f"import pytest\nfrom {calc[:-3]} import Calculator\n\n\n{step.hidden}"
        _, found, _ = checker.run_pytest({**files, "test_hidden.py": hidden}, ["test_hidden.py"])
        rep.add(found.get("test_hidden") == "", step.hidden_what, step.hidden_hint)
    for m in step.mutants:
        broken = checker.replaced(body(originals[m.file][1]), m.old, m.new)
        _, found, _ = checker.run_pytest({**files, m.file: broken}, [step.run])
        rep.add(any(found.values()), f"your test notices when {m.what}", m.hint)


# ------------------------------------------------------------------------------------------ the saved notebook (check.py)
def notebook_path(lesson: str, solution: bool = False) -> Path:
    name = NOTEBOOKS[lesson]
    return TOOLS.parent / ("solutions" if solution else "lessons") / lesson / (
        f"{name}_solution.ipynb" if solution else f"{name}.ipynb")


def code_cells(notebook: dict) -> list[str]:
    """The text of every code cell of a notebook (the JSON of an .ipynb), top to bottom."""
    return ["".join(c["source"]) if isinstance(c["source"], list) else c["source"]
            for c in notebook["cells"] if c["cell_type"] == "code"]


def check_saved(step: Step) -> Report:
    """python check.py 1.3: the check of the saved notebook, as if every cell had run from the top."""
    path = notebook_path(step.folder.split("/")[0])
    if not path.is_file():
        rep = Report(step)
        rep.add(False, f"{path.relative_to(TOOLS.parent).as_posix()} is missing",
                f"python check.py --reset {step.id.split('.')[0]} brings it back")
        return rep
    rep = report(step, code_cells(json.loads(path.read_text(encoding="utf-8"))))
    rep.lines.insert(1, f"  [NOTE] This checks the saved file {path.relative_to(TOOLS.parent).as_posix()}.")
    rep.again = "save the notebook (Ctrl+S), check again."
    return rep


def fresh(lesson: str) -> dict:
    """The student notebook of a lesson as it was handed out (JSON)."""
    nb = _nb()
    for path in nb.sources():
        mod = nb.load(path)
        if mod.LESSON == lesson and mod.NAME == NOTEBOOKS[lesson]:
            return json.loads(nb.notebook(mod.CELLS, solution=False))
    raise KeyError(lesson)


def reset(found: list[Step]) -> list[str]:
    """python check.py --reset 1.3: put the cells of these steps back; the whole notebook when it is missing or when
    every step of it is asked for. The old notebook is kept as .bak."""
    done = []
    for lesson in dict.fromkeys(s.folder.split("/")[0] for s in found):
        path = notebook_path(lesson)
        wanted = [s for s in found if s.folder.split("/")[0] == lesson]
        every = {s.id for s in steps.NOTEBOOK_STEPS if s.folder.split("/")[0] == lesson}
        partial = path.is_file() and {s.id for s in wanted} != every
        if partial:
            new = json.loads(path.read_text(encoding="utf-8"))
            markers = {marker(t[0]): t[0] for s in wanted for t in originals(s).values()}
            changed = 0
            for cell in new["cells"]:
                text = code_cells({"cells": [cell]})[0] if cell["cell_type"] == "code" else ""
                original = markers.get(marker(text)) if text else None
                if original is not None and text.rstrip() != original.rstrip():
                    cell["source"] = original.rstrip("\n").splitlines(keepends=True)
                    cell["outputs"], cell["execution_count"] = [], None
                    changed += 1
            if not changed:
                continue
        else:
            new = fresh(lesson)
        if path.is_file():
            path.replace(path.with_name(path.name + ".bak"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        done.append(f"reset {path.relative_to(TOOLS.parent).as_posix()}"
                    + (f" (the cells of step {', '.join(s.id for s in wanted)})" if partial else ""))
    return done


# ------------------------------------------------------------------------------------------ for tools/verify.py
# What weak or clever students really type: (step, cell, text in the solution, what they typed, part of the answer).
WRONG = [
    ("1.3", "test_1_3.py", "calc.add(2, 3) == 5", "calc.add(2, 3) == calc.add(2, 3)", "your test notices when add multiplies"),
    ("1.3", "test_1_3.py", "assert calc.add(2, 3) == 5", "assert True", "your test notices when add multiplies"),
    ("1.3", "test_1_3.py", "def test_add():", "def add_test():", "test_add is missing"),
    ("1.3", "test_1_3.py", "def test_add():", "def test_add()", "Python cannot read this line"),
    ("1.3", "test_1_3.py", "calc = Calculator()\n    assert calc.add", "calc = Calcolator()\n    assert calc.add", "Calcolator"),
    ("1.3", "test_1_3.py", "calc.add(2, 3) == 5", "calc.add(2, 3) == 6", "2 + 3 is 5"),
    ("1.3", "test_1_3.py", "# Step 1.3: your tests", "# my tests", "has not run yet"),
    ("1.4", "calculator_1_4.py", "return a - b", "return 5", "it also works for other numbers"),
    ("1.5", "test_1_5.py", "assert result == 21", "assert result", "your test notices when multiply adds"),
    ("1.6", "test_1_6.py", "calc.add(0, 0) == 0", "calc.add(0, 0) == calc.add(0, 0)", "your test notices when add never gives 0"),
    ("1.7", "test_1_7.py", "multiply(3, -2)", "multiply(3, 2)", "use the numbers from the table"),
    ("1.7", "test_1_7.py", "result == -6", "result == 99", "the same test is green on a correct calculator"),
    ("1.7", "test_1_7.py", "result == -6", "result == 0", "the bug is caught"),
    ("2.1", "calculator_2_1.py", "return a + b", "return 5", "it also works for other numbers"),
    ("2.2", "calculator_2_2.py", "return a - b", "return b - a", "the order is a - b"),
    ("2.3", "calculator_2_3.py", "return a * b", "return 6 if a == 2 else 21", "it also works for other numbers"),
    ("2.3", "test_2_3.py", "multiply(3, 7) == 21", "multiply(3, 7) == calc.multiply(3, 7)", "multiply cheats"),
    ("2.4", "calculator_2_4.py", "return a / b", "return a // b", "ONE slash"),
    ("2.5", "test_2_5.py", "pytest.raises(ValueError)", "pytest.raises(Exception)", "divide forgets to check"),
    ("2.5", "calculator_2_5.py", "if b == 0:", "if a == 0 or b == 0:", "only b may not be zero"),
    ("2.5", "calculator_2_5.py", "if b == 0:", "if b = 0:", "Python cannot read this line"),
    ("2.6", "calculator_2_6.py", "return a - b", "result = a - b\n        return result", "subtract is tidy"),
    ("2.7", "test_2_7.py", "power(5, 0) == 1", "power(5, 0) == calc.power(5, 0)", "power of zero gives 0"),
    # lesson 3: whole tests from empty functions
    ("3.1", "test_3_1.py", "assert calc.memory_recall() == 0", "assert calc.memory_recall() == calc.memory_recall()",
     "your test notices when a new memory holds nothing"),
    ("3.1", "calculator_3_1.py", "self.memory = 0", "self.memory = None", "self.memory = 0 instead of None"),
    ("3.2", "calculator_3_2.py", "self.memory = number", "self.memory = 5", "M+ must work for every number"),
    ("3.3", "test_3_3.py", "calc.memory_recall() == 8", "calc.memory_recall() == 3", "the memory must keep what was there"),
    ("3.4", "calculator_3_4.py", "self.memory = self.memory - number", "self.memory = 6", "M- takes the number away"),
    ("3.5", "test_3_5.py", "calc = Calculator()\n    calc.memory_add(7)\n    calc.memory_clear()\n"
     "    assert calc.memory_recall() == 0", "pass", "test_memory_clear is still empty"),
    ("3.6", "test_3_6.py", "assert second.history == []", "assert first.history == [5]", "share one history"),
    ("3.6", "calculator_3_6.py", "self.history = []", "pass", "write self.history = [] in __init__"),
    # lesson 4: BDD
    ("4.1", "test_4_1.py", '@then("the result is 5")', '@then("the result is 6")', "must be exactly the Then sentence"),
    ("4.1", "test_4_1.py", "assert result == 5", "assert result == result", "your test notices when add multiplies"),
    ("4.2", "test_4_2.py", "assert result == 21", "raise NotImplementedError", "NotImplementedError"),
    ("4.2", "test_4_2.py", "@given('a calculator', target_fixture=\"calc\")", "@given('a calculator')", "target_fixture"),
    ("4.3", "test_4_3.py", "calc.add(a, b)", "calc.add(2, 3)", "use the numbers from the sentence"),
    ("4.4", "calculator_4_4.feature", "| -2 | 4 | -8     |", "| -2 | 4 | 8      |", "check your new rows"),
    ("4.4", "calculator_4_4.feature", "| -2 | 4 | -8     |", "| 2  | 4 | 8      |", "multiply forgets the minus sign"),
    ("4.5", "test_4_5.py", "assert calc.memory_recall() == 8", "assert calc.memory_recall() == calc.memory_recall()",
     "M+ forgets what was in the memory"),
    # lesson 5: the tools of pytest
    ("5.1", "test_5_1.py", "def test_memory_starts_at_zero(calc):", "def test_memory_starts_at_zero(self):",
     "ask for the fixture"),
    ("5.2", "test_5_2.py", "rel=0.01", "rel=0.1", "divide rounds to one decimal"),
    ("5.2", "test_5_2.py", "pytest.approx(0.3)", "0.3", "pytest.approx(0.3)"),
    ("5.3", "test_5_3.py", 'match="Cannot divide by zero"', 'match=""', "a message nobody understands"),
    ("5.4", "test_5_4.py", 'printed == "= 5\\n"', 'printed == "= 5"', "line break"),
    ("5.5", "test_5_5.py", 'monkeypatch.setattr(calc, "rate", fake_rate)', 'monkeypatch.setattr(calc, "convert", fake_rate)',
     'replace the method "rate"'),
    ("5.6", "test_5_6.py", 'assert_called_once_with("EUR")', "assert_called_once()", "convert always asks for dollars"),
    ("5.7", "test_5_7.py", 'path.read_text() == "42"', "path.read_text() == 42", '"42"'),
    ("5.8", "test_5_8.py", "self.assertRaises(ValueError)", "self.assertRaises(Exception)",
     "divide forgets to check for zero"),
]


def _history_of(lesson: str, solution: bool, change: tuple[str, str, str] | None = None) -> list[str]:
    """The code cells of a built notebook, as a history; change = (cell name, old, new) in one named cell."""
    nb = _nb()
    for path in nb.sources():
        mod = nb.load(path)
        if mod.LESSON == lesson and mod.NAME == NOTEBOOKS[lesson]:
            cells = nb.cells_for(mod.CELLS, solution)
            texts = []
            for c in cells:
                if c["cell_type"] != "code":
                    continue
                text = "".join(c["source"])
                if change and c["metadata"].get("name") == change[0]:
                    text = checker.replaced(text, change[1], change[2])
                texts.append(text)
            return texts
    raise KeyError(lesson)


def verify(expect) -> None:
    """No untouched step passes, every solution does, typical wrong answers are refused with the right hint."""
    group = "notebook checks"
    for step in steps.NOTEBOOK_STEPS:
        lesson = step.folder.split("/")[0]
        expect(not report(step, _history_of(lesson, False)).ok, f"{step.id} passes without any work", group)
        rep = report(step, _history_of(lesson, True))
        expect(rep.ok, f"the solution of {step.id} does not pass:\n{rep.text()}", group)
    for sid, cell, old, new, answer in WRONG:
        step = steps.BY_ID[sid]
        rep = report(step, _history_of(step.folder.split("/")[0], True, (cell, old, new)))
        failed = "\n".join(ln for ln in rep.lines if "[FAIL]" in ln or "Hint:" in ln)
        expect(not rep.ok and answer in failed, f"{sid}: typing {new!r} should be refused with {answer!r}:\n{rep.text()}",
               group)
    # a student who edits a given test to make it green is told so, and the original is used
    step = steps.BY_ID["1.4"]
    rep = report(step, _history_of("l01_testing", False, ("test_1_4.py", "subtract(10, 5) == 5", "subtract(10, 5) == -5")))
    expect(not rep.ok and "was changed" in rep.text(), "1.4: an edited test goes unnoticed", group)
    # the check takes the cell as it was LAST run: a fixed cell run after a wrong one counts, and the other way round
    solved, empty = _history_of("l01_testing", True), _history_of("l01_testing", False)
    tests = next(i for i, t in enumerate(empty) if marker(t) == "# Step 1.3: your tests")
    expect(report(steps.BY_ID["1.3"], [*empty, solved[tests]]).ok, "1.3: the last run of a cell does not count", group)
    expect(not report(steps.BY_ID["1.3"], [*solved, empty[tests]]).ok, "1.3: an older run of a cell counts", group)
    # every step has its heading, and the links work from the student and from the solution notebook
    import re
    nb = _nb()
    for path in nb.sources():
        mod = nb.load(path)
        if mod.LESSON not in NOTEBOOKS:
            continue
        text = "\n".join(c["src"] for c in mod.CELLS if c["type"] == "markdown")
        for step in steps.NOTEBOOK_STEPS:
            if step.folder.split("/")[0] == mod.LESSON:
                expect(f"## Step {step.id} " in text, f"{step.id} has no heading in {path.name}", group)
        for notebook in nb.paths(mod):
            for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
                expect((notebook.parent / link).exists(), f"{notebook.name}: broken link {link}", group)