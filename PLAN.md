# Rework plan: testing, TDD and BDD class

Status 2026-11-24: phases A and B are built on the local branch `rework` (not committed, not pushed). The pilot,
lessons 0 to 2, waits for your verdict. Phases C to G are still a plan. 2026-12-02: lessons 1 and 2 are notebooks
now (section 2). 2026-12-02: lesson 7 is built as three notebooks, with pre-commit (black, flake8, standard hooks) as
its core; it has not run on github.com yet (phase E). 2026-12-03: lessons 10 to 12 (Allure) are built: a setup guide
for Windows, macOS and Linux, a calculator notebook, and two water meter notebooks with pictures of the evidence and
a working history (section 4); publishing from GitHub Actions is still open (phase G). 2026-12-03, later: lesson 6
is back on the original `water_meter.py` (unchanged, its missing `__main__` is a teaching moment), students write their
own tests, and the teacher's examples and answers are in `solutions/l06_water_meter` only; lesson 12 works on the
students' own tests (section 3). 2026-12-03, later: lessons 3 to 5 are built as notebooks, on the owner's request: a
proper TDD lesson with empty test functions to fill, BDD with Gherkin and Python generated from it, and advanced
testing (section 3, "Lessons 3 to 5"). Lessons 8 and 9 are still a plan.

This is a class of its own and lives in `D:\workspace\tdd-class` (moved out of race-mini-comp on 2026-12-03). Reference for lesson 7: `tdd-class/actions_tdd` (GenomZ/actions_tdd).
Slides are out of scope for now.

## 1. What was there before

Everything was run in a scratch copy (Python 3.12, pytest 9.2, scikit-learn 1.9, scipy 1.18).

| What | What happens |
|---|---|
| `pytest` in the repo root | 3 collection errors, no test runs. Causes: `from SOLUTIONS...` is not importable, and file names repeat between lessons and `SOLUTIONS/` |
| `.pre-commit-config.yaml` | runs that same `pytest`, so it would block every commit |
| `2_writing_tests` | 16 pass, but `median` (`NameError`) and `mode` (`IndexError`) are broken and no test calls them. Tests on unseeded random data would turn this file red by chance in about 18% of runs |
| `3_test_to_fail` (water meter) | importing the simulator prints 1211 lines. Its solution gives 3 or 4 failures depending on the run |
| `4_test_to_pass` (iris) | 2 of 4 tests fail in its own solution |
| `bdd.py` | collects 0 tests: the steps are never connected to `bdd.feature` |
| `best_coding_practices.py` | does not compile (`IndentationError`, line 135) |
| Empty or stray | `2_unittests.py`, `cookiecutter/main.py`, 11 committed `.pyc` files, a Sphinx `conf.py` saved as `1_project_planning.py` |
| Missing | README, requirements, `.gitignore`, any GitHub Actions workflow, any `Calculator` class (only the "2 and 3 is 5" scenario) |

### The water meter needs repair before it can be taught gently

**Decided 2026-12-03: no repair.** The owner keeps the original file: its quirks are part of the mystery, and that
importing it runs and prints is a teaching moment. The table below is now the list of what students can find; the
teacher's answers, with measured numbers, are in `solutions/l06_water_meter/README.md`. The repaired version
(`meter_lab.py`, steps 6.1 to 6.8) is archived in `legacy/l06_repaired_meter/`.

| Problem | Effect | Fix |
|---|---|---|
| Starts at `datetime.now()`, no seed | every student sees different evidence. A 60-minute run never shows the 13:00 error, the duplicates or the midnight gap (0 of 300 runs) | `start` and `seed` arguments; each case ships a fixed recording |
| At 13:00 the meter sometimes says OK | 9% of 10-hour runs | always ERROR at 13:00 |
| Volume grows 9.9 per telegram, although telegrams are 54 to 66 s apart | measured flow swings between 9.0 and 11.0 dm³/min and hides the leak | volume follows elapsed time |
| Volume stops during the midnight power cut | the gateway is down, not the meter; it looks like a second leak | the meter keeps counting, only telegrams are lost |
| A run lasts N telegrams, not N minutes | the number of hours drifts, so the "one static per hour" test can fail on a perfect meter | stop on the clock |

The "NO PEEKING / I WILL SEE YOU SCROLLING THAT FAR" docstring stays.

### The reference repository `actions_tdd`

Its `Calculator` (add, subtract, multiply, divide, `ValueError("Cannot divide by zero")`) is the running example of
the whole class: lesson 2 builds exactly this class. Its 5 unittest tests pass and are the model for lesson 5. Its
workflow (test, build docs, deploy to Pages) is the goal of lesson 7; the site is live.

Two things in it become steps of lesson 7, because they are easy to catch:

| What | Effect | Step |
|---|---|---|
| `code  <-- ADD THIS LINE` is still in `docs/source/index.rst` | Sphinx only warns, and the API page is not linked from the front page | build with `-W`: warnings become errors, the workflow goes red |
| tests run only on pushes to `main` | a pull request is not tested before it is merged | add `pull_request` |

## 2. Format: notebooks where pytest works inside them, Python files elsewhere

**Lesson 0 is a notebook too (2026-12-03):** `lessons/l00_setup/lesson_0.ipynb`, readable before anything is installed; it makes the `.venv` from the kernel picker, installs pytest with `%pip` (what pip and `requirements.txt` are), and runs step 0.1, which stays a file for the Testing panel. Its `README.md` is a short start page.

**Lessons 1 and 2 are notebooks (2026-12-02):** `lessons/l01_testing/lesson_1.ipynb`, `lessons/l02_tdd/lesson_2.ipynb`.
`ipytest` runs real pytest on the tests of a cell that starts with `%%ipytest`: the same `PASSED` / `FAILED`, `>`
and `E` lines as in a file, and the tests are called `lesson_1.py::test_add`. In each step the calculator cell comes
first and the tests cell below it; TDD is "run both cells, red; change the calculator, run both again, green".
`check("1.3")` in the notebook takes the cells of the step as they were last run (IPython's history), runs them again
away from the notebook and plants the same bugs as the file checker; `python check.py 1.3` does the same with the
saved notebook, and `--reset 1.3` puts the cells of one step back. The notebooks come from the builder that lesson 7
uses too (`tools/notebooks/`).

Tried with ipytest 0.14.2 and pytest 9.2:

| Works in a notebook | Does not, so it stays a `.py` lesson |
|---|---|
| test functions, pytest's readable asserts, `pytest.raises` | the VS Code Testing panel: it does not see tests in notebooks (lesson 0 still shows it) |
| an empty blank `____` is one red test with `NameError`, as in a file | coverage: cells have no source file, so pytest-cov reports nothing for them. Bonus lesson 13 stays files |
| each `%%ipytest` cell runs only its own tests, so steps do not mix | discovery over files and folders, `conftest.py` across files |
| fixtures, `capsys`, `monkeypatch`, `tmp_path`, `unittest.TestCase`, `%%ipytest -k`, `-m` (lesson 5) | |
| pytest-bdd: `%%writefile x.feature` cells, `scenarios()`, Scenario Outline, tags (lesson 4), with the stand-in of `notebook_kit._connect_bdd` | |

The file lessons: each step is a small folder, with a guide to read, a `.py` file with blanks, and the VS Code
Testing panel. General decorators (lesson 9) may become a notebook too. Looking at the raw telegrams (6.1) became a
small script.

Same recipe as the cv-class practical track:

1. a two-sentence **why**;
2. a **table** with exactly what to type;
3. **Your turn**: 1 to 3 blanks `____`, one expression each;
4. **run it** in the Testing panel (click path and terminal command both given), or in a notebook: Shift+Enter;
5. **You should see:** the real output, including the red one when red is expected;
6. a **check** with `[PASS]` / `[FAIL]` and a hint.

Nobody gets stuck: every step starts from its own complete files, so an unfinished step never breaks the next.

**Checking a student's test.** A test like `assert True` would pass, so `python check.py 1.5` (Ctrl+Shift+B in VS Code) runs the
student's test against a correct calculator (must be green) and a broken one (must be red). That is also the main lesson
of the class: a good test fails when the code is wrong.

**Hard parts** are kept out of the student path, in `instructor/`, one short demo per lesson for you to show if
there is time.

### Keeping steps from interfering (tested)

| Layout | Result |
|---|---|
| Same helper name in two folders (`calculator.py` twice) | step 2 silently tests step 1's code |
| Same test file name in two folders | collection error, nothing runs |
| `--import-mode=importlib` | names may repeat, but `import calculator` next to the test no longer works |
| **Unique names with the step number**: `calculator_2_1.py`, `test_2_1.py` | works from the root and from inside a step, and each folder may have its own `conftest.py` |

So: unique names. An unfilled blank shows as one red test (`NameError: name '____' is not defined`) and leaves
the others alone. A syntax error in one file stops the whole run by default, so the shared settings include
`--continue-on-collection-errors`.

## 3. Lessons

One `Calculator` grows through the class. Times are estimates, to be corrected after the pilot: 710 minutes of
lessons in 840 minutes of class (16 hours, 2 of them lunch), so 120 minutes of breaks and 10 spare (45 before lesson 7
grew to 110 minutes). The timetable is in
`instructor/README.md`; it assumes two days.

| # | Lesson | Steps | min |
|---|---|---|---|
| 0 | Setup | install, pick the interpreter, open the Testing panel, run one green and one red test | 20 |
| 1 | Testing | print vs `assert`; first test; reading a red test; edge cases (the tester in the bar: 0, -1, 999999999); catch a planted bug | 45 |
| 2 | TDD | red-green-refactor: tests given for `add`, `subtract`; then write the test first for `multiply`; divide by zero; refactor safely | 60 |
| 3 | TDD with a test list (notebook, built) | the list as empty tests (all green: they lie); fill one test per step, red, code, green: MR, M+ the simple way, M+ the real way, M− as a new method, MC alone; a shared-history bug found by a test; `pytest.skip` for unwritten tests | 40 |
| 4 | BDD (notebook, built) | Gherkin; connect a sentence to a step; `pytest-bdd generate` and fill in; `parsers.parse`; Scenario Outline with Examples; BDD first on the memory buttons; examples: Background, an error, tags | 50 |
| 5 | Advanced testing (notebook, built) | fixtures; `approx` with `rel`; `raises(match=)`; `capsys`; `monkeypatch`; `Mock`; `tmp_path`; unittest side by side; `-k`, `-x` | 55 |
| 6 | Water meter: a Sherlockina investigation | students write their own tests; see below | 90 |
| 7 | pre-commit and GitHub Actions (3 notebooks) | see below | 110 |
| 8 | pytest decorators | `parametrize` (shrinks the repetition of lessons 1 to 4); ids; `skip`, `skipif`; `xfail`; own markers; stacking | 45 |
| 9 | General decorators (notebook) | functions are values; a wrapper; `@`; `functools.wraps`; `@timer`; `@retry`; a mini `parametrize` | 45 |
| 10 | Allure setup guide (built) | Node and Allure 3 on Windows, macOS, Linux; first report; history works; VS Code task; fixes for common errors; Allure 2 for companies that use it; tools without a browser | 30 |
| 11 | Allure on the calculator (notebook, built) | title, description, feature, severity, steps, a red test's failing step, text and picture attachments. BDD steps in the report: open (lesson 4 is built) | 45 |
| 12 | Allure on the water meter (2 notebooks, built) | 12a: the students' own case file of lesson 6 as a report, a matplotlib picture of the evidence next to each finding. 12b: history: the trap, the two settings, five days, a new day per run, flaky tests, what breaks the graph, no browser. Publish from GitHub Actions: open | 75 |
| bonus 13 | How airplane software is tested (DO-178C) | trace tests to requirements; find the gap; statement and decision coverage; MC/DC; the paper (IEEE 11674104) | 30, or 5 to only mention it |

`parametrize` waits for lesson 8 on purpose: students first feel the copy-paste it removes. Where `@pytest.fixture`
or `@given` appears in lessons 4 and 5, it is "type this line, lesson 9 explains the @".

### Lessons 3 to 5 (built 2026-12-03)

The owner asked for "some advanced testing", "a proper TDD lesson where we have empty test functions and we fill
them", and "a lesson where we use Gherkin and generate Python test functions from it, and BDD examples", as
notebooks wherever possible. The plan's lessons 3 (BDD), 4 (pytest toolbox) and 5 (unittest) became:

| # | Notebook | Steps | Checks |
|---|---|---|---|
| 3 | `lessons/l03_test_list/lesson_3.ipynb` | 3.1 to 3.6, and 3.7 without a check | direct calls (as lessons 1 and 2); `Step.fill`: an empty test gets a [FAIL] "is still empty" of its own; the planted bugs run on a fresh class for every test, so the shared-list bug of 3.6 is caught only by a test that looks at the second calculator |
| 4 | `lessons/l04_bdd/lesson_4.ipynb` | 4.1 to 4.5, examples without a check | `runner="pytest"`: the cells become `calculator_4_1.py`, `calculator_4_1.feature`, `test_4_1.py` in a temporary folder, and pytest-bdd runs them |
| 5 | `lessons/l05_advanced/lesson_5.ipynb` | 5.1 to 5.8, "choose what runs" without a check | `runner="pytest"` (fixtures exist only while pytest runs) |

Found while building:

| Finding | Consequence |
|---|---|
| `scenarios()` and `@scenario` in a cell stop with `IndexError`: they read pytest's settings (`CONFIG_STACK`) when the cell runs, before pytest does | `start()` puts a stand-in at the bottom of that stack: features next to the notebook, tags as marks (`notebook_kit._connect_bdd`) |
| pytest-bdd keeps every step in the notebook's names, so a later cell would see the steps of earlier cells | a `pre_run_cell` hook forgets them before every `%%ipytest` cell, as ipytest does with tests |
| `pytest-bdd generate` writes `@when('I multiply <a> and <b>')` for a Scenario Outline; pytest-bdd 8 and newer match the sentence with the values filled in, so that step stays red | the lesson generates only plain scenarios and teaches `parsers.parse` for outlines; instructor notes |
| A failing step shows pytest's own `call_fixture_func` first, in files as in notebooks | the lesson says to read from the `_ _ _` line down |
| The second pytest run in a kernel warns that pytest-bdd was imported before its asserts could be rewritten | `-W ignore::pytest.PytestAssertRewriteWarning` in the notebooks' options |
| `python -m pytest_bdd.scripts generate` prints nothing (no `__main__`) | `generate()` in the notebook calls pytest-bdd's own code; the guide gives the real command for a terminal |

`%%writefile` cells write the feature files next to the notebook (git ignores `lessons/l04_bdd/*.feature`);
`tools/notebooks/run.py` sets `TDD_NOTEBOOK_HOME`, so its runs write them into a temporary folder instead.

### Lesson 6, students write their own tests (2026-12-03)

The owner: solutions completely separate, the original `water_meter.py` as it was, all code to find all mysteries in
the solutions (long statistical tests too), students write their own tests and the teacher shows more examples over
time. Built that way:

| Where | What |
|---|---|
| `lessons/l06_water_meter/` | the guide (the case, R1 to R5, how a detective works, a toolbox of Python pieces, no clues), `water_meter.py` (the 2024 original, byte for byte), `test_water_meter.py` (the 2024 `test_to_fail.py`, import fixed), `case_file.md` |
| `python check.py 6` | `tools/meter_check.py`: the students' tests on the original (dice fixed), on a perfect meter and on six meters with one problem each. Says which red tests are real clues, which are wrong tests, and how many of the 6 problems they point at, never which are left |
| `solutions/l06_water_meter/` | not linked from the lesson: 10 examples in the order to show them (one new idea each), a complete case file (one week, every clue), statistics over 30 days, the answers and the measured numbers (`README.md`) |

The fill-in version below (cases 6.1 to 6.8, on the repaired meter) is archived in `legacy/l06_repaired_meter/`.

Certification requirements on one page, one requirement per case, one test per case. A red test here is a
**finding**, and each case ends with a one-line report: what, when, whose fault.

| Case | Question | Evidence |
|---|---|---|
| 6.0 | Briefing | the requirements, the suspects (meter, gateway, pipes, lab) |
| 6.1 | What does a telegram look like? | a script: print, count |
| 6.2 | Does every Static telegram say OK? | ERROR at 13:00 |
| 6.3 | Is there one Static telegram per hour? | hours 0, 6, 7, 15, 16 missing |
| 6.4 | Is any telegram received twice? | 3:00 and 4:00 twice |
| 6.5 | Are Mobile telegrams 54 to 66 s apart? | the gap after midnight |
| 6.6 | Is the flow exactly 10 dm³/min? | the 0.1 leak |
| verdict | all five red: not certified, then Sherlockina's notes | |
| 6.7 | The fixed lab (shield box) | the same five tests, all green: certified |
| 6.8 | Bonus: a week in the shield box | no solution: the volume counter overflows on day 7 |

### Lesson 7, step by step (built 2026-12-02)

Three notebooks in `lessons/l07_github_actions`. The students work in their own repository `my-calculator` (made in
the class folder, ignored by it), which starts as the calculator of `actions_tdd`. Every mistake is made **on purpose,
in the editor**, and committed; the notebook runs git and pre-commit (`run("git commit ...")`) and shows what a
terminal would. A commented-out `T.plant()` / `T.fix()` cell does the editor part for anybody who cannot.

| Step | Mistake or task | Found by |
|---|---|---|
| 7.1 | own repository, first commit (`git add`, `git commit`) | |
| 7.2 | `.pre-commit-config.yaml`, `pre-commit install`, `run --all-files`: the files of `actions_tdd` fail 4 hooks | pre-commit |
| 7.3 | `import math` nobody uses, `(a + c)` in a new method | flake8 F401, F821 |
| 7.4 | `def modulo( self,a,b ): return a%b` | black (fixes it; add again) |
| 7.5 | spaces at a line end, no last line break | trailing-whitespace, end-of-file-fixer |
| 7.6 | `breakpoint()`, a (fake) private key, an 860 KB data file; fix with `.gitignore` | debug-statements, detect-private-key, check-added-large-files |
| 7.7 | the test job of `actions_tdd` as a workflow, one space too many | check-yaml |
| 7.8 | `import os` smuggled in with `--no-verify` | nothing, yet |
| 7.9 | Publish Branch; the first workflow run is green | GitHub Actions |
| 7.10 | the job `pre-commit` in the workflow: red, it finds 7.8; fix, green | GitHub Actions |
| 7.11 | `pull_request:` trigger; a branch with `a // b`: pre-commit passes, the PR is red | the tests on GitHub |
| 7.12 | Python 3.12, 3.13, 3.14 as a matrix | |
| 7.13 | the `docs` of `actions_tdd`: the gate fixes 4 files, `sphinx-build -W` fails on its 3 warnings, fix 2 lines | Sphinx `-W` |
| 7.14 | jobs `docs` and `deploy` (only on push), Pages from GitHub Actions | |

Checks: `T.check("7.3")` in the notebook, or `python check.py 7.3` / `python check.py 7`. They read the repository and
`my-calculator/.git/lesson7-commits.json`, where `run()` notes what pre-commit said at every commit, so a check knows
that the gate really stopped a commit. `T.catch_up("7.3")` finishes an unfinished step with the course's version.
`tools/notebooks/l07_checks.py` proves that untouched steps fail, 8 typical wrong answers are refused, and every
catch-up leaves a ready repository; `tools/notebooks/run.py` runs all six notebooks against a local stand-in for
GitHub. Every version of the workflow passes the GitHub workflow schema (check-jsonschema), and every command of its
jobs passes locally.

## 4. Allure

Use **Allure 3**: it needs Node 22.18 or newer and no Java. Allure 2 needs Java, which is not on the PATH here.

Tested on this machine with Allure 3.33, allure-pytest 2.16 and pytest 9.2: four runs in a row gave a History
tab with four entries (green, red, green, green) and the status trend on the dashboard. The setup is one config
line, `historyPath: "./allure-history.jsonl"`, plus `--clean` when generating. With `singleFile: true` the
report is one HTML file that can be handed in.

Why history usually breaks. The first three were reproduced here; each becomes a step in lesson 12:

| Cause | What was seen | Rule we teach |
|---|---|---|
| Random values in `parametrize` | four runs gave four different tests with one entry each, even with a fixed `ids=` | parametrize with fixed values; pass a seed, not data |
| pytest started in another folder | same test, different identity | a `pytest.ini` in the root: identity is then the same from every folder (tested, and already in place) |
| `allure-pytest` and `allure-pytest-bdd` together | pytest crashes: `--alluredir` already added | `-p no:allure_pytest` for BDD, `-p no:allure_pytest_bdd` for the rest (both work) |
| History file lost between CI runs | not tried yet | keep it on an `allure-history` branch |

Expected but not tried: BDD tests carry the file path (`bdd\calculator.feature`) in their identity, so a history
file should not be shared between Windows laptops and Linux CI.

**Not tried yet:** everything on GitHub itself (workflows, Pages, the history branch). Pages has one site per
repository, so docs and Allure go out together as `/docs` and `/allure`.

### Built 2026-12-03: lessons 10 to 12

| Lesson | Files | Checks |
|---|---|---|
| 10 | `lessons/l10_allure_setup/README.md` (guide), `step_1/` (4 calculator tests, one red on purpose); `package.json` and `package-lock.json` (Allure 3.33.0, `npm install`), `allurerc.mjs` (history on) in the class folder; VS Code task **Allure: test this folder and make the report** | `python check.py 10.1`, `10.2` |
| 11 | `lessons/l11_allure_calculator/lesson_11.ipynb`, 5 steps | `A.check("11.2")` or `python check.py 11.2` |
| 12 | `lessons/l12_allure_water_meter/`: `12a_case_report.ipynb` (steps 12.1 to 12.6), `12b_history.ipynb` (12.7 to 12.12), `evidence_12.py` (four charts, from `tools/src`). Both notebooks run the students' own tests of lesson 6; the solution notebooks run the teacher's `solutions/l12_allure_water_meter/test_12_case_file.py` | `A.check("12.9")`, `python check.py 12.9` |

The helper of all three is `tools/allure_kit.py` (`A` in the notebooks). Every notebook has its own Allure folder,
`allure-11`, `allure-12a`, `allure-12b`, next to it (git ignores them); `TDD_ALLURE_HOME` moves them away for
`tools/notebooks/run.py`. The checks read the Allure files on disk, so the notebook and `check.py` say the same.
`tools/notebooks/allure_checks.py` proves that 9 typical mistakes are refused; the notebook runs prove that untouched
steps fail and solutions pass. matplotlib 3.11.2 is in `requirements.txt`; the CI workflow installs Node 24 and
runs `npm ci`.

Found while building (each one is in a guide or the instructor notes):

| Finding | Consequence |
|---|---|
| In a notebook cell, `@allure.feature`, `@allure.severity`, `@allure.link` are lost without a word: allure-pytest connects them only while pytest runs, and a cell defines the test before that. `@allure.title` survives | `A.start()` connects them for the whole kernel. In `.py` files there is no problem |
| Every `allure generate` (and `allure classic`) adds one history line, also from the same results | one report per run; step 12.11 shows the duplicate |
| Many runs into one `allure-results` without `--clean-alluredir`: one run, each test with N-1 **retries**, and the report shows the last status only | step 12.7, the trap: the first runs hidden behind the last |
| `--cwd` finds `allurerc.mjs` in that folder, but writes the report and the history relative to the process folder | the helper runs Allure with the Allure folder as its working folder |
| The graph (Status dynamics) shows the last 10 runs; the file keeps all | said in step 12.10; `A.trend()` draws all |
| The original meter, one day per run: R2 green on about 11% of days (13:00 says OK, twice), "no telegram twice" on about 7% | the flaky step 12.10 (measured over 2000 days): with 8 runs, a flaky test is likely, not certain |
| Ubuntu 24.04 `apt` gives Node 18.19: too old | the guide sends Linux to nvm |
| Fresh Windows PowerShell blocks `npx.ps1` | the guide: `npx.cmd` or `Set-ExecutionPolicy`; the helper and the VS Code task call `node` directly |
| Homebrew's and Scoop's `allure` is Allure 2.46.2 (Homebrew brings OpenJDK) | part F of the guide; not tried here, Java is not installed |
| pytest-md-report 0.8.0 prints its table, but wrote no file with `--md-report-output` | said in the alternatives table |

Tried on Windows only (Python 3.12, Node 24.19, Allure 3.33.0): the notebooks in a real kernel, the guide's commands
in Git Bash and PowerShell, the reports in headless Chrome (graphs, history tab, pictures). The macOS and Linux
commands of the guide were not run.

## 5. Layout

```
README.md  check.py  pytest.ini  requirements.txt  .python-version  .gitignore
package.json        Allure 3 for lessons 10 to 12 (npm install); allurerc.mjs: its settings in the class folder
.vscode/            settings, recommended extensions, the task behind Ctrl+Shift+B
.github/workflows/  checks of this repo
lessons/
  l01_testing/
    lesson_1.ipynb              a notebook lesson: the guide and the cells in one file
  l13_bonus_do178c/
    README.md                   a file lesson: the guide ...
    step_2/  test_13_2.py       ... and one folder per step
  l06_water_meter/              the guide, water_meter.py, the students' own test_water_meter.py, case_file.md
  ...  l12_allure_water_meter/
solutions/          same tree, outside the Testing panel (notebooks: lesson_1_solution.ipynb); l06_water_meter:
                    the teacher's examples and answers, linked from nowhere in lessons/
instructor/         timetable, hard parts
tools/              sources of the lessons, checker, verifier; notebooks/ builds and runs the notebooks,
                    notebook_kit.py is start() and check() inside them
slides/             the PDF, untouched
legacy/             iris, ml_functions, best_coding_practices, cookiecutter, the old water meter;
                    l06_repaired_meter: the fill-in lesson 6 of 2026-12-02 on a repaired meter (not used)
```

Environment: `python -m venv` and `requirements.txt` with fixed versions, like cv-class (no uv needed). Python 3.12 or
newer, because Sphinx 9.1 needs it.

`tools/verify.py` proves on every push: each solution passes its check, no untouched step does, typical wrong answers
and an edited test are refused with a hint, and each "You should see" is what really comes out. For the notebooks the
same comes from `tools/notebook_kit.py` (the checks) and `tools/notebooks/run.py` (every notebook run in a real
kernel: student, solution, and "red", the tests written but the code not yet). It passed on Windows (Python 3.12 and
3.14) and Linux (3.12) before the notebooks; with them it was run on Windows, Python 3.12 only. The GitHub workflow
that runs it has not run on GitHub yet.

In lesson 7 students work in their own small GitHub repository, so workflows sit where GitHub looks for them. Its
notebooks and their helpers: `lessons/l07_github_actions/` (`lesson7.py` is `T`, `starter/` holds the files of
`actions_tdd` exactly as they are there, plus the hook config and the first workflow); sources in
`tools/notebooks/src/l07*.py`.

## 6. Order of work

| Phase | Result | State |
|---|---|---|
| A | Tidy up: branch `rework`, layout, `legacy/`, environment, VS Code settings, checker | done; `pytest` from the root collects without errors |
| B | **Pilot: lessons 0 to 2** (16 steps) | built and verified; lessons 1 and 2 redone as notebooks (2026-12-02); **waits for your verdict on the difficulty** |
| B+ | Bonus lesson 13, DO-178C (4 steps) | built and verified; fits into the 45 spare minutes |
| C | Lessons 3 to 5 | built and verified as notebooks (2026-12-03): TDD with a test list, BDD with generated steps, advanced testing; not taught yet |
| D | Lesson 6 | verdict 2026-12-03: the original meter, students write their own tests, the teacher's examples and answers separate; rebuilt and verified the same day. The repaired version is in `legacy/l06_repaired_meter/` |
| E | Lesson 7, tried on a real throwaway GitHub repository | built and verified locally (2026-12-02), with a local stand-in for GitHub; **the run on github.com is still missing** (needs your OK to create a public test repository) |
| F | Lessons 8 and 9 | |
| G | Lessons 10 to 12: history shows at least 3 runs locally and on Pages | built and verified locally (2026-12-03); history graph checked in the report; publishing with history from GitHub Actions to Pages is still open |

Phase B is a stop: the style is settled there before ten more lessons copy it.

## 7. Decisions

| # | Question | Answer |
|---|---|---|
| 1 | `.py` files with guides, notebooks only for 6.1 and lesson 9 | yes (2026-11-24). Changed 2026-12-02: lessons 1 and 2 (the calculator tests) are notebooks with ipytest; 2026-12-03: lesson 0 (setup, installing pytest) is a notebook too; lesson 13 stays files, because coverage does not work on notebook cells; 2026-12-03, later: "notebooks wherever possible", so lessons 3 to 5 are notebooks, BDD included |
| 2 | Hours | 16 with 2 of lunch (2026-11-24). Two days? |
| 3 | Where the clone lives | `tdd-class`; nothing to do with race-mini-comp (2026-11-24). Moved to `D:\workspace\tdd-class` and pushed to `main` of GenomZ/DSR-TDD-BCP (2026-12-03) |
| 4 | Reference for lesson 7 | `actions_tdd` (2026-11-24) |
| 5 | Allure 3 (Node) instead of Allure 2 (Java) | built on Allure 3 (2026-12-03); Allure 2 has a part of its own in the lesson 10 guide, untried |
| 6 | Iris, `ml_functions`, best practices into `legacy/` | open, done so; easy to undo |
| 7 | pre-commit as an optional end of lesson 7 | changed 2026-12-02: pre-commit with flake8, black and the standard hooks is the core of lesson 7 (notebook 7a), and students commit mistakes on purpose; lesson 7 is three notebooks, 110 minutes, the extra time comes from the open slot of day 2 |
| 8 | Do all students have a GitHub account and Node? | open; `python check.py setup` checks Node and reminds them of the account |
| 9 | The water meter: repaired and fill-in, or the original? | the original `water_meter.py`, unchanged; students write their own tests; solutions completely separate, with every mystery and the statistics; the teacher shows examples over time (2026-12-03) |

Nothing is pushed to GitHub until you ask for it.
