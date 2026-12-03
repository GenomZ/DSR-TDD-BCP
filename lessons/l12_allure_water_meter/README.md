# Lesson 12 · Allure on the water meter

**About 75 minutes, two notebooks.** You need lessons 6 (the water meter: your own tests), 10 (Allure installed) and
11 (Allure's decorators).

| Notebook | You do | min |
|---|---|---|
| [12a · Your case file as an Allure report](12a_case_report.ipynb) | your water meter tests of lesson 6 get features, titles, steps, and a matplotlib picture of the evidence next to each finding | 40 |
| [12b · History: one folder, many runs, one graph](12b_history.ipynb) | your tests run again and again into the same Allure folder, a new day every run; the trap that hides runs as retries; the trend graph; flaky tests; the results without a browser | 35 |

Open a notebook, pick the `.venv` kernel (top right), run the cells from top to bottom with **Shift+Enter**. You work
in your own test file of lesson 6, `lessons/l06_water_meter/test_water_meter.py`: the notebooks run it, make the
report and check it. Check a step in the notebook with `A.check("12.2")`, or in a terminal with `python check.py 12.2`.

## What is in this folder

| File or folder | What it is |
|---|---|
| `evidence_12.py` | four charts of the evidence (matplotlib), one per requirement, and `png()`, which turns a chart into a picture for Allure. Import them in your test file: `from evidence_12 import png, per_hour_chart` |
| `allure-12a/`, `allure-12b/` | the Allure folder of each notebook: settings, results, history, report. Made by the notebooks; git ignores them |

## Your case file in a terminal

The notebooks run your tests for you. In a terminal, in the class folder, it is the same two commands as in lesson 10:

```bash
pytest lessons/l06_water_meter --alluredir=allure-results --clean-alluredir
npx allure generate allure-results --clean
```

The report goes to `allure-report/index.html` in the class folder, with the history of lesson 10
(`allure-history.jsonl`): mixing lessons in one history is fine for a try, but the graph then counts the tests of
both. Every run records a new day of the meter.

Next: back to [the class overview](../../README.md).
