"""Run the lesson notebooks from top to bottom, the way a student does, and check what they print.

    python tools/notebooks/run.py                     # every student and solution notebook
    python tools/notebooks/run.py --only 7a_pre_commit --show
    python tools/notebooks/run.py --solutions         # only the solution notebooks

A notebook fails when a cell raises an error (a cell tagged "raises-exception" may), or when a "You should see"
block (see() in the source) does not come out of the code cell above it. Notebooks with a see(when="red") also
run a third time as "red": the student notebook with its tests written and its code not yet (TDD's red moment).

Notebooks of one lesson run in the order of their names and share one temporary playground per side (student or
solution): lesson 7 builds one repository over three notebooks. The playground is the folder TDD_PLAYGROUND; a
local bare repository TDD_FAKE_GITHUB stands in for GitHub. Nothing in the class folder is changed.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nb  # noqa: E402

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HASH = re.compile(r"\b[0-9a-f]{7,40}\b")


def normal(line: str) -> str:
    """The parts of an output line that do not change between runs and computers (as in tools/verify.py)."""
    line = ANSI.sub("", line)
    line = re.sub(r"in \d+\.\d+s", "in 0.00s", line.rstrip()).replace("\\", "/")
    line = HASH.sub("abc1234", line)
    line = re.sub(r"={3,}", "===", line)
    return re.sub(r"\s+", " ", line).strip()


def output_text(cell) -> str:
    parts = []
    for out in cell.get("outputs", []):
        kind = out.get("output_type")
        if kind == "stream":
            parts.append(out.get("text", ""))
        elif kind in ("execute_result", "display_data"):
            parts.append(out.get("data", {}).get("text/plain", ""))
        elif kind == "error":
            parts.append(f"{out.get('ename')}: {out.get('evalue')}\n")
    return "".join(parts)


def compare(expected: str, real: str) -> list[str]:
    """Lines of the expected block that do not come out, in order. '...' and empty lines are skipped.
    A line that ends with '...' only has to start the real line, one that starts with '...' only has to end it
    (for paths, sizes and other parts that change between computers)."""
    lines = [normal(ln) for ln in real.splitlines()]
    missing, at = [], 0

    def matches(real_line: str, want: str) -> bool:
        if want.endswith("..."):
            return real_line.startswith(want[:-3].rstrip())
        if want.startswith("..."):
            return real_line.endswith(want[3:].lstrip())
        return real_line == want

    for line in expected.splitlines():
        if line.strip() in ("", "..."):
            continue
        want = normal(line)
        found = next((i for i in range(at, len(lines)) if matches(lines[i], want)), None)
        if found is None:
            missing.append(line)
        else:
            at = found + 1
    return missing


def execute(path: Path, text: str, env: dict[str, str], timeout: int = 900):
    """Run one notebook (its text, not the file) in a kernel whose folder is the notebook's own folder."""
    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError

    if sys.platform == "win32":                  # zmq warns about the default (Proactor) event loop on Windows
        import asyncio
        import warnings
        with warnings.catch_warnings():          # Python 3.14 deprecates event loop policies; they still work
            warnings.simplefilter("ignore", DeprecationWarning)
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    notebook = nbformat.reads(text, as_version=4)
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)                       # the kernel inherits the environment of this process
    try:
        client = NotebookClient(notebook, timeout=timeout, kernel_name="python3",
                                extra_arguments=["--IPKernelApp.log_level=ERROR"],
                                resources={"metadata": {"path": str(path.parent)}})
        problem = ""
        try:
            client.execute()
        except CellExecutionError as exc:
            problem = ANSI.sub("", (str(exc).strip().splitlines() or ["a cell raised an error"])[-1])
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return notebook, problem


def check_notebook(path: Path, notebook, side: str) -> list[str]:
    problems = []
    last_code = None
    for i, cell in enumerate(notebook.cells):
        if cell.cell_type == "code":
            last_code = (i, cell)
            continue
        when = cell.metadata.get("see")
        if when not in ((side,) if side == "red" else (side, "both")) or last_code is None:
            continue
        block = cell.source.split("```text\n", 1)[1].rsplit("```", 1)[0]
        for line in compare(block, output_text(last_code[1])):
            problems.append(f"{path.name}, cell {last_code[0]}: does not come out: {line}")
    return problems


def jobs(only: str | None, sides: tuple[str, ...]):
    """(lesson, side, source module, notebook path, notebook text), lesson by lesson, notebooks in name order.

    only: a NAME or a LESSON. A NAME also runs the notebooks of its lesson that come before it, because they set up
    the playground it continues.
    """
    mods = sorted((nb.load(p) for p in nb.sources()), key=lambda m: (m.LESSON, m.NAME))
    if only:
        target = next((m for m in mods if only in (m.NAME, m.LESSON)), None)
        if target is None:
            raise SystemExit(f"no notebook or lesson called {only!r}")
        mods = [m for m in mods if m.LESSON == target.LESSON and (only == m.LESSON or m.NAME <= target.NAME)]
    for side in sides:
        for mod in mods:
            if side == "red" and not nb.has_red(mod):
                continue                         # only notebooks with see(when="red") have a red side
            student, solution = nb.paths(mod)
            path = solution if side == "solution" else student
            yield mod.LESSON, side, mod, path, nb.notebook(mod.CELLS, solution=side == "solution", red=side == "red")


def run_all(only: str | None = None, sides=("student", "solution", "red"), show: bool = False,
            report: Callable[[str], None] = print) -> list[tuple[str, list[str]]]:
    """[(notebook, its problems)]. Every lesson and side gets its own fresh playground."""
    results: list[tuple[str, list[str]]] = []
    with tempfile.TemporaryDirectory(prefix="tdd_nb_") as tmp:
        for lesson, side, mod, path, text in jobs(only, sides):
            base = Path(tmp) / side / lesson
            (base / "github").mkdir(parents=True, exist_ok=True)
            env = {
                "TDD_PLAYGROUND": str(base / "my-calculator"),
                "TDD_FAKE_GITHUB": str(base / "github"),
                "TDD_ALLURE_HOME": str(base / "allure"),     # lessons 11 and 12: Allure folders, no browser
                "TDD_NOTEBOOK_HOME": str(base / "notebook"), # lessons 1 to 5: what cells write (lesson 4: .feature)
                "GIT_AUTHOR_NAME": "Class Robot", "GIT_AUTHOR_EMAIL": "robot@example.com",
                "GIT_COMMITTER_NAME": "Class Robot", "GIT_COMMITTER_EMAIL": "robot@example.com",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
            t0 = time.perf_counter()
            notebook, problem = execute(path, text, env)
            found = ([f"{path.name}: {problem}"] if problem else []) + check_notebook(path, notebook, side)
            name = path.relative_to(nb.ROOT).as_posix() + (" (red: tests written, code not yet)" if side == "red" else "")
            results.append((name, found))
            report(f"{'ok ' if not found else 'BAD'} {name} ({time.perf_counter() - t0:.0f} s)")
            if show:
                for i, cell in enumerate(notebook.cells):
                    if cell.cell_type == "code" and output_text(cell).strip():
                        report(f"--- [{i}]\n{output_text(cell).rstrip()}")
    return results


def verify(expect: Callable[[bool, str, str], None]) -> None:
    """For tools/verify.py: the notebooks are up to date, run through, and print what they promise."""
    for path, text in nb.outputs().items():
        expect(path.is_file() and path.read_text(encoding="utf-8") == text,
               f"run tools/notebooks/nb.py: {path.relative_to(nb.ROOT).as_posix()}", "notebooks")
    for name, found in run_all(report=lambda s: None):
        expect(not found, f"{name}:\n  " + "\n  ".join(found), "notebooks")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", help="one notebook, by NAME (e.g. 7a_pre_commit)")
    ap.add_argument("--show", action="store_true", help="print the output of every code cell")
    side = ap.add_mutually_exclusive_group()
    side.add_argument("--solutions", action="store_true", help="only the solution notebooks")
    side.add_argument("--students", action="store_true", help="only the student notebooks")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(errors="replace")    # cell output may hold characters the console cannot show
    sides = ("solution",) if args.solutions else ("student",) if args.students else ("student", "solution", "red")
    results = run_all(args.only, sides, args.show)
    for _, found in results:
        for p in found:
            print("  " + p)
    return 1 if any(found for _, found in results) else 0


if __name__ == "__main__":
    sys.exit(main())
