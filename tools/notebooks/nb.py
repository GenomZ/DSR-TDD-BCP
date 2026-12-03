"""Write the lesson notebooks (student and solution) from their sources in tools/notebooks/src/.

    python tools/notebooks/nb.py            # write every notebook
    python tools/notebooks/nb.py --check    # write nothing; exit 1 if a notebook is out of date

A source is a Python file in tools/notebooks/src/ with

    LESSON = "l07_github_actions"   # the folder under lessons/ and solutions/
    NAME = "7a_pre_commit"          # lessons/<LESSON>/<NAME>.ipynb and solutions/<LESSON>/<NAME>_solution.ipynb
    CELLS = [...]                   # made of the cells below

    md(text)                        a markdown cell
    code(text, name, tags)          a code cell, the same in both notebooks
    exercise(text, name, tags)      a "Your turn" cell. Blanks as in tools/build.py: «expression» shows ____ in the
                                    student notebook and the expression in the solution; «student⇒solution» shows
                                    your own text in the student notebook. tags=("raises-exception",) when the
                                    student version must stop with an error (an empty blank outside a function)
    solution_only(text, name)       a code cell that only the solution notebook has (for example what the student
                                    does in the editor, written as code, so the solution runs from top to bottom)
    see(text, when)                 "You should see:" and a text block. tools/notebooks/run.py compares it with the
                                    output of the nearest code cell above it, in the solution notebook
                                    (when="solution"), the student notebook ("student") or both ("both").
                                    A line "..." skips any number of lines. when="red": TDD's red moment, the
                                    student notebook with every exercise named test_* solved (is_red_test).

A name is stored in the cell's metadata; cell_text() finds the original text of a named cell again.

Edit the sources, never the .ipynb files: they are generated, and tools/verify.py checks that they are up to date.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = HERE / "src"
LESSONS = ROOT / "lessons"
SOLUTIONS = ROOT / "solutions"
sys.path.insert(0, str(ROOT / "tools"))

from build import BLANK, solution_text, student_text  # noqa: E402  (the same blanks as the .py lessons)

SEE = "**You should see:**"


def _dedent(text: str) -> str:
    return textwrap.dedent(text).strip("\n") + "\n"


def md(text: str) -> dict:
    return {"type": "markdown", "src": _dedent(text)}


def code(text: str, name: str | None = None, tags: tuple[str, ...] = ()) -> dict:
    return {"type": "code", "src": _dedent(text), "name": name, "tags": list(tags)}


def exercise(text: str, name: str | None = None, tags: tuple[str, ...] = ()) -> dict:
    src = _dedent(text)
    if not BLANK.search(src):
        raise ValueError("an exercise needs at least one «blank»:\n" + src)
    return {"type": "exercise", "src": src, "name": name, "tags": list(tags)}


def solution_only(text: str, name: str | None = None) -> dict:
    return {"type": "solution_only", "src": _dedent(text), "name": name}


def see(text: str, when: str = "solution") -> dict:
    if when not in ("solution", "student", "both", "red"):
        raise ValueError(f"see(when=...) is solution, student, both or red, not {when!r}")
    return {"type": "see", "src": _dedent(text), "when": when}


# ---------------------------------------------------------------------------------------------- writing
def _cell(kind: str, text: str, cell_id: str, metadata: dict) -> dict:
    cell = {"cell_type": kind, "id": cell_id, "metadata": metadata,
            "source": text.rstrip("\n").splitlines(keepends=True)}
    if kind == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def is_red_test(cell: dict) -> bool:
    """TDD's red moment: in the "red" notebook, exercise cells named test_* are solved, the code is not yet."""
    return cell["type"] == "exercise" and (cell.get("name") or "").startswith("test_")


def cells_for(cells: list[dict], solution: bool, red: bool = False) -> list[dict]:
    """The notebook cells of one side (student or solution), in nbformat 4. red: the student side with its tests
    written (see is_red_test); tools/notebooks/run.py runs it for see(when="red")."""
    out = []
    for c in cells:
        if c["type"] == "solution_only" and not solution:
            continue
        cid = f"c{len(out):02d}"
        meta: dict = {}
        if c.get("name"):
            meta["name"] = c["name"]
        if c["type"] == "markdown":
            out.append(_cell("markdown", c["src"], cid, meta))
        elif c["type"] == "see":
            meta["see"] = c["when"]
            out.append(_cell("markdown", f"{SEE}\n\n```text\n{c['src']}```\n", cid, meta))
        elif c["type"] == "code":
            if c["tags"]:
                meta["tags"] = c["tags"]
            out.append(_cell("code", c["src"], cid, meta))
        elif c["type"] == "exercise":
            meta["tags"] = ["solution" if solution else "your-turn", *c.get("tags", [])]
            solved = solution or (red and is_red_test(c))
            out.append(_cell("code", (solution_text if solved else student_text)(c["src"]), cid, meta))
        else:                                    # solution_only, in the solution notebook
            meta["tags"] = ["solution"]
            out.append(_cell("code", c["src"], cid, meta))
    return out


def notebook(cells: list[dict], solution: bool, red: bool = False) -> str:
    nb = {
        "cells": cells_for(cells, solution, red),
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5,
    }
    return json.dumps(nb, indent=1, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------------------------------------- sources
def sources() -> list[Path]:
    return sorted(p for p in SRC.glob("*.py") if not p.name.startswith("_"))


def load(path: Path):
    sys.path.insert(0, str(HERE))
    spec = importlib.util.spec_from_file_location(f"nb_src_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def paths(mod) -> tuple[Path, Path]:
    """(student notebook, solution notebook) of a loaded source."""
    return (LESSONS / mod.LESSON / f"{mod.NAME}.ipynb",
            SOLUTIONS / mod.LESSON / f"{mod.NAME}_solution.ipynb")


def outputs(only: str | None = None) -> dict[Path, str]:
    files: dict[Path, str] = {}
    for path in sources():
        mod = load(path)
        if only and only not in (mod.NAME, path.stem):
            continue
        student, solution = paths(mod)
        files[student] = notebook(mod.CELLS, solution=False)
        files[solution] = notebook(mod.CELLS, solution=True)
    return files


def cell_text(lesson: str, name: str, cell_name: str, solution: bool = False) -> str:
    """The original text of the named cell of a notebook (blanks resolved for that side)."""
    for path in sources():
        mod = load(path)
        if mod.LESSON == lesson and mod.NAME == name:
            for c in cells_for(mod.CELLS, solution):
                if c["metadata"].get("name") == cell_name:
                    return "".join(c["source"]) + "\n"
    raise KeyError(f"no cell named {cell_name!r} in {lesson}/{name}")


def named_cells(lesson: str, name: str) -> dict[str, tuple[str, str]]:
    """{cell name: (student text, solution text)} of every named cell of a notebook, in notebook order."""
    for path in sources():
        mod = load(path)
        if mod.LESSON == lesson and mod.NAME == name:
            texts = [{c["metadata"]["name"]: "".join(c["source"]) + "\n"
                      for c in cells_for(mod.CELLS, solution) if c["metadata"].get("name")}
                     for solution in (False, True)]
            return {n: (texts[0][n], texts[1][n]) for n in texts[0] if n in texts[1]}
    raise KeyError(f"no notebook {lesson}/{name}")


def has_red(mod) -> bool:
    """Does the source promise output of TDD's red moment (see(when="red"))?"""
    return any(c["type"] == "see" and c["when"] == "red" for c in mod.CELLS)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", help="one notebook, by NAME")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a notebook is out of date")
    args = ap.parse_args(argv)
    stale = []
    for path, text in outputs(args.only).items():
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        stale.append(path.relative_to(ROOT).as_posix())
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    for name in stale:
        print(("out of date: " if args.check else "wrote ") + name)
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
