"""The helpers of the Allure lessons (10 to 12). The notebooks load it as A:

    A.start("11")                     first cell: tests in this notebook write Allure results; Node and Allure there?
    A.report()                        allure generate: the report of the last test run
    A.open_report()                   open the report in your browser
    A.check("11.2")                   [PASS] or [FAIL] for a step, with a hint
    A.png(figure)                     a matplotlib figure as PNG bytes, for allure.attach
    A.run_case_file()                 lesson 12: pytest on YOUR water meter tests (lesson 6), into the Allure folder
    A.use_case_file(path)             run another case file instead (the solution notebooks use the teacher's)
    A.wrong_way()                     lesson 12b: three runs into one folder, no cleaning, no history
    A.settings(history=...)           lesson 12b: write allurerc.mjs, with or without the history
    A.history()                       the runs Allure remembers, as text
    A.trend()                         the trend graph of the report, drawn here with matplotlib (no browser needed)
    A.log(), A.csv()                  the results as text and as a table, made by Allure itself (no browser needed)

Every notebook has its own Allure folder, for example lessons/l12_allure_water_meter/allure-12b:

    allurerc.mjs            the settings: allure generate reads them from the folder it runs in
    allure-results/         pytest writes here (--alluredir); emptied at the start of every run (--clean-alluredir)
    allure-history.jsonl    the history: one line per report. Keep it, and the trend graph grows
    allure-report/          allure generate writes the report here; index.html is all of it (singleFile)

In a terminal:
    python check.py 11.2                          the same check as A.check("11.2")
    python tools/allure_kit.py report <folder>    test a folder into allure-results and make the report (VS Code task)

tools/notebooks/run.py sets TDD_ALLURE_HOME: the Allure folders are then made there, and no browser opens.
"""

from __future__ import annotations

import contextlib
import csv as csv_module
import io
import json
import os
import re
import shutil
import subprocess
import sys
import webbrowser
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / "lessons"
ALLURE_VERSION = "3.33.0"
MIN_NODE = (22, 18)
CASE_FILE = "lessons/l06_water_meter"          # lesson 12: the students' own water meter tests, written in lesson 6
PYTEST_OPTIONS = ["-o", "addopts=", "-v", "--no-header", "-p", "no:cacheprovider", "--color=yes"]
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
BLANK = "____"


@dataclass(frozen=True)
class Place:
    key: str            # "11": the notebook (or "10": the class folder, lesson 10 works in a terminal)
    lesson: str         # its lesson folder
    name: str           # the title of its report
    module: str = ""    # a notebook: the name pytest gives its tests (lesson_11.py::test_add)
    history: bool = False


PLACES = {
    "10": Place("10", "l10_allure_setup", "Testing class", history=True),
    "11": Place("11", "l11_allure_calculator", "Calculator", "lesson_11"),
    "12a": Place("12a", "l12_allure_water_meter", "Water meter: the case file"),
    "12b": Place("12b", "l12_allure_water_meter", "Water meter certification"),
}
_current = "12b"
_case_file = CASE_FILE


def home(key: str | None = None) -> Path:
    """The Allure folder of a notebook. Lesson 10 uses the class folder itself, like a real project."""
    key = key or _current
    override = os.environ.get("TDD_ALLURE_HOME")
    if key == "10":
        return Path(override) / "allure-10" if override else ROOT
    return (Path(override) if override else LESSONS / PLACES[key].lesson) / f"allure-{key}"


def where(path: Path) -> str:
    """A path as the student sees it: from the class folder, with forward slashes."""
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


# ============================================================================================ Allure itself
def settings_text(name: str, history: str | None) -> str:
    """allurerc.mjs: the settings of Allure 3."""
    lines = [
        '// Allure 3 reads these settings from the folder it runs in.',
        'export default {',
        f'  name: "{name}",',
        '  output: "./allure-report",                  // where the report goes',
    ]
    if history:
        lines.append(f'  historyPath: "{history}",      // one line per report: the trend graph')
    lines += [
        '  plugins: {',
        '    // singleFile: the report is one index.html that opens without a server',
        '    awesome: { options: { singleFile: true, reportLanguage: "en", groupBy: ["feature"] } },',
        '  },',
        '};',
    ]
    return "\n".join(lines) + "\n"


def _node() -> tuple[str | None, tuple[int, ...]]:
    exe = shutil.which("node")
    if not exe:
        return None, ()
    code, out = _run([exe, "--version"])
    found = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
    return exe, tuple(int(x) for x in found.groups()) if found else ()


def allure_command() -> list[str] | None:
    """How to start Allure 3: the one of the class folder (npm install), or one installed for the whole computer."""
    node, _ = _node()
    cli = ROOT / "node_modules" / "allure" / "cli.js"
    if node and cli.is_file():
        return [node, str(cli)]
    exe = shutil.which("allure")
    if exe and allure_version([exe]).startswith("3."):
        return [exe]
    return None


def allure_version(command: list[str] | None = None) -> str:
    command = command or allure_command()
    if not command:
        return ""
    code, out = _run([*command, "--version"])
    found = re.search(r"\d+\.\d+\.\d+", out)
    return found.group(0) if code == 0 and found else ""


def _run(args: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> tuple[int, str]:
    """Run quietly: (exit code, what it printed), without colours."""
    full = {**os.environ, "NO_COLOR": "1", "FORCE_COLOR": "0", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
            "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_ADDOPTS": "", **(env or {})}
    try:
        done = subprocess.run(args, cwd=cwd or ROOT, env=full, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace", timeout=600)
    except FileNotFoundError:
        return 127, f"{args[0]} is not installed (or not on the PATH)"
    return done.returncode, ANSI.sub("", done.stdout)


def _allure(*args: str, folder: Path) -> tuple[int, str] | None:
    command = allure_command()
    if not command:
        print("[FAIL] Allure 3 is not installed. Hint: lesson 10, part C: npm install in the class folder.")
        return None
    return _run([*command, *args], cwd=folder)


def _settings(folder: Path, name: str, history: str | None, overwrite: bool = True) -> None:
    path = folder / "allurerc.mjs"
    if overwrite or not path.is_file():
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(settings_text(name, history), encoding="utf-8", newline="\n")


# ============================================================================================ inside a notebook
def start(key: str) -> None:
    """The first cell of an Allure notebook: is everything there? Then tests in this notebook write Allure results."""
    global _current
    if key not in PLACES or key == "10":
        print(f"There is no Allure notebook {key!r}. Did you change the first cell?")
        return
    _current = key
    place = PLACES[key]
    ready = True
    for package in ("pytest", "allure-pytest", "matplotlib"):
        try:
            from importlib.metadata import version
            print(f"[PASS] {package} {version(package)}")
        except Exception:
            print(f"[FAIL] {package} is not installed in the Python of this notebook: {sys.executable}")
            print("       Hint: pick the .venv kernel (top right), or: python -m pip install -r requirements.txt")
            ready = False
    node, node_version = _node()
    if node and node_version >= MIN_NODE:
        print(f"[PASS] Node {'.'.join(map(str, node_version))}")
    else:
        print(f"[FAIL] Node {'.'.join(map(str, node_version)) or 'not found'}: Allure 3 needs Node 22.18 or newer")
        print("       Hint: lesson 10, part B. Restart VS Code after installing Node.")
        ready = False
    found = allure_version()
    if found:
        print(f"[PASS] Allure {found}")
    else:
        print("[FAIL] Allure 3 not found. Hint: lesson 10, part C: in a terminal in the class folder, npm install")
        ready = False
    folder = home(key)
    _settings(folder, place.name, "./allure-history.jsonl" if place.history else None, overwrite=False)
    _connect_notebook(place, folder)
    print(f"Your Allure folder: {where(folder)}")
    print("Ready." if ready else "Not ready yet: fix the first [FAIL], then run this cell again.")


def _connect_notebook(place: Place, folder: Path) -> None:
    """Figures show in the notebook. Lesson 12: water_meter and evidence_12 can be imported. A notebook with a
    module: %%ipytest cells run pytest with --alluredir, and Allure's decorators work in cells."""
    if place.lesson == "l12_allure_water_meter":
        sys.path.insert(0, str(LESSONS / "l06_water_meter"))        # water_meter, as in pytest.ini
        sys.path.insert(0, str(LESSONS / "l12_allure_water_meter"))  # evidence_12
        problem = None
        if "water_meter" not in sys.modules:                         # its example at the end prints a whole day
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    import water_meter  # noqa: F401
                except Exception as exc:                             # an edit broke the file
                    problem = exc
        if problem:
            print(f"[FAIL] lessons/l06_water_meter/water_meter.py cannot be imported: {problem!r}")
            print("       Hint: python check.py --reset 6 puts it back as it was handed out.")
    try:
        from IPython import get_ipython
    except ImportError:
        return
    shell = get_ipython()
    if shell is not None:
        from IPython.core.pylabtools import select_figure_formats
        select_figure_formats(shell, {"png"})                       # a Figure as the last line of a cell: a picture
    if not place.module:
        return
    try:
        import ipytest
        import ipytest._impl as impl
        import pytest
    except ImportError as exc:
        print(f"[FAIL] {exc.name} is not installed. Hint: pick the .venv kernel (top right of the notebook).")
        return
    module = Path.cwd() / f"{place.module}.py"
    if module.is_file() and module.stat().st_size == 0:
        module.unlink()                      # left behind by a kernel that was stopped in the middle of a test run
    if hasattr(impl, "random_module_path"):  # without this, pytest calls the notebook t_3fa9c1....py
        impl.random_module_path._filename = module.name
    results = folder / "allure-results"
    ipytest.autoconfig(addopts=[*PYTEST_OPTIONS, f"--alluredir={results}", "--clean-alluredir"])
    if shell is not None:
        shell.user_ns["pytest"] = pytest
    _connect_decorators()


def _connect_decorators() -> None:
    """Allure's decorators in notebook cells.

    @allure.feature, @allure.severity, @allure.link ... ask allure-pytest what to do, and allure-pytest only answers
    while pytest runs. In a file, pytest is already running when the file is imported. In a notebook, the cell defines
    the test first and pytest runs after it, so these decorators would be lost without a word (only @allure.title
    survives). This gives the same answers as allure-pytest (allure_pytest/helper.py), all the time.
    """
    import allure_commons
    import pytest

    name = "tdd-class-notebook-decorators"
    if allure_commons.plugin_manager.get_plugin(name) is not None:
        return

    class Decorators:
        @allure_commons.hookimpl
        def decorate_as_title(self, test_title):
            def decorator(func):
                function = func._get_wrapped_function() if hasattr(func, "_get_wrapped_function") else func
                function.__allure_display_name__ = test_title
                return func
            return decorator

        @allure_commons.hookimpl
        def decorate_as_description(self, test_description):
            return pytest.mark.allure_description(test_description)

        @allure_commons.hookimpl
        def decorate_as_description_html(self, test_description_html):
            return pytest.mark.allure_description_html(test_description_html)

        @allure_commons.hookimpl
        def decorate_as_label(self, label_type, labels):
            return pytest.mark.allure_label(*labels, label_type=label_type)

        @allure_commons.hookimpl
        def decorate_as_link(self, url, link_type, name):
            return pytest.mark.allure_link(url, name=url if name is None else name, link_type=link_type)

    allure_commons.plugin_manager.register(Decorators(), name=name)


def png(figure) -> bytes:
    """A matplotlib figure as a PNG picture, for allure.attach(..., attachment_type=allure.attachment_type.PNG)."""
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=100)
    return buffer.getvalue()


# ============================================================================================ results and reports
def results(folder: Path | None = None) -> list[dict]:
    """Every test result in allure-results, as Allure-pytest wrote it (one JSON file per test and run)."""
    folder = folder or home()
    found = []
    for path in sorted((folder / "allure-results").glob("*-result.json")):
        try:
            found.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return sorted(found, key=lambda r: r.get("start", 0))


def test_name(result: dict) -> str:
    """The function name of a result: test_add."""
    return result.get("fullName", "").split("#")[-1].split("[")[0]


def labels(result: dict, name: str) -> list[str]:
    return [label["value"] for label in result.get("labels", []) if label["name"] == name]


def steps(result: dict) -> list[dict]:
    """All steps of a result, the steps inside steps too."""
    found, todo = [], list(result.get("steps", []))
    while todo:
        step = todo.pop(0)
        found.append(step)
        todo = step.get("steps", []) + todo
    return found


def attachments(result: dict) -> list[dict]:
    """All attachments of a result, also those added inside a step."""
    return result.get("attachments", []) + [a for s in steps(result) for a in s.get("attachments", [])]


def history_entries(folder: Path | None = None) -> list[dict]:
    """The lines of allure-history.jsonl: one per report, oldest first."""
    path = (folder or home()) / "allure-history.jsonl"
    if not path.is_file():
        return []
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            pass
    return entries


def counts(statuses) -> str:
    """'5 tests: 3 passed, 2 failed'."""
    found = Counter(statuses)
    total = sum(found.values())
    parts = [f"{found[s]} {s}" for s in ("passed", "failed", "broken", "skipped") if found[s]]
    return f"{total} test{'s' if total != 1 else ''}: " + ", ".join(parts or ["none"])


def _has_history(folder: Path) -> bool:
    path = folder / "allurerc.mjs"
    return path.is_file() and re.search(r"^\s*historyPath\s*:", path.read_text(encoding="utf-8"), re.M) is not None


def report(key: str | None = None, folder: Path | None = None, show: bool = True) -> None:
    """allure generate in the Allure folder: the report of the test results in allure-results."""
    folder = folder or home(key)
    if not (folder / "allurerc.mjs").is_file():
        print("[FAIL] this folder has no allurerc.mjs. Hint: run the first cell of the notebook (A.start).")
        return
    found = results(folder)
    if not found:
        print(f"[FAIL] {where(folder / 'allure-results')} is empty. Hint: run the tests first, then this cell.")
        return
    print("$ npx allure generate allure-results --clean")
    done = _allure("generate", "allure-results", "--clean", folder=folder)
    if done is None:
        return
    code, out = done
    if code:
        print(out.rstrip())
        print(f"(exit code {code}: Allure reports a problem)")
        return
    tests: dict[str, list[dict]] = {}
    for result in found:
        tests.setdefault(result.get("historyId", result.get("uuid")), []).append(result)
    latest = [runs[-1] for runs in tests.values()]
    print(f"Report: {where(folder / 'allure-report' / 'index.html')}")
    print(f"In the report: {counts(r['status'] for r in latest)}")
    if show:
        for result in latest:
            retries = len(tests[result.get("historyId", result.get("uuid"))]) - 1
            extra = f"  (and {retries} retries)" if retries else ""
            print(f"  {result['status']:7} {result['name']}{extra}")
    if _has_history(folder):
        runs = len(history_entries(folder))
        print(f"History: Allure remembers {runs} run{'s' if runs != 1 else ''} (allure-history.jsonl)")


def open_report(key: str | None = None) -> None:
    """Open the report in the browser. It is one file: no server is needed."""
    index = home(key) / "allure-report" / "index.html"
    if not index.is_file():
        print("[FAIL] there is no report yet. Hint: run A.report() first.")
        return
    print(f"Opening {where(index)} in your browser.")
    print("Nothing opens? In the VS Code Explorer, right-click the file, Reveal in File Explorer, double-click it.")
    if not os.environ.get("TDD_ALLURE_HOME"):
        webbrowser.open(index.as_uri())


# ============================================================================================ lesson 12
def use_case_file(path: str) -> None:
    """Run another case file instead of your own: a file or folder, from the class folder. The solution notebooks
    use the teacher's (solutions/l12_allure_water_meter/test_12_case_file.py)."""
    global _case_file
    if not (ROOT / path).exists():
        print(f"[FAIL] there is no {path} in the class folder.")
        return
    _case_file = path.replace("\\", "/")
    print(f"The case file is now {_case_file}")


def run_case_file(clean: bool = True, folder: Path | None = None) -> bool:
    """Run your case file (the water meter tests you wrote in lesson 6) with pytest, into allure-results of the
    Allure folder. Every run records a new day: the meter starts at the moment it runs. False: nothing ran."""
    if not isinstance(clean, bool):
        print("[FAIL] clean is True or False. Hint: clean=True")
        return False
    folder = folder or home()
    folder.mkdir(parents=True, exist_ok=True)
    results_folder = folder / "allure-results"
    shown = f"pytest {_case_file} --alluredir={where(results_folder)}" + (" --clean-alluredir" if clean else "")
    print(f"$ {shown}")
    args = [sys.executable, "-m", "pytest", _case_file, f"--alluredir={results_folder}", "-o", "addopts=", "-q",
            "--no-header", "--tb=no", "-rN", "-p", "no:cacheprovider", *(["--clean-alluredir"] if clean else [])]
    code, out = _run(args)
    if code == 5:                                                         # pytest: no tests collected
        print(f"[FAIL] there are no tests in {_case_file} yet.")
        print("       Hint: write your tests in lesson 6 first (lessons/l06_water_meter/test_water_meter.py).")
        return False
    with (folder / "runs.jsonl").open("a", encoding="utf-8") as runs:      # for the checks: how it was run
        runs.write(json.dumps({"case_file": _case_file, "clean": clean}) + "\n")
    summary = [ln for ln in out.splitlines() if re.search(r"\d+ (passed|failed|error)", ln)]
    errors = [ln for ln in out.splitlines() if ln.startswith(("ERROR ", "E "))]
    print(f"  {summary[-1].strip(' =') if summary else out.strip()[-300:]}")
    for line in errors[:3]:
        print(f"  {line}")
    return True


def wrong_way() -> None:
    """Lesson 12b: how most people start. Three runs into one folder, no cleaning, no history."""
    folder = home() / "wrong-way"
    if folder.is_dir():
        shutil.rmtree(folder)
    _settings(folder, "The wrong way", None)
    for _ in range(3):
        if not run_case_file(clean=False, folder=folder):
            return
    report(folder=folder)
    found = results(folder)
    print(f"allure-results holds {len(found)} results of {len({r.get('historyId') for r in found})} tests.")
    print("Allure reads everything in allure-results as ONE run. A test that is there 3 times = 1 result + 2 retries.")
    print("The trend graph (Status dynamics in Graphs) has 1 column. The first two runs are hidden as retries.")


def settings(history: str | None = None) -> None:
    """Lesson 12b: write allurerc.mjs of this notebook's Allure folder, and show it."""
    if history is not None and not (isinstance(history, str) and history.endswith(".jsonl")):
        print('[FAIL] the history is a file name that ends with .jsonl. Hint: "./allure-history.jsonl"')
        return
    folder = home()
    _settings(folder, PLACES[_current].name, history)
    show_settings()


def show_settings() -> None:
    path = home() / "allurerc.mjs"
    print(f"--- {where(path)}")
    print(path.read_text(encoding="utf-8").rstrip() if path.is_file() else "(not there yet: run the first cell)")


def history(key: str | None = None) -> None:
    """The runs Allure remembers, oldest first."""
    folder = home(key)
    entries = history_entries(folder)
    if not entries:
        why = "" if _has_history(folder) else " Its settings have no historyPath."
        print(f"Allure remembers no runs: there is no allure-history.jsonl yet.{why}")
        return
    print(f"Allure remembers {len(entries)} run{'s' if len(entries) != 1 else ''} (allure-history.jsonl):")
    for n, entry in enumerate(entries, 1):
        print(f"  run {n}: {counts(t['status'] for t in entry.get('testResults', {}).values())}")


STATUS_COLORS = {"passed": "#0aac23", "failed": "#dc3c3d", "broken": "#fbb315", "skipped": "#9c9c9c"}


def trend(key: str | None = None):
    """The trend graph of the report (Status dynamics), drawn from allure-history.jsonl: no browser needed."""
    from matplotlib.figure import Figure

    entries = history_entries(home(key))
    if not entries:
        print("Nothing to draw: Allure remembers no runs yet (see A.history()).")
        return None
    per_run = [Counter(t["status"] for t in e.get("testResults", {}).values()) for e in entries]
    runs = list(range(1, len(entries) + 1))
    figure = Figure(figsize=(8, 3.2), dpi=100, layout="constrained", facecolor="white")
    ax = figure.subplots()
    ax.set_title("Status dynamics, drawn from allure-history.jsonl", loc="left", fontsize=11, color="#191919", pad=20)
    ax.text(0, 1.03, "the same numbers as the trend graph in the report: one column per run",
            transform=ax.transAxes, fontsize=9, color="#666666", va="bottom")
    width = min(0.6, 0.035 * len(runs))                           # thin columns: about 24 pixels
    bottom = [0] * len(runs)
    for status, color in STATUS_COLORS.items():
        heights = [c[status] for c in per_run]
        if any(heights):
            ax.bar(runs, heights, width=width, bottom=bottom, color=color, label=status, edgecolor="white",
                   linewidth=2)
            bottom = [b + h for b, h in zip(bottom, heights)]
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c2c2c2")
    ax.tick_params(colors="#666666", labelsize=8, length=0)
    ax.grid(axis="y", color="#e7e7e7", linewidth=1)
    ax.set_axisbelow(True)
    ax.set_xticks(runs, [f"run {n}" for n in runs] if len(runs) <= 12 else [str(n) for n in runs])
    ax.set_xlim(0.4, len(runs) + 0.6)
    ax.set_ylabel("tests", fontsize=8, color="#666666")
    figure.legend(loc="outside lower center", fontsize=8, frameon=False, labelcolor="#666666", ncols=4)
    return figure


def log(key: str | None = None) -> None:
    """allure log: the results in text, from Allure itself."""
    folder = home(key)
    print("$ npx allure log allure-results")
    done = _allure("log", "allure-results", folder=folder)
    if done:
        print(done[1].rstrip())


def csv(key: str | None = None) -> None:
    """allure csv: the results as a table (a .csv file for Excel or pandas), from Allure itself."""
    folder = home(key)
    print("$ npx allure csv allure-results -o results.csv")
    done = _allure("csv", "allure-results", "-o", "results.csv", folder=folder)
    path = folder / "results.csv"
    if not done or not path.is_file():
        print(done[1].rstrip() if done else "")
        return
    rows = list(csv_module.DictReader(path.read_text(encoding="utf-8").splitlines()))
    print(f"{where(path)}: {len(rows)} rows. Name, Status and Feature of each:")
    for row in rows:
        print(f"  {row.get('Status', ''):7} {row.get('Name', ''):45} {row.get('Feature', '')}")


# ============================================================================================ checks
class Report:
    """The [PASS] / [FAIL] lines of one step, in the same words as the other checks of the class."""

    def __init__(self, step: str, title: str):
        self.lines, self.failed, self.passed = [f"Step {step}: {title}"], 0, 0

    def add(self, ok: bool, what: str, hint: str = "") -> bool:
        self.lines.append(f"  [{'PASS' if ok else 'FAIL'}] {what}")
        if not ok and hint:
            self.lines.append(f"         Hint: {hint}")
        self.passed, self.failed = self.passed + ok, self.failed + (not ok)
        return ok

    @property
    def ok(self) -> bool:
        return self.failed == 0 and self.passed > 0

    def text(self) -> str:
        end = ("  All done. Go on to the next step." if self.ok else
               "  Not finished yet. Fix the first [FAIL], run the cells of the step again, then this check.")
        return "\n".join([*self.lines, end])


def _latest(folder: Path, module: str = "") -> dict[str, dict]:
    """{test name: its newest result} in allure-results; module: only the tests of that file or notebook."""
    found = {}
    for result in results(folder):
        if module and not result.get("fullName", "").split("#")[0].endswith(module):
            continue
        found[test_name(result)] = result
    return found


def _need(rep: Report, tests: dict[str, dict], names: tuple[str, ...], where_from: str) -> bool:
    missing = [n for n in names if n not in tests]
    return rep.add(not missing, f"the results of {where_from} are there" if not missing else
                   f"no results of {', '.join(missing)}",
                   "run the tests cell of this step (Shift+Enter), then this check")


def _titled(rep: Report, result: dict, name: str) -> None:
    title = result.get("name", "")
    rep.add(bool(title) and title != name and BLANK not in title, f'{name} has a title: "{title}"',
            "fill the blank of @allure.title with the text from the table, with the quotes")


def _check_10_1(rep: Report) -> None:
    folder = home("10")
    tests = _latest(folder, "test_10_1")
    if not _need(rep, tests, ("test_add", "test_subtract", "test_divide_by_zero", "test_multiply"), "step 10.1"):
        rep.lines[-1] += ("\n         (pytest lessons/l10_allure_setup/step_1 --alluredir=allure-results "
                          "--clean-alluredir, in the class folder)")
        return
    index = folder / "allure-report" / "index.html"
    newest = max(p.stat().st_mtime for p in (folder / "allure-results").glob("*-result.json"))
    rep.add(index.is_file() and index.stat().st_mtime >= newest, "the report is made from these results",
            "npx allure generate allure-results --clean (in the class folder)")
    rep.add(tests["test_add"].get("name") == "2 and 3 is 5", "the decorator @allure.title shows: \"2 and 3 is 5\"")
    rep.add(tests["test_multiply"]["status"] == "failed", "test_multiply is red in the report: the planted bug")


def _check_10_2(rep: Report) -> None:
    entries = [e for e in history_entries(home("10"))
               if any("test_10_1" in t.get("fullName", "") for t in e.get("testResults", {}).values())]
    rep.add(len(entries) >= 2, f"the history holds {len(entries)} runs of step 10.1 (2 or more needed)",
            "run the tests and make the report once more: both commands of step 10.1 again")


def _check_11(step: str) -> callable:
    def check(rep: Report) -> None:
        tests = _latest(home("11"), "lesson_11")
        names = {"11.1": ("test_add", "test_subtract", "test_divide_by_zero"),
                 "11.2": ("test_add", "test_subtract"),
                 "11.3": ("test_add", "test_subtract", "test_divide_by_zero"),
                 "11.4": ("test_add", "test_subtract"),
                 "11.5": ("test_multiply",)}[step]
        if not _need(rep, tests, names, f"step {step}"):
            return
        if step == "11.1":
            rep.add(all(tests[n]["status"] == "passed" for n in names), "the three tests are green")
            rep.add((home("11") / "allure-report" / "index.html").is_file(), "the report is made",
                    "run the cell with A.report()")
        elif step == "11.2":
            for n in names:
                _titled(rep, tests[n], n)
            rep.add(bool(tests["test_add"].get("description")), "test_add has a description")
        elif step == "11.3":
            for n in names:
                feature = labels(tests[n], "feature")
                rep.add(bool(feature) and BLANK not in feature[0], f"{n} belongs to the feature {feature[:1]}",
                        "fill the blank of @allure.feature with the text from the table, with the quotes")
            severity = labels(tests["test_divide_by_zero"], "severity")
            rep.add(severity == ["critical"], f"test_divide_by_zero has the severity {severity[:1] or 'normal'}",
                    "@allure.severity(allure.severity_level.CRITICAL)")
        elif step == "11.4":
            done = [s["name"] for s in steps(tests["test_add"])]
            rep.add(len(done) >= 3 and BLANK not in " ".join(done), f"test_add has {len(done)} steps: {done}",
                    "fill the blanks of the two allure.step lines of test_add")
            failed = [s["name"] for s in steps(tests["test_subtract"]) if s.get("status") == "failed"]
            rep.add(tests["test_subtract"]["status"] == "failed" and bool(failed),
                    f"test_subtract is red, and the report shows the step it failed in: {failed}",
                    "run the calculator cell of step 11.4 (it has the bug) and then the tests cell")
        else:
            kinds = [a.get("type") for a in attachments(tests["test_multiply"])]
            rep.add("text/plain" in kinds, "test_multiply has a text attachment",
                    "allure.attach(..., attachment_type=allure.attachment_type.TEXT)")
            rep.add("image/png" in kinds, "test_multiply has a picture (PNG)",
                    "allure.attach(A.png(figure), name=..., attachment_type=allure.attachment_type.PNG)")
    return check


def _case_results(key: str) -> list[dict]:
    """The results of the last run of the case file in this notebook's Allure folder, one per test."""
    return results(home(key))


def _label(result: dict) -> str:
    """A test as the student wrote it: the function name, with its parameters if it has any."""
    params = ", ".join(str(p.get("value")) for p in result.get("parameters", []))
    return test_name(result) + (f"[{params}]" if params else "")


def _has_title(result: dict) -> bool:
    """@allure.title was used: the name in the report is not the function's own name."""
    return result.get("name", "").split("[")[0] not in ("", test_name(result)) and BLANK not in result.get("name", "")


def _few(names: list[str]) -> str:
    return ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")


def _check_12a(step: str) -> callable:
    def check(rep: Report) -> None:
        tests = _case_results("12a")
        if not rep.add(bool(tests), f"the results of your case file are there: {len(tests)} tests" if tests else
                       "there are no results of your case file", "write tests in lesson 6 first, then run the cell "
                       "with A.run_case_file() (this check reads what the last run left in allure-results)"):
            return
        if step == "12.1":
            index = home("12a") / "allure-report" / "index.html"
            newest = max(p.stat().st_mtime for p in (home("12a") / "allure-results").glob("*-result.json"))
            rep.add(index.is_file() and index.stat().st_mtime >= newest, "the report is made from them",
                    "run the cell with A.report()")
        elif step == "12.2":
            bare = [_label(r) for r in tests if not labels(r, "feature")]
            rep.add(not bare, "every test belongs to a requirement (feature)" if not bare else
                    f"no @allure.feature above: {_few(bare)}",
                    'above each test of your file: @allure.feature("R2: the status says OK"), with its requirement. '
                    'Save the file, then run the cells of the step again')
            untitled = [_label(r) for r in tests if not _has_title(r)]
            rep.add(not untitled, "every test has a title in words" if not untitled else
                    f"no @allure.title above: {_few(untitled)}",
                    'above each test: @allure.title("The status says OK the whole day"), in your own words')
        elif step == "12.3":
            stepped = [_label(r) for r in tests if len(steps(r)) >= 2]
            rep.add(bool(stepped), f"tests with 2 steps or more: {len(stepped)} ({_few(stepped)})" if stepped
                    else "no test with 2 steps or more", 'inside one test: with allure.step("Record one day"): '
                    "... and a second with allure.step(...) around the next part")
        elif step == "12.5":
            pictures = [_label(r) for r in tests if "image/png" in [a.get("type") for a in attachments(r)]]
            rep.add(bool(pictures), f"tests with a picture: {len(pictures)} ({_few(pictures)})" if pictures
                    else "no test with a picture",
                    "allure.attach(png(per_hour_chart(telegrams)), name=..., attachment_type=allure.attachment_type."
                    "PNG), with from evidence_12 import png, per_hour_chart at the top of the file")
        else:
            red = [r for r in tests if r["status"] in ("failed", "broken")]
            if rep.add(bool(red), f"red tests, your findings: {len(red)}" if red else "no red test: no finding",
                       "are the tests of lesson 6 that found the clues in your case file?"):
                bare = [_label(r) for r in red if not attachments(r)]
                rep.add(not bare, "every red test carries its evidence (a picture or a text)" if not bare else
                        f"red, but without evidence: {_few(bare)}",
                        "attach a chart of evidence_12 with allure.attach(png(...)), or what you found as text: "
                        "allure.attach(str(wrong), name=..., attachment_type=allure.attachment_type.TEXT)")
    return check


def _same_tests(entries: list[dict]) -> bool:
    ids = [frozenset(e.get("testResults", {})) for e in entries]
    return bool(ids) and bool(ids[0]) and all(i == ids[0] for i in ids)


def _check_12b(step: str) -> callable:
    def check(rep: Report) -> None:
        folder = home("12b")
        if step == "12.7":
            found = results(folder / "wrong-way")
            tests = len({r.get("historyId") for r in found})
            rep.add(tests > 0 and len(found) == 3 * tests,
                    f"the wrong way: {len(found)} results of {tests} tests in one allure-results",
                    "run the cell with A.wrong_way() (it needs tests in lesson 6)")
            return
        rep.add(_has_history(folder), "the settings have a historyPath",
                'the cell of step 12.8: A.settings(history="./allure-history.jsonl")')
        entries = history_entries(folder)
        if step == "12.8":
            runs = [json.loads(line) for line in (folder / "runs.jsonl").read_text(encoding="utf-8").splitlines()
                    ] if (folder / "runs.jsonl").is_file() else []
            tests = results(folder)
            rep.add(bool(runs) and runs[-1]["clean"] and len(tests) == len({t.get("historyId") for t in tests}),
                    "allure-results was emptied before the run (--clean-alluredir): one result per test",
                    "clean=True: pytest then gets --clean-alluredir")
            rep.add(len(entries) >= 1, f"Allure remembers {len(entries)} runs", "run A.report() after the tests")
        elif step == "12.9":
            rep.add(len(entries) >= 5, f"Allure remembers {len(entries)} runs (5 or more needed)",
                    "run the cell with the five days; it makes a report after every day")
            if len(entries) >= 5:
                rep.add(_same_tests(entries[-5:]),
                        "the last five runs have the same tests: their history stays together",
                        "do not change your test file between the runs; then run the five days again")
        elif step == "12.10":
            rep.add(len(entries) >= 8, f"Allure remembers {len(entries)} runs (8 or more: run the cell twice)",
                    "run the cell of step 12.10 again, and again")
    return check


CHECKS = {
    "10.1": ("Your first Allure report", _check_10_1),
    "10.2": ("Run it again: the history works", _check_10_2),
    "11.1": ("Your first report from a notebook", _check_11("11.1")),
    "11.2": ("A title and a description", _check_11("11.2")),
    "11.3": ("Feature and severity", _check_11("11.3")),
    "11.4": ("Steps, and a red test in the report", _check_11("11.4")),
    "11.5": ("Attachments: a note and a picture", _check_11("11.5")),
    "12.1": ("Your case file in Allure", _check_12a("12.1")),
    "12.2": ("Name the requirements", _check_12a("12.2")),
    "12.3": ("Steps: what the detective did", _check_12a("12.3")),
    "12.5": ("Attach the picture", _check_12a("12.5")),
    "12.6": ("Evidence next to every finding", _check_12a("12.6")),
    "12.7": ("The trap: one folder, no history", _check_12b("12.7")),
    "12.8": ("History on, results cleaned", _check_12b("12.8")),
    "12.9": ("Five days, one graph", _check_12b("12.9")),
    "12.10": ("Again and again", _check_12b("12.10")),
}


def check_report(step: str) -> Report | None:
    if step not in CHECKS:
        return None
    title, rule = CHECKS[step]
    rep = Report(step, title)
    rule(rep)
    return rep


def check(step: str) -> None:
    """Print the check of one step. It reads the Allure files on disk, so it says the same as python check.py."""
    rep = check_report(str(step))
    if rep is None:
        print(f"There is no check for step {step}. Did you type the number as in the cell above?")
        return
    print(rep.text())


def cli(asked: str, reset: bool = False) -> int:
    """python check.py 11.2, or 11 for every step of lesson 11."""
    if reset:
        print("The Allure lessons have no files to reset: run the cells of the step again.")
        return 0
    lesson = asked.split(".")[0]
    found = [s for s in CHECKS if s == asked or (asked == lesson and s.split(".")[0] == lesson)]
    if not found:
        print(f"There is nothing to check for: {asked}")
        return 1
    reports = [check_report(s) for s in found]
    if len(reports) == 1:
        print(reports[0].text())
    else:
        for step, rep in zip(found, reports):
            print(f"  [{'PASS' if rep.ok else 'FAIL'}] step {step}  {CHECKS[step][0]}")
        print(f"  {sum(r.ok for r in reports)} of {len(reports)} steps done.")
    return 0 if all(r.ok for r in reports) else 1


# ============================================================================================ VS Code task
def test_and_report(target: str) -> int:
    """Test a folder (or file) into allure-results of the class folder, then make the report: the VS Code task."""
    path = (ROOT / target).resolve()
    if not path.exists() or ROOT not in path.parents and path != ROOT:
        print(f"[FAIL] {target} is not in the class folder. Hint: open a test file of a lesson first.")
        return 1
    if path.is_file():
        path = path.parent
    rel = where(path)
    print(f"$ pytest {rel} --alluredir=allure-results --clean-alluredir")
    code, out = _run([sys.executable, "-m", "pytest", rel, "--alluredir=allure-results", "--clean-alluredir",
                      "-p", "no:cacheprovider"])
    print(out.rstrip())
    report("10", folder=ROOT)
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "report":
        sys.exit(test_and_report(sys.argv[2]))
    print(__doc__)
