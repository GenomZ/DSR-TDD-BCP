# Instructor notes

## Timetable (proposal)

16 hours with 2 hours of lunch: 14 hours of class, here as two days of 7 hours. Lesson times are estimates until the
pilot has been taught once.

| Day 1 | min | Day 2 | min |
|---|---|---|---|
| 0 Get ready | 20 | 7 pre-commit, GitHub Actions, docs (3 notebooks) | 110 |
| 1 Testing | 45 | 8 pytest decorators | 45 |
| 2 TDD | 60 | 9 General decorators | 45 |
| 3 TDD with a test list | 40 | 10 Allure setup | 30 |
| 4 BDD | 50 | 11 Allure on the calculator | 45 |
| 5 Advanced testing | 55 | 12 Allure on the water meter | 75 |
| 6 Water meter | 90 | Open: DO-178C in 5 minutes, questions | 10 |
| Breaks | 60 | Breaks | 60 |
| **Together** | **420** | **Together** | **420** |

## Hard parts to show live, if there is time

Students do not need these. Each takes 5 to 10 minutes.

### Lesson 0

* The whole tree in the Testing panel: many red tests are blanks nobody has filled yet. Run one step at a time.
* Right-click a test, **Debug Test**: stop inside a test.

### Lesson 1

* **Testing the tests.** After step 1.3, open `tools/steps.py` and show a `Mutant`: the check plants bugs and wants the
  tests to turn red. This is called mutation testing.
* **`assert` is not for checking input.** `python -O` removes every `assert`; pytest is the place for them.
* **Discovery.** Rename `test_add` to `add_test` and run: it silently disappears. The most dangerous red is the one that
  is missing.
* Common mistake: `assert calc.add(2, 3) == calc.add(2, 3)` or `assert True`. Both are green forever; the check says so.
* **Notebook and file.** Lessons 1 and 2 are notebooks: `%%ipytest` (the package ipytest) runs pytest on the tests of
  one cell. The Testing panel does not see them. To show that it is the same pytest, paste the tests cell of step 1.3
  into a file `test_demo.py` next to a `calculator_demo.py` with the calculator cell, add
  `from calculator_demo import Calculator`, and run it in the Testing panel. Lessons 3 to 5 are notebooks too; from
  lesson 6 on, tests live in files.
* **"has not run yet".** The check reads the cells as they were last run in this kernel. After a kernel restart, or
  when a student only edited a cell, it says so: run the cells of the step again.

### Lesson 2

* **Red for the right reason.** In step 2.4, show three reds: `NameError` (blank), `None == 5` (no code), `2 == 2.5`
  (wrong code, `//`). Only the last two say something about the calculator.
* **How a small `return 6` leads to real code** (step 2.3): each new test makes the cheat more expensive. The word for
  it is triangulation.
* **`pytest.raises(Exception)` is too wide.** Type it in step 2.5: green even before the code is written, because
  `ZeroDivisionError` is an `Exception` too. The check refuses it.
* **`match=`**: `pytest.raises(ValueError, match="divide by zero")`. Lesson 5, step 5.3, makes it a step.

### Lesson 3, TDD with a test list

* **What is new against lesson 2:** students write whole test bodies (2 to 4 lines, each given in a table), starting
  from an empty test function with a name and a docstring. Each step is one item of the list: test, red, code, green.
* **The empty list is green** (the first cell of the notebook): five PASSED for a calculator without a memory. Ask the
  room why before you explain. The check has its own [FAIL] for an empty test ("is still empty"), before it plants bugs.
* **The fix for lying lists**, step 3.7: `pytest.skip("not written yet")` in each empty test shows SKIPPED. Strong
  students can also use `@pytest.mark.skip` (lesson 8) or `raise NotImplementedError` (the pytest-bdd way, lesson 4).
* **Fake it, then make it** (3.2 to 3.3): `self.memory = number` is green on purpose; the next test of the list breaks
  it. Same idea as triangulation in step 2.3, now driven by the list.
* **The shared history** (3.6) is the classic Python trap: a list written in the class body is one list for all
  objects. Run the tests cell twice without running the calculator cell: the colleague's own test turns red too, as
  the list keeps growing. The check plants this bug on a fresh class for every test, so a test that only looks at the
  first calculator is refused.

### Lesson 4, BDD

* **pytest-bdd in a notebook needs help.** `scenarios()` and `@scenario` read pytest's settings when the cell runs,
  and pytest only runs after the cell, so they stop with `IndexError`. `start("lesson_4")` puts a stand-in for those
  settings in place and makes every `%%ipytest` cell forget the steps of earlier cells (`tools/notebook_kit.py`,
  `_connect_bdd`). In `.py` files none of this is needed.
* **Feature files are real files:** `%%writefile calculator_4_1.feature` writes them next to the notebook; git ignores
  them. Open one in VS Code: the recommended extension *Cucumber (Gherkin) Full Support* colours it.
* **`generate("x.feature")`** prints what `pytest-bdd generate x.feature` prints. Show the real command once in a
  terminal (with the `.venv` active), from `lessons/l04_bdd` after running the notebook:
  `pytest-bdd generate calculator_4_2.feature`. Also `pytest --generate-missing --feature calculator_4_3.feature`
  on a file of steps.
* **Generated code for a Scenario Outline is not ready:** it writes `@when('I multiply <a> and <b>')`, but pytest-bdd 8
  and newer match the sentence with the numbers filled in. Use `parsers.parse` (step 4.3), as the lesson does. Good
  question for strong students: generate step 4.4's feature and see why it stays red.
* **The long red output** of a failing step (pytest's `call_fixture_func`) is the same in files; the lesson tells
  students to read from the `_ _ _` line down.
* **BDD is about talking.** If there is time: let pairs write a feature for a calculator wish (percent, square root)
  without Python, swap, and let the other pair generate and implement it.

### Lesson 5, advanced testing

* **Every step is one tool**, with 1 or 2 blanks. The checks run real pytest on the cells as files (fixtures exist only
  while pytest runs), so a check takes 2 to 4 seconds.
* **Fixtures in a notebook** live in the cell; each tests cell defines `calc` again. In a project they live in
  `conftest.py`: show it live with two test files in a folder.
* **`0.1 + 0.2`** (5.2) is worth a minute on the board: binary fractions. `rel=0.01` prepares the 10% tolerance of
  lesson 6.
* **monkeypatch or Mock** (5.5, 5.6): monkeypatch undoes the swap after the test; `calc.rate = Mock(...)` on a fresh
  calculator needs no undo. `monkeypatch.setattr("module.function", fake)` and `monkeypatch.setenv` are the next
  things to show. The teacher's water meter examples use monkeypatch on the meter's clock (example 10); don't show
  that one before lesson 6 is over.
* **unittest** (5.8) is there because lesson 7's reference project (`actions_tdd`) uses it. unittest sorts its tests by
  name: `test_divide_by_zero` runs before `test_subtract`.
* **Not in the lesson:** coverage (bonus lesson 13 has it; it does not work on notebook cells), `parametrize`
  (lesson 8), `conftest.py` across files, `--lf` (the notebooks run without pytest's cache).

### Lesson 6, the water meter

* **The meter is your 2024 original**, `water_meter.py`, byte for byte: no `if __name__ == "__main__":`, so importing it
  records 20 hours and prints about 1,200 lines. Students find that themselves (the starter asks for 60 minutes and
  prints far more): don't tell them. The 2024 story is in its docstring, below the NO PEAKING warnings.
* **Students write their own tests.** The lesson gives the case, the requirements R1 to R5, your 2024 starter
  (`test_to_fail.py`, as `test_water_meter.py`), a toolbox of Python pieces and an empty case file. No blanks, no
  clues, no answers, no link to the solutions.
* **Your examples and the answers: `solutions/l06_water_meter/README.md`.** Ten examples in the order to show them,
  one new idea each (print and count, the first `assert wrong == []`, datetimes, `count`, `zip`, volumes,
  `parametrize`, statistics over 30 days with a module fixture, the import in a fresh Python, `monkeypatch` of the
  meter's clock), a complete case file that finds everything, the answers table and the numbers measured over 2,000
  days. Nothing in `lessons/` links there.
* **The check, `python check.py 6`:** runs the students' tests on the original (dice fixed), on a perfect meter and on
  six meters with one problem each. Real clue, wrong test (red on the perfect meter too, with its message), or green;
  then "your tests point at N of the 6 problems", never which ones are left. Show it after the first test.
* **Two findings the 2024 story does not tell:** the volume stops during the midnight silence (50 to 120 dm³ missing
  every night), and the import that prints. Both are in the answers; the first is a good debate.
* **Everybody's evidence differs** (`datetime.now()`, `random` without a seed), and a red test can be green a minute
  later: R2 on about one day in nine. Examples 7 and 10 turn that into a lesson.
* **Earlier versions:** the repaired, seeded meter with fill-in steps 6.1 to 6.8 (2026-12-02) is in
  `legacy/l06_repaired_meter/`, delete it if you don't want it; the 2024 files are in `legacy/3_test_to_fail` and
  `legacy/SOLUTIONS`.

### Lesson 7, pre-commit and GitHub Actions

* **Before the class:** every student needs a GitHub account (`python check.py setup` reminds them) and git. The first
  `pre-commit run` downloads pre-commit-hooks, black and flake8 from github.com and PyPI, one or two minutes per laptop.
  On a network with a proxy, `HTTPS_PROXY` must be set before VS Code starts. Run notebook 7a once on the room's network.
* **Time:** 7a about 45 minutes, 7b 40, 7c 25. The timetable takes the extra 35 from the open slot of day 2. Short on
  time? 7a is the core; show 7c live (one push, one website).
* **The reference repository is not clean, and that is the lesson.** `actions_tdd` fails four hooks on its first
  `pre-commit run --all-files` (spaces at line ends, missing last line breaks, black), its docs fail three more, and its
  Sphinx build has three warnings (`code  <-- ADD THIS LINE`, a missing `_static`). Say it before step 7.2: this is how
  most repositories look before a gate, mine too.
* **What the student repository is:** `my-calculator/` in the class folder, a git repository of its own, ignored by the
  class `.gitignore`. Each student publishes it as their own public repository. `my-calculator/.git/lesson7-commits.json`
  records what pre-commit said at every `run("git commit ...")`, so the checks know that the gate really stopped a
  commit. Committing from the terminal works too, only the check cannot see the stop then.
* **Pushing is done with the VS Code buttons** (Publish Branch, Sync Changes). A notebook cannot log in to GitHub on every
  system; `run()` sets `GIT_TERMINAL_PROMPT=0`, so a push from a cell fails with a hint instead of hanging.
* **`T.actions()` asks the GitHub API without a login: 60 questions per hour per network address.** A room behind one
  address runs out. It then prints a note (the check never fails because of it); look at the Actions tab instead.
  With the GitHub CLI logged in (`gh auth login`) it uses that.
* **black and flake8 disagree, show it live:** remove the `args:` line of flake8 in `.pre-commit-config.yaml`, write a
  line of 85 characters: black keeps it, flake8 says `E501 line too long (85 > 79 characters)`. That is why the config has
  `--max-line-length=88` and `--extend-ignore=E203,E701`, as black's documentation says. The order of the hooks matters
  too: black first, so flake8 reads the formatted code.
* **More pre-commit, live:** `pre-commit run flake8 --all-files` (one hook), `SKIP=flake8 git commit ...` (skip one hook,
  not all), `pre-commit autoupdate` (newer `rev:`), `pre-commit uninstall`. [pre-commit.ci](https://pre-commit.ci) can
  replace the job `pre-commit` and also push the fixes.
* **check-yaml only checks YAML, not GitHub.** `runs_on:` instead of `runs-on:` passes it and fails on GitHub. The hook
  `check-github-workflows` of [check-jsonschema](https://github.com/python-jsonschema/check-jsonschema) checks the
  workflow schema; every version of the lesson's workflow passes it.
* **Make the pull request check required:** Settings, Branches, a rule for `main`, *Require status checks to pass*. Then
  the red PR of step 7.11 cannot be merged at all. Free for public repositories.
* **Permissions:** the workflow gives `pages: write` to every job, as the reference does. Better practice: put
  `permissions:` on the job `deploy` only. A good question for strong students.
* **Not tried on GitHub yet:** the workflow passes the GitHub schema, and every command of every job runs locally (tests,
  `pre-commit run --all-files`, `sphinx-build -W`), but no run on github.com has been made. Do one throwaway run before
  the class (phase E of `PLAN.md`).

### Lessons 10 to 12, Allure

* **Before the class:** every laptop needs Node 22.18 or newer and `npm install` in the class folder (about 60 MB of
  downloads with Node). `python check.py setup` shows both under **Needed later**. Ubuntu's `apt install nodejs` gives
  Node 18: too old, use nvm (the guide says so). Run lesson 10 once on the room's network: `npm install` behind a proxy
  needs `npm config set proxy`.
* **Windows PowerShell blocks `npx`** on a fresh computer (`npx.ps1 cannot be loaded because running scripts is
  disabled`). Either `npx.cmd`, or `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. The notebooks and the
  VS Code task never call `npx`: they start Allure through `node` directly, so they work either way.
* **Allure 3, not Allure 2.** Allure 3 needs no Java, and its report is one `index.html` that opens without a server
  (`singleFile: true` in `allurerc.mjs`). Homebrew's and Scoop's `allure` is Allure 2 (2.46.2): a student who typed
  `brew install allure` has Java and Allure 2, and `npx allure` in the class folder is still Allure 3. Part F of the
  lesson 10 guide covers Allure 2, untried here.
* **The history trap, live** (lesson 12b, step 12.7): run the tests three times into one `allure-results` without
  `--clean-alluredir`, make one report. One column in the graph, every test with 2 retries and only the last day's
  colour: the first two days are hidden. That is the mistake you have seen in earlier classes, now on purpose and
  explained.
* **One report per run.** Every `allure generate` (and `allure classic`) adds a line to `allure-history.jsonl`, even
  from the same results: a column for a run that never happened (step 12.11). The graph shows the last 10 runs; the
  file keeps all of them.
* **Lesson 12 runs the students' own tests** of lesson 6 (`A.run_case_file()` runs `lessons/l06_water_meter`). The
  checks look for features, titles, steps and pictures in whatever tests they wrote. The solution notebooks run your
  case file with decorators and charts instead, `solutions/l12_allure_water_meter/test_12_case_file.py`
  (`A.use_case_file`). A student without tests in lesson 6 gets a [FAIL] that sends them back there.
* **Why `excluded=True`.** A random value as a test parameter (a seed, random data in `parametrize`) makes every run
  a new test with a history of one run; `allure.dynamic.parameter("seed", seed, excluded=True)` keeps it out of the
  test's identity (`historyId`).
* **Flaky, live:** lesson 12b, step 12.10, a new day per run. With one day per test, R2 is green on about one day in
  nine (13:00 says OK, twice) and "nothing twice" on about one day in fourteen; tests of a week are red every time.
  After 8 runs a flaky mark is likely, not certain. Good question for the room: is a green test good news?
* **Decorators in notebook cells.** `@allure.feature`, `@allure.severity`, `@allure.link` only work while pytest runs:
  allure-pytest connects them in `pytest_configure` and takes them away at the end. A cell defines the test before
  pytest runs, so they would be lost without a word (only `@allure.title` survives). `A.start()` connects them for the
  whole kernel (`tools/allure_kit.py`, `_connect_decorators`). In a `.py` file this problem does not exist.
* **Pictures:** the charts use `matplotlib.figure.Figure`, not `pyplot`: no window, no figures left over between tests.
  `A.png(figure)` is `savefig` into a `BytesIO`; `evidence_12.py` has the same as `png()`.
* **Without a browser** (lesson 10 part G, lesson 12b step 12.12): `allure log` and `allure csv` come with Allure 3;
  `A.trend()` draws the history with matplotlib. pytest-md-report 0.8.0 printed its table but wrote no file with
  `--md-report-output` when tried; pytest-html, pytest-json-report, pytest-reportlog and JUnit XML all worked with
  pytest 9.2.
* **Not built yet:** BDD steps in the report (lesson 4 is built now, but `allure-pytest-bdd` clashes with
  `allure-pytest`: `-p no:allure_pytest_bdd`), and publishing the report with its history from GitHub Actions.

### Bonus lesson 13, DO-178C

* **No time? Five minutes are enough:** open the guide, show the table of levels, say the three ideas below it, point to
  the paper at the end. It fits well right after the water meter (certification).
* **100% is not enough**, live: step 13.3 without and with `--cov-branch`: 100%, then 88%.
* **MC/DC on paper**: write the 8 combinations of `gear_up and (low or slow)` on the board, let students cross out rows
  until 4 are left.
* **About the paper** (Rhouas and Nafil, IEEE Access 2026, document 11674104): the guide summarises the **abstract**
  only. IEEE Xplore did not give the full text to a program, so nobody has read it for this lesson. It is free to
  read in a browser: look at it before you quote numbers or figures.
* **Limits of the toy**: a real project also needs plans, reviews, requirements in two levels, qualified tools, tests on
  the target computer, and analysis of the compiled code at level A. Coverage there is measured on tests that come
  from requirements; tests written only to raise coverage miss the point.
