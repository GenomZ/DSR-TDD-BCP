"""Lesson 6: are your clues real?

    python check.py 6                    every test_*.py in lessons/l06_water_meter (Ctrl+Shift+B in a file there)
    python check.py <file or folder>     the tests of another file or folder, for example the teacher's examples
    python check.py --reset 6            put water_meter.py back as it was handed out (your version: a .bak copy)

The water meter is random and starts at the moment you record, so a red test can be a real clue, or a test that is
wrong itself. The check runs your tests on eight meters, each in a temporary folder next to a copy of your files:

    the meter          water_meter.py as it was handed out, with its dice fixed: the check says the same twice
    a perfect meter    the same kind of telegrams, nothing wrong. A test that is red here is wrong itself
    6 meters with one problem each: which of the problems your red tests point at

It says how many problems your tests point at, never which ones are left: that stays your case. Your files are
never changed (except water_meter.py with --reset).

The meters with one problem are written below, so this file is a spoiler, like the end of water_meter.py.
TDD_METER_START (for example 2026-12-07T09:00:30) starts every recording at that time: tools/verify.py sets it.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "lessons" / "l06_water_meter"
ORIGINAL = ROOT / "tools" / "src" / "l06_water_meter" / "water_meter.py.src"      # as it was handed out
CHARTS = ROOT / "lessons" / "l12_allure_water_meter"                             # evidence_12 (lesson 12)
SEED = 1207
PROBLEMS = ("prints", "lunch", "lost", "twice", "night", "leak")
RED = ("AssertionError", "assert ", "Failed")

# ============================================================================================ the meters
# The meter as handed out, with fixed dice. The example at the end of water_meter.py rolls the dice while it is
# imported, and how often depends on the time of day: so the dice are fixed again after it. TDD_METER_START: every
# recording starts then (tools/verify.py).
FIXED_DICE = "import random as _dice\n_dice.seed({seed})\n"
FIXED_START = '''

# python check.py 6: the same dice for the tests, whatever the import rolled; with TDD_METER_START every recording
# starts at that time
import os as _os
import random as _dice
_dice.seed({seed})
if _os.environ.get("TDD_METER_START"):
    class _Start(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat(_os.environ["TDD_METER_START"])

    datetime = _Start
'''

# The same kind of telegrams as water_meter.py, with only the problems in PROBLEMS:
#   prints  importing the file records 1200 minutes and prints them (no `if __name__ == "__main__":`)
#   lunch   at 13:00 the status is ERROR             lost   1 Static telegram in 5 never arrives
#   twice   1 Static telegram in 10 arrives twice   night  no Mobile telegram for 5 to 10 minutes after midnight
#   leak    9.9 dm3 per minute instead of 10
OTHER_METER = '''"""A water meter made by python check.py 6. Problems: {problems}."""
import random
from datetime import datetime, timedelta

random.seed({seed})
PROBLEMS = {problems!r}


def record_telegrams(duration_minutes):
    volume = 0.0
    telegrams = []
    current_time = datetime.now()
    current_hour = current_time.hour
    for i in range(duration_minutes):
        if current_hour != current_time.hour:
            current_hour = current_time.hour
            dice = random.random()
            status = "ERROR" if "lunch" in PROBLEMS and current_time.hour == 13 else "OK"
            static_telegram = f"Static telegram at {{current_time.strftime('%Y-%m-%d %H:%M:%S')}} STATUS: {{status}}"
            if "lost" in PROBLEMS and 0.7 < dice <= 0.9:
                pass
            elif "twice" in PROBLEMS and dice > 0.9:
                telegrams += [static_telegram, static_telegram]
            else:
                telegrams.append(static_telegram)
        silent = "night" in PROBLEMS and current_time.hour == 0 and current_time.minute <= random.randint(5, 10)
        if not silent:
            volume += 9.9 if "leak" in PROBLEMS else 10.0
            time = current_time.strftime('%Y-%m-%d %H:%M:%S')
            telegrams.append(f"Mobile telegram at {{time}} Volume: {{volume:.1f}}")
        current_time += timedelta(seconds=random.randint(54, 66))
    return telegrams
'''
EXAMPLE_ON_IMPORT = '''

# Example usage:
duration_minutes = 1200
telegrams = record_telegrams(duration_minutes)
for telegram in telegrams:
    print(telegram)
'''


def meters() -> dict[str, str]:
    """{name: the text of its water_meter.py}: the meter, a perfect one, and one per problem."""
    fixed = FIXED_START.replace("{seed}", str(SEED))
    found = {"meter": FIXED_DICE.format(seed=SEED) + ORIGINAL.read_text(encoding="utf-8") + fixed,
             "perfect": OTHER_METER.format(seed=SEED, problems=()) + fixed}
    for problem in PROBLEMS:
        text = OTHER_METER.format(seed=SEED, problems=(problem,))
        found[problem] = text + (EXAMPLE_ON_IMPORT if problem == "prints" else "") + fixed
    return found


# ============================================================================================ running the tests
@dataclass
class Outcome:
    kind: str           # passed | red (an assert) | error (any other exception) | skipped
    message: str = ""


@dataclass
class Run:
    tests: dict[str, Outcome] = field(default_factory=dict)
    broken: str = ""    # a file pytest could not import, and why


def _first(text: str) -> str:
    return next((ln.strip() for ln in (text or "").splitlines() if ln.strip()), "")


def _import_error(bad: ET.Element) -> str:
    """Why a file could not be imported: the last E line pytest wrote for it."""
    lines = [ln[1:].strip() for ln in (bad.text or "").splitlines() if ln.startswith("E ")]
    return lines[-1] if lines else _first(bad.get("message", ""))


def run_tests(meter: str, files: dict[str, str], tests: list[str]) -> Run:
    """Run the test files in a fresh folder next to this water_meter.py: {test: outcome}."""
    with tempfile.TemporaryDirectory(prefix="tdd_meter_") as tmp:
        folder = Path(tmp)
        for name, text in files.items():
            (folder / name).write_text(text, encoding="utf-8")
        (folder / "water_meter.py").write_text(meter, encoding="utf-8")
        (folder / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PYTEST_ADDOPTS": "",
               "PYTHONPATH": os.pathsep.join([str(CHARTS), os.environ.get("PYTHONPATH", "")])}
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml=result.xml",
                        *tests], cwd=folder, env=env, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
        run = Run()
        if not (folder / "result.xml").is_file():
            run.broken = "pytest did not run"
            return run
        for case in ET.parse(folder / "result.xml").getroot().iter("testcase"):
            bad = next((c for c in case if c.tag in ("failure", "error")), None)
            skipped = next((c for c in case if c.tag == "skipped"), None)
            if bad is not None and "collection failure" in bad.get("message", ""):
                run.broken = f"{case.get('name')}.py: {_import_error(bad)}"
                continue
            name = case.get("name", "?")
            if bad is None:
                run.tests[name] = Outcome("skipped" if skipped is not None else "passed")
            else:
                message = _first(bad.get("message", ""))
                red = bad.tag == "failure" and message.startswith(RED)
                run.tests[name] = Outcome("red" if red else "error", message)
        return run


def run_all(files: dict[str, str], tests: list[str]) -> dict[str, Run]:
    jobs = meters()
    with ThreadPoolExecutor(max_workers=min(len(jobs), os.cpu_count() or 2)) as pool:
        done = {name: pool.submit(run_tests, text, files, tests) for name, text in jobs.items()}
    return {name: job.result() for name, job in done.items()}


# ============================================================================================ the verdict
@dataclass
class Verdict:
    lines: list[str] = field(default_factory=list)
    failed: int = 0
    clues: int = 0
    found: set[str] = field(default_factory=set)        # the PROBLEMS the clues point at (never printed)

    def add(self, tag: str, what: str, *more: str) -> None:
        self.lines.append(f"  [{tag}] {what}")
        self.lines += [f"         {m}" for m in more if m]
        self.failed += tag == "FAIL"

    @property
    def ok(self) -> bool:
        return self.failed == 0 and self.clues > 0

    def text(self) -> str:
        if self.failed:
            end = "Not finished yet. Fix the first [FAIL], save the file, check again."
        elif not self.clues:
            end = "No clue yet. Pick one requirement and write a test that would be red if the meter broke it."
        elif len(self.found) == len(PROBLEMS):
            end = f"All {len(PROBLEMS)} found. Write the verdict in case_file.md: certified, or not?"
        else:
            end = "Good work, detective. Write each clue in case_file.md, then look for the next one."
        return "\n".join([*self.lines, f"  {end}"])


WRONG_HINT = ("Hint: the perfect meter does what the requirements say, with the same timing tolerance. Read the line "
              "above: what did your test expect that the requirements do not promise? An exact number where a "
              "tolerance is allowed, or a recording too short for what you look for?")


def judge(runs: dict[str, Run], where_from: str) -> Verdict:
    v = Verdict(["Lesson 6: are your clues real?"])
    meter, perfect = runs["meter"], runs["perfect"]
    if meter.broken:
        v.add("FAIL", f"pytest cannot read {meter.broken}",
              "Hint: run pytest on the file and read the last lines it prints.")
        return v
    if perfect.broken:
        v.add("FAIL", f"next to another meter, pytest cannot read {perfect.broken}",
              "Hint: the check puts other meters in place of water_meter.py, and they only have record_telegrams. "
              "Import only that: from water_meter import record_telegrams")
        return v
    if not meter.tests:
        v.add("FAIL", f"no tests yet in {where_from}",
              "Hint: a test is a function whose name starts with test_, in a file whose name starts with test_.")
        return v
    v.lines.append(f"  {len(meter.tests)} test{'s' if len(meter.tests) != 1 else ''} in {where_from}, each run on the "
                   f"meter, on a perfect meter, and on {len(PROBLEMS)} meters with one problem each.")
    for name, real in meter.tests.items():
        ideal = perfect.tests.get(name, Outcome("error", "it did not run"))
        if real.kind == "error":
            v.add("FAIL", f"{name} stops with an error: {real.message}",
                  "Hint: an error is not a clue: the test itself breaks before its assert. Read the last lines pytest "
                  "prints for it.")
        elif real.kind == "red" and ideal.kind != "passed":
            v.add("FAIL", f"{name} is red on a perfect meter too: the test itself is wrong",
                  f"On the perfect meter: {ideal.message}", WRONG_HINT)
        elif real.kind == "red":
            points = {p for p in PROBLEMS if runs[p].tests.get(name, Outcome("passed")).kind != "passed"}
            v.found |= points
            v.clues += 1
            many = f" (it points at {len(points)} problems)" if len(points) > 1 else ""
            v.add("PASS", f"{name} is a real clue: red on the meter, green on a perfect meter{many}")
        elif real.kind == "passed" and ideal.kind == "red":
            v.add("NOTE", f"{name} describes a problem: green on the meter, red on a perfect one. "
                  "Fine for the case file; a certification test checks the requirement")
        elif real.kind == "passed":
            v.add("NOTE", f"{name} is green: no clue here, for this recording")
        else:
            v.add("NOTE", f"{name} was skipped")
    v.lines.append(f"  Your tests point at {len(v.found)} of the {len(PROBLEMS)} problems the class knows about.")
    return v


# ============================================================================================ the command
def _target(asked: str) -> tuple[Path, list[str]] | None:
    """(folder whose files are copied, test files to run) for '6', a folder, or a file."""
    if asked.split(".")[0] == "6" and "/" not in asked:
        path = FOLDER
    else:
        path = (ROOT / asked).resolve()
    if path.is_file() and path.suffix == ".py" and (path.name.startswith("test_") or path.stem.endswith("_test")):
        return path.parent, [path.name]
    if path.is_file():                                  # water_meter.py, case_file.md, ...: the tests of its folder
        path = path.parent
    if path.is_dir():
        return path, sorted(p.name for p in path.glob("*.py") if p.name.startswith("test_") or p.stem.endswith("_test"))
    return None


def check(asked: str = "6") -> Verdict:
    target = _target(asked)
    if target is None:
        v = Verdict(["Lesson 6: are your clues real?"])
        v.add("FAIL", f"there is no file or folder {asked}")
        return v
    folder, tests = target
    files = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.py") if p.name != "water_meter.py"}
    try:
        where_from = (folder if len(tests) != 1 else folder / tests[0]).relative_to(ROOT).as_posix()
    except ValueError:
        where_from = str(folder)
    if not tests:
        return judge({"meter": Run(), "perfect": Run()}, where_from)
    return judge(run_all(files, tests), where_from)


def reset() -> int:
    path = FOLDER / "water_meter.py"
    original = ORIGINAL.read_text(encoding="utf-8")
    if path.is_file() and path.read_text(encoding="utf-8") == original:
        print("water_meter.py is as it was handed out. Your tests are your own: there is nothing else to reset.")
        return 0
    if path.is_file():
        path.replace(path.with_name("water_meter.py.bak"))
    path.write_text(original, encoding="utf-8", newline="\n")
    print("reset lessons/l06_water_meter/water_meter.py (your version: water_meter.py.bak)")
    return 0


def cli(asked: str, reset_files: bool = False) -> int:
    if reset_files:
        return reset()
    v = check(asked)
    print(v.text())
    return 0 if v.ok else 1


# ============================================================================================ tools/verify.py
CASE = "solutions/l06_water_meter/test_case_file.py"
EXAMPLES = {           # teacher's example -> the problems it must point at (and none of its tests may be wrong)
    "solutions/l06_water_meter/test_02_status.py": {"lunch"},
    "solutions/l06_water_meter/test_03_static_every_hour.py": {"lost"},
    "solutions/l06_water_meter/test_04_static_twice.py": {"twice"},
    "solutions/l06_water_meter/test_05_mobile_every_minute.py": {"night"},
    "solutions/l06_water_meter/test_06_volume.py": {"leak", "night"},
    "solutions/l06_water_meter/test_07_short_tests.py": {"lunch"},
    "solutions/l06_water_meter/test_08_statistics.py": {"lost", "twice"},
    "solutions/l06_water_meter/test_09_import.py": {"prints"},
    "solutions/l06_water_meter/test_10_same_day.py": set(),
}
START = "from water_meter import record_telegrams\n\n\n"
WRONG_TESTS = {        # what students really write -> a part of what the check must answer
    "an exact flow": (START + "def test_flow():\n"
                      "    mobile = [t for t in record_telegrams(600) if t.startswith('Mobile')]\n"
                      "    from datetime import datetime\n"
                      "    t = [datetime.strptime(m[19:38], '%Y-%m-%d %H:%M:%S') for m in mobile]\n"
                      "    minutes = (t[-1] - t[0]).total_seconds() / 60\n"
                      "    assert float(mobile[-1].split('Volume: ')[1]) / minutes == 10\n",
                      "is red on a perfect meter too"),
    "the volume starts at 0": (START + "def test_zero():\n    first = record_telegrams(60)[0]\n"
                               "    assert first.endswith('Volume: 0.0')\n", "is red on a perfect meter too"),
    "an error": (START + "def test_error():\n    assert record_telegrams(60)[5000]\n",
                 "stops with an error: IndexError"),
    "only green": (START + "def test_green():\n    assert len(record_telegrams(60)) > 0\n", "No clue yet"),
    "the meter's own list": ("from water_meter import telegrams\n\n\ndef test_list():\n    assert telegrams\n",
                             "pytest cannot read"),
}


def verify(expect) -> None:
    """For tools/verify.py: the teacher's answers find everything, typical wrong tests are refused."""
    old = os.environ.get("TDD_METER_START")
    os.environ["TDD_METER_START"] = "2026-12-07T09:00:30"
    try:
        v = check(CASE)
        expect(v.ok and v.found == set(PROBLEMS), f"{CASE} should find all {len(PROBLEMS)} problems, found "
               f"{sorted(v.found)}:\n{v.text()}", "lesson 6 check")
        for path, problems in EXAMPLES.items():
            v = check(path)
            expect(v.failed == 0 and v.found == problems, f"{path} should point at {sorted(problems)} without a "
                   f"[FAIL], found {sorted(v.found)}:\n{v.text()}", "lesson 6 check")
        v = check("lessons/l06_water_meter")
        expect(not v.ok and "no tests yet" in v.text(), f"the starter alone should have no tests:\n{v.text()}",
               "lesson 6 check")
        for what, (text, answer) in WRONG_TESTS.items():
            with tempfile.TemporaryDirectory(prefix="tdd_meter_wrong_") as tmp:
                (Path(tmp) / "test_student.py").write_text(text, encoding="utf-8")
                v = check(str(Path(tmp) / "test_student.py"))
            expect(not v.ok and answer in v.text(), f"{what}: should be refused with {answer!r}:\n{v.text()}",
                   "lesson 6 check")
    finally:
        if old is None:
            os.environ.pop("TDD_METER_START", None)
        else:
            os.environ["TDD_METER_START"] = old


if __name__ == "__main__":
    problems = []
    verify(lambda ok, what, group: None if ok else problems.append(what))
    print("\n\n".join(problems) or "ok: the teacher's tests find everything, typical wrong tests are refused")
    sys.exit(1 if problems else 0)
