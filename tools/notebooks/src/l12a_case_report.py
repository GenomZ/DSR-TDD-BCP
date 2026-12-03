"""Lesson 12a · Your water meter case file as an Allure report, with pictures of the evidence.

Build: python tools/notebooks/nb.py. Checks: tools/allure_kit.py (A.check, python check.py 12.2).
The students work in their own test file of lesson 6 (lessons/l06_water_meter); this notebook runs it, makes the
report and checks it. The solution notebook runs the teacher's case file instead
(solutions/l12_allure_water_meter/test_12_case_file.py). The charts, evidence_12.py, come from
tools/src/l12_allure_water_meter (python tools/build.py).
"""

from nb import code, exercise, md, see, solution_only

LESSON = "l12_allure_water_meter"
NAME = "12a_case_report"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

import allure_kit as A                        # the helpers of the Allure lessons
A.start("12a")

from water_meter import record_telegrams      # the meter of lesson 6
from evidence_12 import png, status_chart, per_hour_chart, gaps_chart, volume_chart     # pictures of the evidence
'''

RUN = '''
A.run_case_file()             # pytest on your tests, into allure-results
A.report()                    # and the report
'''

CELLS = [
    md("""
    # Lesson 12a · Your case file as an Allure report

    **About 40 minutes.** In lesson 6 you wrote the tests of the water meter: your case file in code,
    `lessons/l06_water_meter/test_water_meter.py`. A detective does not hand in red lines from a terminal: she hands
    in a **case file**. Here your tests become an Allure report that a factory manager can read: every test under
    its requirement, in words, the steps the detective took, and **a picture of the evidence** next to each finding.

    **You work in your own test file**, in the editor. This notebook runs it, makes the report and checks it. Open
    your test file and drag its tab to the right: notebook left, file right.

    You need lessons 6 and 11 first. No tests in lesson 6 yet? Write at least two there before you start.

    | Step | You add, in your test file | In the report |
    |---|---|---|
    | 12.1 | nothing: your tests as they are | your tests with the names of Python functions |
    | 12.2 | `@allure.feature`, `@allure.title` | your tests grouped by requirement, in words |
    | 12.3 | `with allure.step(...)` | what the detective did, step by step |
    | 12.4 | (in this notebook) a matplotlib chart | the evidence as a picture |
    | 12.5 | `allure.attach(...)` | the picture next to the test |
    | 12.6 | evidence for every red test | a case file the manager can read |

    Run the cells from top to bottom with **Shift+Enter**. `____` is a blank: replace it with what the table above
    the cell says. The teacher's answer: [12a_case_report_solution.ipynb](../../solutions/l12_allure_water_meter/12a_case_report_solution.ipynb).

    ## Start
    """),
    code(SETUP),
    see("""
    [PASS] pytest 9.2.0
    [PASS] allure-pytest 2.16.2
    [PASS] matplotlib 3.11.2
    [PASS] Node ...
    [PASS] Allure 3.33.0
    ...allure-12a
    Ready.
    """, when="both"),
    md("""
    A `[FAIL]`: see [lesson 10](../l10_allure_setup/README.md), parts B and C.
    """),
    solution_only('''
    A.use_case_file("solutions/l12_allure_water_meter/test_12_case_file.py")   # the teacher's case file
    '''),
    md("""
    ## Step 12.1 · Your case file, as it is

    **Why.** First see what Allure makes of your tests without any help. `A.run_case_file()` runs every test file
    of `lessons/l06_water_meter` with pytest, as you would in a terminal, into this notebook's Allure folder. Every
    run records a new day of the meter. Run the cell. Nothing to fill in.
    """),
    code(RUN),
    see("""
    $ pytest ...
    ...
    $ npx allure generate allure-results --clean
    ...allure-12a/allure-report/index.html
    In the report: ...
    """),
    code("A.open_report()"),
    md("""
    **In the browser.** Your tests, red and green, with the names of Python functions. Click a red one: an
    `AssertionError` and a list. You know what it means, because you wrote it. The factory manager does not. Keep
    the tab open, and press **F5** after each `A.report()`.

    **Check:**
    """),
    code('A.check("12.1")'),
    see("""
    Step 12.1: Your case file in Allure
      [PASS] the results of your case file are there: ...
      [PASS] the report is made from them
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.2
    md("""
    ## Step 12.2 · Name the requirements

    **Why.** The factory thinks in requirements (R1 to R5), not in functions. `@allure.feature` puts a test under
    its requirement, `@allure.title` says in words what it checks. You know both from lesson 11.

    **Your turn, in your test file.**

    | Where | Type |
    |---|---|
    | at the top, under the other imports | `import allure` |
    | above **each** test | `@allure.feature("R2: the status says OK")`: the requirement it checks (`"Other"` if none fits) |
    | above **each** test | `@allure.title("...")`: what it checks, in your own words |
    | above the findings that stop the certification (if you like) | `@allure.severity(allure.severity_level.CRITICAL)` |

    One test, before and after:

    ```python
    @allure.feature("R2: the status says OK")          # new: the requirement
    @allure.title("The status says OK the whole day")  # new: in words
    def test_my_status_test():                         # your test, as it was
        ...
    ```

    Save the file (Ctrl+S), then run the cell:
    """),
    code(RUN),
    see("""
    In the report: ...
    """),
    md("""
    **In the browser** (F5): one group per requirement, and every test in words. Above the list, **Severity**: pick
    **Critical** and see the findings that stop the certification at once.

    **Check:**
    """),
    code('A.check("12.2")'),
    see("""
    Step 12.2: Name the requirements
      [PASS] the results of your case file are there: ...
      [PASS] every test belongs to a requirement (feature)
      [PASS] every test has a title in words
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.3
    md("""
    ## Step 12.3 · Steps: what the detective did

    **Why.** A case file says how the evidence was found: first the recording, then what was looked for in it.
    `with allure.step("...")` writes it down, in the report, for every run.

    **Your turn, in your test file.** In one of your tests (the one you like best), put each part under a step:
    indent the lines of the part below `with allure.step("..."):`, and name the step in your own words.

    ```python
    def test_my_status_test():
        with allure.step("Record the telegrams"):       # new, and the line below moves in
            telegrams = record_telegrams(...)
        with allure.step("Keep what is wrong"):         # new
            wrong = [...]
        assert wrong == []
    ```

    Save, run:
    """),
    code(RUN),
    see("""
    In the report: ...
    """),
    md("""
    **In the browser** (F5): click the test. Its steps, one below the other, each with its time; a red test turns
    red at its `assert`. The recording worked, the search worked, and what it found breaks the requirement.

    **Check:**
    """),
    code('A.check("12.3")'),
    see("""
    Step 12.3: Steps: what the detective did
      [PASS] the results of your case file are there: ...
      [PASS] tests with 2 steps or more: ...
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.4
    md("""
    ## Step 12.4 · Draw the evidence

    **Why.** A list of hours is true, but a picture is faster to read: one column per hour of the day, and a line
    where R1 wants it. **matplotlib** draws it. A function that returns the picture can be used twice: here in the
    notebook, and in step 12.5 in the report.

    | Line | What it draws |
    |---|---|
    | `Figure(figsize=(8, 3))` | an empty picture, 8 by 3 inches |
    | `ax.bar(range(24), counts)` | one column for each hour 0 to 23, as high as `counts` says |
    | `ax.axhline(1)` | a horizontal line at 1: what R1 wants |

    **Your turn.** Two blanks.

    | Blank | Type |
    |---|---|
    | how high each column is | `counts` |
    | where R1's line goes: exactly how many Static telegrams per hour? | `1` |
    """),
    exercise('''
    # Step 12.4: the Static telegrams of each hour of the day, as a picture
    from datetime import datetime
    from matplotlib.figure import Figure


    def hour_of(telegram):
        """'Static telegram at 2026-12-07 13:00:04 STATUS: OK' -> 13"""
        return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S").hour


    def hours_chart(telegrams):
        hours = [hour_of(t) for t in telegrams if t.startswith("Static")]
        counts = [hours.count(hour) for hour in range(24)]       # how many arrived in each hour of the day
        figure = Figure(figsize=(8, 3), layout="constrained")
        ax = figure.subplots()
        ax.bar(range(24), «counts», color="#257de0")             # YOUR CODE: how high is each column?
        ax.axhline(«1», color="#666666", linewidth=1)            # YOUR CODE: the line of R1
        ax.set_title("Static telegrams per hour of the day (R1: exactly one)", loc="left")
        ax.set_xticks(range(24))
        ax.set_xlabel("hour of the day")
        return figure


    hours_chart(record_telegrams(duration_minutes=24 * 60))      # one day, recorded now
    ''', tags=("raises-exception",)),
    see("""
    <Figure size 800x300 with 1 Axes>
    """),
    md("""
    **You should see** a chart of one day: does every column reach the line, and no column go above it? What does
    it say about R1, and does it agree with your tests of lesson 6?

    **Ready-made charts.** `evidence_12.py` (next to this notebook) has four charts like this one, one for each
    requirement, with the time of day on the axis. Here they are for one recording:

    | Chart | Shows | Next to a test of |
    |---|---|---|
    | `status_chart(telegrams)` | the status of every Static telegram | R2 |
    | `per_hour_chart(telegrams)` | how many Static telegrams arrived in each full hour | R1 |
    | `gaps_chart(telegrams)` | the seconds from each Mobile telegram to the next | R3 |
    | `volume_chart(telegrams)` | the water the pump gave minus the water the meter counted | R4, R5 |
    """),
    code('''
    from IPython.display import display

    day = record_telegrams(duration_minutes=25 * 60)
    for chart in (status_chart, per_hour_chart, gaps_chart, volume_chart):
        display(chart(day))
    '''),
    see("""
    <Figure size 800x340 with 1 Axes>...
    """),
    md("""
    Four charts of the same day. Nothing to check: the pictures are the check. Go on.

    ## Step 12.5 · Attach the picture to the test

    **Why.** The picture belongs next to the finding it proves. `allure.attach` puts it into the report, inside the
    test. `png(figure)` turns a figure into a PNG picture.

    **Your turn, in your test file.** Pick a test and the chart of its requirement (the table above).

    | Where | Type |
    |---|---|
    | at the top | `from evidence_12 import png, per_hour_chart` (the charts you use) |
    | in the test, **before** its `assert` | `allure.attach(png(per_hour_chart(telegrams)), name="Static telegrams per hour", attachment_type=allure.attachment_type.PNG)` |

    Before the `assert`, because a red `assert` ends the test: the lines below it never run. `telegrams` is whatever
    your test calls its recording.

    Save, run:
    """),
    code(RUN),
    see("""
    In the report: ...
    """),
    md("""
    **In the browser** (F5): click the test, then the name of your picture: the chart, inside the report. Whoever
    opens the report sees the evidence without running anything.

    **Check:**
    """),
    code('A.check("12.5")'),
    see("""
    Step 12.5: Attach the picture
      [PASS] the results of your case file are there: ...
      [PASS] tests with a picture: ...
      All done. Go on to the next step.
    """),

    # -------------------------------------------------------------------------------------------------- 12.6
    md("""
    ## Step 12.6 · Evidence next to every finding

    **Why.** A red test is a finding, and a finding without evidence is only an opinion. Give **every red test** its
    evidence: a chart, or what the test found, as text.

    | Evidence | Type, before the `assert` |
    |---|---|
    | a chart of `evidence_12` | `allure.attach(png(gaps_chart(telegrams)), name="...", attachment_type=allure.attachment_type.PNG)` |
    | the list of what is wrong, as text | `allure.attach(str(wrong), name="What the test found", attachment_type=allure.attachment_type.TEXT)` |

    Save, run:
    """),
    code(RUN),
    see("""
    In the report: ...
    """),
    code('A.check("12.6")'),
    see("""
    Step 12.6: Evidence next to every finding
      [PASS] the results of your case file are there: ...
      [PASS] red tests, your findings: ...
      [PASS] every red test carries its evidence (a picture or a text)
      All done. Go on to the next step.
    """),
    md("""
    **In the browser** (F5): your case file. Every requirement, every test in words, the steps, the evidence. This
    is what you hand to the factory.

    ## What you know now

    | | |
    |---|---|
    | `@allure.feature`, `@allure.title`, `@allure.severity` | a report sorted by requirement, in words |
    | `with allure.step(...)` | the way to the evidence, step by step |
    | `Figure()`, `ax.bar`, `ax.axhline` | a chart of the evidence (matplotlib) |
    | `allure.attach(png(figure), name=..., attachment_type=allure.attachment_type.PNG)` | the chart next to the finding |

    Outside the class, `png` is these four lines:

    ```python
    import io
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png")
    allure.attach(buffer.getvalue(), name="...", attachment_type=allure.attachment_type.PNG)
    ```

    Next: [notebook 12b](12b_history.ipynb). The lab tests the meter every day. You run your case file again and
    again, into the same Allure folder, and watch Allure's history graph grow.
    """),
]
