"""Checks one step. Students use it through check.py, the maintainer through tools/verify.py.

Every check works on a copy in a temporary folder: it never changes the student's files.
"""

from __future__ import annotations

import ast
import io
import os
import subprocess
import sys
import tempfile
import tokenize
import xml.etree.ElementTree as ET
from pathlib import Path

from build import LESSONS, SRC, solution_text, student_text
from steps import Mutant, Step

NOTHING_WRONG_IN_PYTEST = (0, 1)        # 0: all green, 1: something is red


class Report:
    """Collects the [PASS] / [FAIL] lines of one step."""

    def __init__(self, step: Step):
        self.step, self.lines, self.failed, self.passed = step, [], 0, 0
        self.lines.append(f"Step {step.id}: {step.title}")

    def add(self, ok: bool, what: str, hint: str = "") -> bool:
        self.lines.append(f"  [{'PASS' if ok else 'FAIL'}] {what}")
        if not ok and hint:
            self.lines.append(f"         Hint: {hint}")
        self.passed, self.failed = self.passed + ok, self.failed + (not ok)
        return ok

    def note(self, text: str) -> None:
        self.lines.append(f"  [NOTE] {text}")

    @property
    def ok(self) -> bool:
        return self.failed == 0 and self.passed > 0

    def text(self) -> str:
        end = "  All done. Go on to the next step." if self.ok else "  Not finished yet. Fix the first [FAIL], save the file, check again."
        return "\n".join([*self.lines, end])


# ------------------------------------------------------------------------------------------ reading files
def original(step: Step, name: str, solution: bool = False) -> str:
    text = (SRC / step.folder / (name + ".src")).read_text(encoding="utf-8")
    return solution_text(text) if solution else student_text(text)


def files_of(step: Step) -> list[str]:
    return sorted(p.name[: -len(".src")] for p in (SRC / step.folder).glob("*.src"))


def blanks(text: str) -> list[tuple[int, str]]:
    """(line number, what its YOUR CODE comment asks for) of every ____ that is still code, not comment."""
    found = []
    lines = text.splitlines()
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError):
        return []
    for tok in tokens:
        if tok.type == tokenize.NAME and tok.string == "____":
            comment = lines[tok.start[0] - 1].partition("# YOUR CODE:")[2].strip()
            found.append((tok.start[0], comment))
    return found


def syntax_error(text: str) -> tuple[int, str] | None:
    try:
        ast.parse(text)
    except SyntaxError as exc:
        return exc.lineno or 0, exc.msg
    return None


# ------------------------------------------------------------------------------------------ running
def _env() -> dict[str, str]:
    return {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PYTEST_ADDOPTS": ""}


def _first_line(text: str) -> str:
    return (text.strip().splitlines() or [""])[0]


def run_pytest(files: dict[str, str], names: list[str]) -> tuple[int, dict[str, str], str]:
    """Run test files in a fresh folder: (exit code, {test: "" or the reason it is red}, pytest's own output)."""
    with tempfile.TemporaryDirectory(prefix="tdd_check_") as tmp:
        folder = Path(tmp)
        for name, text in files.items():
            (folder / name).write_text(text, encoding="utf-8")
        (folder / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml=result.xml", *names],
                              cwd=folder, env=_env(), capture_output=True, text=True, encoding="utf-8", timeout=120)
        results: dict[str, str] = {}
        if (folder / "result.xml").is_file():
            for case in ET.parse(folder / "result.xml").getroot().iter("testcase"):
                bad = next((c for c in case if c.tag in ("failure", "error")), None)
                results[case.get("name", "?")] = "" if bad is None else (_first_line(bad.get("message") or "") or "error")
        return done.returncode, results, done.stdout + done.stderr


def run_script(files: dict[str, str], name: str) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory(prefix="tdd_check_") as tmp:
        for n, text in files.items():
            (Path(tmp) / n).write_text(text, encoding="utf-8")
        done = subprocess.run([sys.executable, name], cwd=tmp, env=_env(), capture_output=True, text=True,
                              encoding="utf-8", timeout=60)
        return done.returncode, done.stdout, done.stderr


# ------------------------------------------------------------------------------------------ the check
def check_step(step: Step, lessons: Path = LESSONS) -> Report:
    rep = Report(step)
    folder = lessons / step.folder
    files: dict[str, str] = {}
    for name in files_of(step):
        path = folder / name
        if not path.is_file():
            rep.add(False, f"{name} is missing", f"python check.py --reset {step.id} brings it back")
            return rep
        files[name] = path.read_text(encoding="utf-8")
    for name in step.shared:                     # files of the lesson folder: never part of the task
        text = (SRC / step.folder.split("/")[0] / (name + ".src")).read_text(encoding="utf-8")
        files[name] = student_text(text)

    for name in step.given:
        if files[name] != original(step, name):
            rep.note(f"{name} was changed. It is not part of your task: the check uses the original.")
            files[name] = original(step, name)

    for name, text in files.items():
        problem = syntax_error(text)
        if problem:
            rep.add(False, f"{name}, line {problem[0]}: Python cannot read this line ({problem[1]})",
                    "look for a missing bracket, colon or quote in this line or the line above")
    for name, text in files.items():
        if name in step.shared:
            continue
        for line, task in blanks(text):
            rep.add(False, f"{name}, line {line}: the blank ____ is still empty", task)
    if rep.failed:
        return rep

    if step.kind == "script":
        _check_script(step, files, rep)
    else:
        _check_tests(step, files, rep)
    if step.extra and not rep.failed:
        for ok, what, hint in step.extra(folder):
            rep.add(ok, what, hint)
    return rep


def _check_script(step: Step, files: dict[str, str], rep: Report) -> None:
    code, out, err = run_script(files, step.run)
    error = (err.strip().splitlines() or [""])[-1]
    line = next((ln.strip() for ln in reversed(err.splitlines()) if ln.startswith("    ") and "assert" in ln), "")
    printed = [ln.strip() for ln in out.splitlines()]
    for want in step.prints.splitlines():
        if code != 0:
            hint = f"it stopped with {error}" + (f" at: {line}" if line else "")
        else:
            label = want.partition(":")[0] + ":"
            hint = next((f"it printed: {p}" for p in printed if p.startswith(label)), "") or "look at the line with print"
        rep.add(code == 0 and want in printed, f"{step.run} prints: {want}", hint)


def _check_tests(step: Step, files: dict[str, str], rep: Report) -> None:
    code, results, output = run_pytest(files, [step.run])
    if code not in NOTHING_WRONG_IN_PYTEST or not results:
        rep.add(False, f"pytest can run {step.run}", _first_line("\n".join(
            ln for ln in output.splitlines() if ln.startswith("E  ")) or output).lstrip("E "))
        return

    expected = _test_names(original(step, step.run))
    for name in expected:
        if name not in results:
            rep.add(False, f"{name} is still in {step.run}", f"python check.py --reset {step.id} brings the file back")
    if rep.failed:
        return

    if step.kind == "catch":
        _check_catch(step, files, results, rep)
        return

    for name, reason in results.items():
        rep.add(not reason, f"{name} is " + ("red" if reason else "green"), step.hints.get(name, reason))
    if rep.failed:
        return

    if step.hidden:
        calc = next(n for n in files if n.startswith("calculator_"))
        hidden = f"import pytest\nfrom {calc[:-3]} import Calculator\n\n\n{step.hidden}"
        _, hidden_results, _ = run_pytest({**files, "test_hidden.py": hidden}, ["test_hidden.py"])
        rep.add(hidden_results.get("test_hidden") == "", step.hidden_what, step.hidden_hint)
    for m in step.mutants:
        rep.add(notices(step, files, m), f"your test notices when {m.what}", m.hint)


def _check_catch(step: Step, files: dict[str, str], results: dict[str, str], rep: Report) -> None:
    others = {n: r for n, r in results.items() if n != step.red_test}
    for name, reason in others.items():
        rep.add(not reason, f"{name} is " + ("red" if reason else "green"), step.hints.get(name, reason))
    reason = results[step.red_test]
    caught = reason.startswith(("AssertionError", "assert "))
    rep.add(caught, f"{step.red_test} is RED: the bug is caught", step.hints.get(step.red_test, reason))
    if rep.failed or step.fix is None:
        return
    name, old, new = step.fix
    _, fixed, _ = run_pytest({**files, name: replaced(files[name], old, new)}, [step.run])
    rep.add(fixed.get(step.red_test) == "", step.fix_what, step.hints.get(step.red_test, ""))


def replaced(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"expected exactly once, found {text.count(old)} times: {old!r}")
    return text.replace(old, new)


def notices(step: Step, files: dict[str, str], mutant: Mutant) -> bool:
    """Do the student's tests turn red on a correct calculator with this one bug in it?"""
    broken = replaced(original(step, mutant.file, solution=True), mutant.old, mutant.new)
    _, results, _ = run_pytest({**files, mutant.file: broken}, [step.run])
    return any(results.values())


def _test_names(text: str) -> list[str]:
    return [n.name for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]
