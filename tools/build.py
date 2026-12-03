"""Write the student files (lessons/) and the solution files (solutions/) from their sources (tools/src/).

    python tools/build.py            # write every file
    python tools/build.py --check    # write nothing; exit 1 if a file is out of date

A source is tools/src/<lesson>/<step>/<name>.py.src. Inside it:

    «expression»            a blank: the student file shows ____ , the solution file the expression
    «student⇒solution»      the same, with your own text in the student file
    «student⇒»              text that the solution file leaves out (may span lines)

Edit the sources, never the .py files in lessons/ and solutions/. The guides (lessons/*/README.md) are written
by hand; tools/verify.py checks what they promise.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tools" / "src"
LESSONS = ROOT / "lessons"
SOLUTIONS = ROOT / "solutions"
BLANK = re.compile(r"«(.*?)»", re.DOTALL)


def _split(inside: str) -> tuple[str, str]:
    student, arrow, solution = inside.partition("⇒")
    return (student, solution) if arrow else ("____", inside)


def student_text(src: str) -> str:
    return BLANK.sub(lambda m: _split(m.group(1))[0], src)


def solution_text(src: str) -> str:
    return BLANK.sub(lambda m: _split(m.group(1))[1], src)


def outputs(under: Path = SRC) -> dict[Path, str]:
    """{file to write: its text} for every source below a folder."""
    files: dict[Path, str] = {}
    for path in sorted(under.rglob("*.src")):
        name = path.relative_to(SRC).with_suffix("")
        text = path.read_text(encoding="utf-8")
        files[LESSONS / name] = student_text(text)
        shared = len(name.parts) == 2                           # in the lesson folder itself, such as water_meter.py
        if shared or any(BLANK.search(p.read_text(encoding="utf-8")) for p in path.parent.glob("*.src")):
            files[SOLUTIONS / name] = solution_text(text)      # a step without blanks has no solution
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a file is out of date")
    args = ap.parse_args(argv)
    stale = []
    for path, text in outputs().items():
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
