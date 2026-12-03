"""Check the class material itself (for the maintainer and for GitHub Actions; students do not need it).

    python tools/verify.py

1. lessons/ and solutions/ are up to date with tools/src/;
2. no untouched step passes its check, and every solution does;
3. typical wrong answers are refused, with a hint and without a crash;
4. pytest in the root collects every lesson without an error;
5. every "You should see" in the guides is what really comes out, and every step has its heading and links work;
6. every notebook runs from top to bottom and prints what it promises (tools/notebooks/run.py); lesson 7 also needs
   git and an internet connection the first time (pre-commit downloads its hooks); lessons 11 and 12 need Node and
   Allure 3 (npm install);
7. the checks of the Allure lessons refuse typical wrong answers (tools/notebooks/allure_checks.py).
8. lesson 6 (the water meter, no steps: students write their own tests): the teacher's answers find every
   problem, and the check refuses typical wrong tests (tools/meter_check.py).
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import build
import checker
from steps import BY_ID, STEPS, Step

ROOT = build.ROOT
MARK = re.compile(r"<!-- verify: (\S+) (student|solution|red) (pytest|run|check|cov|branch) -->\n```text\n(.*?)```", re.DOTALL)
problems: list[str] = []
counts: dict[str, int] = {}


def expect(ok: bool, what: str, group: str) -> None:
    counts[group] = counts.get(group, 0) + 1
    if not ok:
        problems.append(f"{group}: {what}")


def tree(state: str, folder: Path) -> Path:
    """A copy of the repository's lessons in one state: student, solution, or red (tests done, code not yet)."""
    lessons = folder / state / "lessons"
    for src in sorted(build.SRC.rglob("*.src")):
        rel = src.relative_to(build.SRC).with_suffix("")
        solved = state == "solution" or (state == "red" and rel.name.startswith("test_"))
        text = (build.solution_text if solved else build.student_text)(src.read_text(encoding="utf-8"))
        out = lessons / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    shutil.copy(ROOT / "pytest.ini", lessons.parent)
    return lessons


def put(lessons: Path, step: Step, file: str, old: str, new: str) -> None:
    path = lessons / step.folder / file
    path.write_text(checker.replaced(path.read_text(encoding="utf-8"), old, new), encoding="utf-8")


# what weak or clever students really type: (step, file, text in the solution, what they typed, part of the answer)
WRONG = [
    # lessons 1 and 2 are notebooks: their wrong answers are in tools/notebook_kit.py (WRONG)
    ("13.1", "test_13_1.py", '"test_divide_by_zero": "REQ-3"', '"test_divide_by_zero": "REQ-2"', "each REQ must appear once"),
    ("13.1", "test_13_1.py", '"test_divide_by_zero": "REQ-3"', '"test_divide_by_zero": REQ-3', "each REQ must appear once"),
    ("13.2", "test_13_2.py", "pytest.raises(ValueError)", "pytest.raises(Exception)", "Hint"),
    ("13.2", "test_13_2.py", '"test_divide_by_zero": "REQ-3"', '"test_divide_by_zero": "REQ-4"', "replace None"),
    ("13.3", "test_13_3.py", "divide_or_zero(10, 0) == 0", "divide_or_zero(10, 1) == 10", "the result for b = 0 is wrong"),
    ("13.4", "test_13_4.py", "(True,  False, True,  True),", "(True,  False, True,  False),", "wheels up and slow"),
    ("13.4", "test_13_4.py", "(True,  False, True,  True),", "(True,  True,  True,  True),", "the last row must be like row 2"),
]


def normal(line: str) -> str:
    """The parts of an output line that do not change between runs and computers."""
    line = re.sub(r"in \d+\.\d+s", "in 0.00s", line.rstrip()).replace("\\", "/")
    line = re.sub(r"={3,}", "===", line)
    return re.sub(r"\s+", " ", line)


def output_of(step_id: str, state: str, command: str, trees: dict[str, Path]) -> str:
    lessons = trees[state]
    if command == "check":
        return checker.check_step(BY_ID[step_id], lessons).text()
    lesson, step = step_id.split(".")
    folder = next(p for p in lessons.glob(f"l{int(lesson):02d}_*/step_{step}"))
    if command in ("pytest", "cov", "branch"):
        args = ["-m", "pytest", "-p", "no:cacheprovider", folder.relative_to(lessons.parent).as_posix()]
        if command != "pytest":
            args += [f"--cov={next(folder.glob('calculator_*.py')).stem}", "--cov-report=term-missing"]
        if command == "branch":
            args += ["--cov-branch"]
    else:
        args = [next(p for p in folder.glob("*.py") if not p.name.startswith(("test_", "calculator_"))).as_posix()]
    done = subprocess.run([sys.executable, *args], cwd=lessons.parent, env=checker._env(), capture_output=True, text=True,
                          encoding="utf-8")
    return done.stdout + done.stderr


def check_guide(path: Path, trees: dict[str, Path]) -> None:
    text = path.read_text(encoding="utf-8")
    name = path.relative_to(ROOT).as_posix()
    expect(text.count("<!-- verify:") == len(MARK.findall(text)), f"{name}: a verify marker is not followed by a text block", "guides")
    for step_id, state, command, block in MARK.findall(text):
        real = [normal(ln) for ln in output_of(step_id, state, command, trees).splitlines()]
        at = 0
        for line in block.splitlines():
            if line.strip() in ("...", ""):
                continue
            try:
                at = real.index(normal(line), at) + 1
            except ValueError:
                expect(False, f"{name}, step {step_id} ({state} {command}): does not come out: {line}", "guides")
            else:
                expect(True, "", "guides")
    for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
        expect((path.parent / link).exists(), f"{name}: broken link {link}", "links")


def main() -> int:
    for path, text in build.outputs().items():
        expect(path.is_file() and path.read_text(encoding="utf-8") == text, f"run tools/build.py: {path.relative_to(ROOT)}", "up to date")
    listed = {s.folder for s in STEPS}
    for folder in {p.parent for p in build.SRC.rglob("*.src")}:
        has_blank = any(build.BLANK.search(p.read_text(encoding="utf-8")) for p in folder.glob("*.src"))
        rel = folder.relative_to(build.SRC).as_posix()
        expect(has_blank == (rel in listed), f"{rel}: has blanks but no Step in steps.py, or the other way round", "steps")

    with tempfile.TemporaryDirectory(prefix="tdd_verify_") as tmp:
        trees = {state: tree(state, Path(tmp)) for state in ("student", "solution", "red")}
        for step in STEPS:
            expect(not checker.check_step(step, trees["student"]).ok, f"{step.id} passes without any work", "untouched")
            rep = checker.check_step(step, trees["solution"])
            expect(rep.ok, f"the solution of {step.id} does not pass:\n{rep.text()}", "solutions")
        for i, (sid, file, old, new, answer) in enumerate(WRONG):
            lessons = tree("solution", Path(tmp) / f"wrong{i}")
            put(lessons, BY_ID[sid], file, old, new)
            rep = checker.check_step(BY_ID[sid], lessons)
            failed = "\n".join(ln for ln in rep.lines if "[FAIL]" in ln or "Hint:" in ln)
            expect(not rep.ok and answer in failed,
                   f"{sid}: typing {new!r} should be refused with {answer!r}:\n{rep.text()}", "wrong answers")

        done = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
                              cwd=trees["student"].parent, env=checker._env(), capture_output=True, text=True, encoding="utf-8")
        expect(done.returncode == 0, "pytest --collect-only in the root:\n" + done.stdout[-1500:], "collection")

        guides = sorted(build.LESSONS.glob("l*/README.md"))
        for path in guides:
            check_guide(path, trees)
        for step in STEPS:
            lesson = step.folder.split("/")[0]
            guide = build.LESSONS / lesson / "README.md"
            # the guide is the README of the lesson, or its notebook (lesson 0: lesson_0.ipynb, built from
            # tools/notebooks/src/lesson_0.py)
            texts = [guide.read_text(encoding="utf-8")] if guide.is_file() else []
            texts += [p.read_text(encoding="utf-8") for p in (ROOT / "tools" / "notebooks" / "src").glob("*.py")
                      if f'LESSON = "{lesson}"' in p.read_text(encoding="utf-8")]
            expect(any(f"## Step {step.id} " in t for t in texts), f"{step.id} has no heading in its guide", "guides")
    for path in [ROOT / "README.md", *sorted((ROOT / "instructor").glob("*.md"))]:
        if path.is_file():
            check_guide(path, {})
    # lessons 1 and 2 (notebooks): untouched steps fail, solutions pass, wrong answers are refused, cells as last run
    import notebook_kit
    notebook_kit.verify(expect)
    # every notebook (tools/notebooks/src) is up to date, runs from top to bottom (student and solution) and prints
    # what its "You should see" promises; lesson 7 runs git and pre-commit in a temporary repository
    from notebooks import l07_checks
    from notebooks import run as notebook_run
    notebook_run.verify(expect)
    # lesson 7: untouched steps fail, typical wrong answers are refused, every catch-up leaves a ready repository
    l07_checks.verify(expect)
    # lessons 10 to 12 (Allure): typical wrong answers are refused
    from notebooks import allure_checks
    allure_checks.verify(expect)
    # lesson 6: python check.py 6 on the teacher's answers and on typical wrong tests
    import meter_check
    meter_check.verify(expect)

    for group, n in counts.items():
        bad = sum(p.startswith(group + ":") for p in problems)
        print(f"{'ok  ' if not bad else 'BAD '} {group}: {n - bad} of {n}")
    for p in problems:
        print("\n" + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
