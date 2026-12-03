"""Lesson 12b · History: your case file run again and again into one Allure folder, until the trend graph shows every
run. Build: python tools/notebooks/nb.py. Checks: tools/allure_kit.py (A.check, python check.py 12.9).

The students run their own water meter tests (lessons/l06_water_meter); the solution notebook runs the teacher's
case file (solutions/l12_allure_water_meter/test_12_case_file.py).
"""

from nb import code, exercise, md, see, solution_only

LESSON = "l12_allure_water_meter"
NAME = "12b_history"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

import allure_kit as A                        # the helpers of the Allure lessons
A.start("12b")
'''

CELLS = [
    md("""
    # Lesson 12b · History: one folder, many runs, one graph

    **About 35 minutes.** The lab tests the water meter **every day**. A report of one day says how that day went.
    The factory wants more: is a finding there every day? Did it ever go away? Is a test sometimes red and sometimes
    green? That is Allure's **history**: the report remembers earlier runs and draws them as a graph.

    History is where most people get stuck with Allure: the graph shows one column, however often they run the
    tests. You will make exactly that mistake first, on purpose, and then do it right.

    You run **your case file**: the tests you wrote in lesson 6 (with the decorators of notebook 12a, if you did it).
    Every run records a new day: the meter starts at the moment it runs. **Do not change your tests during this
    notebook**: a changed test starts a new history.

    **Your Allure folder.** Everything of this notebook goes into one folder, the same one every run:

    ```
    lessons/l12_allure_water_meter/allure-12b/
        allurerc.mjs            the settings of Allure
        allure-results/         pytest writes the results of a run here
        allure-history.jsonl    the history: one line per report (from step 12.8 on)
        allure-report/          the report: index.html
    ```

    | Step | You do |
    |---|---|
    | 12.7 | the trap: three runs into one folder |
    | 12.8 | the two settings that make a history |
    | 12.9 | five days, one graph |
    | 12.10 | run a cell again and again: a new day every time |
    | 12.11 | what breaks the graph |
    | 12.12 | the same results without a browser |

    Run the cells from top to bottom with **Shift+Enter**. The answers:
    [12b_history_solution.ipynb](../../solutions/l12_allure_water_meter/12b_history_solution.ipynb).

    ## Start
    """),
    code(SETUP),
    see("""
    [PASS] pytest 9.2.0
    [PASS] allure-pytest 2.16.2
    [PASS] matplotlib 3.11.2
    [PASS] Node ...
    [PASS] Allure 3.33.0
    ...allure-12b
    Ready.
    """, when="both"),
    solution_only('''
    A.use_case_file("solutions/l12_allure_water_meter/test_12_case_file.py")   # the teacher's case file
    '''),
    md("""
    ## Step 12.7 · The trap: one folder, three runs

    **Why.** This is what everybody tries first: run the tests, run them again, run them a third time, always
    with `--alluredir=allure-results`, then make one report. Three runs, so three columns in the graph?

    `A.wrong_way()` does exactly that, in a folder of its own (`allure-12b/wrong-way`): three days, one report. Run
    it and read what comes out. Nothing to fill in.
    """),
    code("A.wrong_way()"),
    see("""
    $ pytest ...
    ...
    $ npx allure generate allure-results --clean
    ...
    In the report: ...
    ...
    allure-results holds ...
    Allure reads everything in allure-results as ONE run. A test that is there 3 times = 1 result + 2 retries.
    The trend graph (Status dynamics in Graphs) has 1 column. The first two runs are hidden as retries.
    """),
    md("""
    | You expected | You got |
    |---|---|
    | three runs | **one** run: Allure reads everything in `allure-results` as one run |
    | three days, each red or green | every test once, with **2 retries**: only the last day counts, the others are hidden inside |
    | a graph with three columns | one column |

    Worse than no report: a test that was red on the first two days and green on the third says "green". If you are
    curious, open `allure-12b/wrong-way/allure-report/index.html`: **Retried tests**, and in each test the tab
    **Retries**.

    **Check:**
    """),
    code('A.check("12.7")'),
    see("""
    Step 12.7: The trap: one folder, no history
      [PASS] the wrong way: ...
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.8
    md("""
    ## Step 12.8 · Two settings make a history

    **Why.** A history needs two things. Miss one, and the graph stays at one column.

    | | Setting | What it does |
    |---|---|---|
    | 1 | `--clean-alluredir` (pytest) | empties `allure-results` before the run: one run, one set of results, no retries |
    | 2 | `historyPath` (in `allurerc.mjs`) | every report adds one line to `allure-history.jsonl` and draws the lines before it |

    So the cycle of every run is: **test** (into an empty `allure-results`), then **report** (one more line of
    history). The results are thrown away each time; the history file is kept. Here are the settings now:
    """),
    code("A.show_settings()"),
    see("""
    ...allure-12b/allurerc.mjs
    // Allure 3 reads these settings from the folder it runs in.
    export default {
      name: "Water meter certification",
      output: "./allure-report",                  // where the report goes
    ...
    """, when="both"),
    md("""
    No `historyPath`: no history. **Your turn.** Add it. One blank:

    | Blank | Type |
    |---|---|
    | the file of the history | `"./allure-history.jsonl"` (with the quotes) |
    """),
    exercise('''
    A.settings(history=«"./allure-history.jsonl"»)        # YOUR CODE: the file of the history
    ''', tags=("raises-exception",)),
    see("""
      historyPath: "./allure-history.jsonl",      // one line per report: the trend graph
    """),
    md("""
    Now the first run the right way. **Your turn.** One blank: should pytest empty `allure-results` first?

    | Blank | Type |
    |---|---|
    | empty `allure-results` before the run | `True` |
    """),
    exercise('''
    A.run_case_file(clean=«True»)            # YOUR CODE: empty allure-results first?
    A.report()
    ''', tags=("raises-exception",)),
    see("""
    ...allure-12b/allure-results --clean-alluredir
    ...
    In the report: ...
    ...
    History: Allure remembers 1 run (allure-history.jsonl)
    """),
    code('A.check("12.8")'),
    see("""
    Step 12.8: History on, results cleaned
      [PASS] the settings have a historyPath
      [PASS] allure-results was emptied before the run (--clean-alluredir): one result per test
      [PASS] Allure remembers 1 runs
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.9
    md("""
    ## Step 12.9 · Five days, one graph

    **Why.** Now five days in the lab, one after the other. Every day is one run, and every run is the same two
    things, in this order: test, then report.

    **Your turn.** Two blanks: the two things of every run.

    | Blank | Type |
    |---|---|
    | 1. test: your case file, into an empty `allure-results` | `A.run_case_file()` |
    | 2. report: one more line in `allure-history.jsonl` | `A.report(show=False)` |

    The cell takes about half a minute: five runs of pytest and five reports.
    """),
    exercise('''
    for day in range(5):
        «A.run_case_file()»               # YOUR CODE: 1. test (pytest ... --clean-alluredir)
        «A.report(show=False)»            # YOUR CODE: 2. report
    A.history()
    ''', tags=("raises-exception",)),
    see("""
    Allure remembers 6 runs (allure-history.jsonl):
      run 1: ...
      run 2: ...
      run 3: ...
      run 4: ...
      run 5: ...
      run 6: ...
    """),
    md("""
    Six runs: the one of step 12.8, and five days. Open the report:
    """),
    code("A.open_report()"),
    md("""
    **In the browser:**

    | Where | What you see |
    |---|---|
    | **Report ⌄** at the top left, then **Graphs** | **Status dynamics**: one column per run, how many tests were red and green each day. That is the graph. **Status transitions**: when tests changed colour |
    | **Report ⌄**, then **Report**; click a test, tab **History** | the six runs of this one test, newest first |
    | the line of a test, under its title | small circles: its last runs, at a glance |

    The same graph, drawn right here from the history file:
    """),
    code("A.trend()"),
    see("""
    <Figure size 800x320 with 1 Axes>
    """),
    code('A.check("12.9")'),
    see("""
    Step 12.9: Five days, one graph
      [PASS] the settings have a historyPath
      [PASS] Allure remembers 6 runs (5 or more needed)
      [PASS] the last five runs have the same tests: their history stays together
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.10
    md("""
    ## Step 12.10 · Again and again

    **Why.** In real life you do not write a loop: you run the tests whenever something changed, and every run
    goes into the same folder. Run the next cell **several times** (Shift+Enter, then click back into it). Each run
    is a new day in the lab. Each run adds one column.

    The graph in the report shows the **last 10 runs**; the history file keeps all of them, and `A.trend()` draws
    all of them.
    """),
    code('''
    A.run_case_file()             # a new day every run
    A.report(show=False)
    A.trend()
    '''),
    see("""
    $ pytest ...
    ...
    <Figure size 800x320 with 1 Axes>
    """),
    solution_only('''
    # What a second Shift+Enter in the cell above does
    A.run_case_file()
    A.report(show=False)
    '''),
    md("""
    **Watch the colours.** Is one of your tests red on some days and green on others, with nothing changed? A test
    like that is **flaky**. In the report (F5), its **History** tab shows red and green mixed, and Allure counts it
    under **Flaky tests**.

    For a detective, a flaky test is a clue too: what it found does not happen every day. Which of your tests is
    it? Why only on some days? Is the test too short to see it every time, or is the problem itself rare? Write it
    into your case file. **A green test is not always good news: maybe the evidence was not there that day.**

    **Check** (after two runs or more):
    """),
    code('A.check("12.10")'),
    see("""
    Step 12.10: Again and again
      [PASS] the settings have a historyPath
      [PASS] Allure remembers 8 runs (8 or more: run the cell twice)
      All done. Go on to the next step.
    """),
    md("""
    ## Step 12.11 · What breaks the graph

    **Why.** Now you know how it works, you can see why it breaks for other people. One of them you can try: make
    a second report from the same results.
    """),
    code('''
    A.report(show=False)          # a second report, without running the tests
    A.history()
    '''),
    see("""
    ...
      run 9: ...
    """),
    md("""
    The last two lines are the same run, counted twice: a column for a day that never happened. **One report per
    test run.**

    | What people do | What happens | Do this instead |
    |---|---|---|
    | no `--clean-alluredir` | the runs pile up as **retries** of one run (step 12.7) | `--clean-alluredir` every run |
    | no `historyPath` | every report starts again at one column | `historyPath` in `allurerc.mjs` |
    | a report twice from the same results | a column for a run that never happened | one report per test run |
    | delete `allure-history.jsonl`, or the whole folder | the graph starts again at one column | keep the file. On GitHub Actions, keep it on a branch of its own between runs |
    | change a test's name, or its file | Allure sees a new test, with a history of one run | keep names; rename only when you mean a new test |
    | a random value in a test's name or parameters (random data in `parametrize`) | every run looks like new tests, each with a history of one run | fixed names; a random value as `allure.dynamic.parameter("seed", seed, excluded=True)` |
    | start pytest in another folder | the same test gets another name, so another history | start pytest in the class folder (its `pytest.ini` keeps the names the same) |
    | Allure 2: `allure serve allure-results` | a report in a temporary folder: never any history | `allure generate`, with the history folder copied in (lesson 10, part F) |

    No check for this step.

    ## Step 12.12 · Without a browser

    **Why.** An Allure report is a web page. Sometimes there is no browser: a server over SSH, a log of GitHub
    Actions, a quick look in the terminal. The results are files, so there are other ways to look at them.

    **1. `allure log`**: Allure itself prints the results as text. The `✗` and `✓` are red and green.
    """),
    code("A.log()"),
    see("""
    $ npx allure log allure-results
    ...
    """),
    md("""
    **2. `allure csv`**: Allure writes a table, for Excel, pandas, or a quick look:
    """),
    code("A.csv()"),
    see("""
    $ npx allure csv allure-results -o results.csv
    ...rows. Name, Status and Feature of each:
    ...
    """),
    md("""
    **3. The trend graph in the notebook**: `A.trend()` reads `allure-history.jsonl` (plain JSON, one run per line)
    and draws it with matplotlib, as you saw in steps 12.9 and 12.10.

    **4. pytest's own summary**: `pytest -rA` lists every test with its result at the end, in any terminal.

    More tools, and which one fits where: [lesson 10](../l10_allure_setup/README.md), part G.

    ## What you know now

    | | |
    |---|---|
    | one Allure folder, the same every run | `allure-results`, `allure-history.jsonl`, `allure-report` |
    | every run | test with `--clean-alluredir`, then **one** report |
    | the history | `historyPath` in `allurerc.mjs`; keep the file |
    | the graph | **Graphs**, **Status dynamics**: one column per run |
    | a test's identity | the same name and parameters every run; random things `excluded=True` |
    | flaky | red and green with nothing changed: a clue, not noise |

    **Case closed.** Back to [the class overview](../../README.md).
    """),
]
