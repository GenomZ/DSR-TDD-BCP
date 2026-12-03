"""Lesson 7 checks itself: what a notebook run cannot show (for tools/verify.py).

    python tools/notebooks/l07_checks.py

One temporary repository walks through the 14 steps. Before each step: its check must not pass yet (an untouched step
is never done). Then a typical wrong answer: the check must refuse it, with the right hint. Then the course's own
version of the step (the catch-up): the repository must be ready for the next step.
"""

from __future__ import annotations

import contextlib
import importlib
import io
import os
import shutil
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSON = ROOT / "lessons" / "l07_github_actions"


def _wrong_answers(T) -> dict[str, tuple[Callable[[], None], str]]:
    """step -> (what a student does wrong, a part of the hint the check must give)."""
    flow = ".github/workflows/tests.yml"

    def only_one_fix_7_3():
        T.add_average()
        T.plant("7.3")
        T._edit("calculator.py", "import math\n", "")        # fixes the import, forgets the c
        T.run("git add calculator.py")
        T.run('git commit -m "Add average"')

    def no_add_after_black():
        T.plant("7.4")
        T.run("git add calculator.py")
        T.run('git commit -m "Add modulo"')                    # black fixes the file; the student never adds it again

    def no_gitignore():
        T.plant("7.6")
        T.add_secret_and_big_file()
        T._edit("calculator.py", "        breakpoint()\n", "")
        T.run("git reset")
        T.run("git add -A")
        T.run('git commit -m "Keep secrets out"')               # still blocked: .gitignore was not changed

    def steps_at_column_0():
        T.copy("tests.yml", flow)
        T._edit(flow, "\n    steps:\n", "\nsteps:\n")         # valid YAML, but steps no longer belong to the job
        T.run("git add .github")
        T.run('git commit -m "Add the test workflow"')

    def commit_without_no_verify():
        T.add_test_average()
        T.plant("7.8")
        T.run("git add test_calculator.py")
        T.run('git commit -m "Add a test for average"')        # flake8 stops it

    def job_without_fix():
        T.edit_for_me("7.10")
        T._commit("Run pre-commit on GitHub", ".github")      # the smuggled import os stays

    def bug_on_main():
        T.edit_for_me("7.11")
        T._commit("Run the workflow on pull requests too", ".github")
        T.plant("7.11")                                       # no branch: the bug goes straight onto main
        T._commit("Make divide faster", "calculator.py")

    def matrix_without_version():
        T._edit(flow, "  tests:\n    runs-on: ubuntu-latest\n", "  tests:\n" + T.MATRIX)
        T._commit("Test on three Python versions", ".github")

    def only_index_fixed():
        T.copy_docs()
        T.run("git add docs")
        T.run('git commit -m "Add the documentation"')
        T.run("git add docs")
        T.run('git commit -m "Add the documentation"')
        T._edit("docs/source/index.rst", "   code  <-- ADD THIS LINE", "   code")
        T._commit("Fix the documentation", "docs")

    return {
        "7.3": (only_one_fix_7_3, "return (a + b) / 2"),
        "7.4": (no_add_after_black, "after black has fixed the file"),
        "7.6": (no_gitignore, "add two lines at the end of .gitignore"),
        "7.7": (steps_at_column_0, "steps: must stand exactly below runs-on:"),
        "7.8": (commit_without_no_verify, "fill the blank: --no-verify"),
        "7.10": (job_without_fix, "delete the line import os"),
        "7.11": (bug_on_main, "git switch -c faster-divide"),
        "7.12": (matrix_without_version, "python-version: ${{ matrix.python }}"),
        "7.13": (only_index_fixed, "html_static_path = []"),
    }


def _undo(T, head: str) -> None:
    """Back to the commit before the wrong answer, without the files it made."""
    T._call(["git", "reset", "-q", "--hard", head] if head else ["git", "reset", "-q", "--hard"])
    T._call(["git", "clean", "-q", "-fdx", "-e", ".git"])


def verify(expect: Callable[[bool, str, str], None]) -> None:
    with tempfile.TemporaryDirectory(prefix="tdd_l07_") as tmp:
        (Path(tmp) / "github").mkdir()
        env = {"TDD_PLAYGROUND": str(Path(tmp) / "my-calculator"), "TDD_FAKE_GITHUB": str(Path(tmp) / "github"),
               "GIT_AUTHOR_NAME": "Class Robot", "GIT_AUTHOR_EMAIL": "robot@example.com",
               "GIT_COMMITTER_NAME": "Class Robot", "GIT_COMMITTER_EMAIL": "robot@example.com"}
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        sys.path.insert(0, str(LESSON))
        try:
            sys.modules.pop("lesson7", None)             # it reads TDD_PLAYGROUND when it is imported
            T = importlib.import_module("lesson7")
            with contextlib.redirect_stdout(io.StringIO()):     # what git and the helpers print is not the point here
                _walk(T, expect)
        finally:
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
            sys.path.remove(str(LESSON))
            sys.modules.pop("lesson7", None)
            shutil.rmtree(Path(tmp) / "my-calculator", ignore_errors=True)


def _walk(T, expect) -> None:
    wrong = _wrong_answers(T)
    for step in T.STEPS:
        expect(not T.report(step).ok, f"lesson 7: step {step} passes without any work", "lesson 7")
        if step in wrong:
            do, hint = wrong[step]
            head = T.git("rev-parse", "HEAD")
            do()
            rep = T.report(step)
            expect(not rep.ready and hint in rep.text(),
                   f"lesson 7: step {step}, a wrong answer should be refused with {hint!r}:\n{rep.text()}", "lesson 7")
            _undo(T, head)
        T.STEPS[step].reference()
        rep = T.report(step)
        if step == "7.11":                  # the branch and the pull request are made on GitHub, not by the course
            expect("[PASS] the workflow also runs on pull requests" in rep.text(),
                   f"lesson 7: the catch-up of 7.11 does not add pull_request:\n{rep.text()}", "lesson 7")
        else:
            expect(rep.ready, f"lesson 7: after the catch-up of {step} the repository is not ready:\n{rep.text()}",
                   "lesson 7")


def main() -> int:
    problems: list[str] = []
    count = 0

    def expect(ok: bool, what: str, group: str) -> None:
        nonlocal count
        count += 1
        if not ok:
            problems.append(what)

    verify(expect)
    print(f"{'ok ' if not problems else 'BAD'} lesson 7: {count - len(problems)} of {count}")
    for p in problems:
        print("\n" + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
