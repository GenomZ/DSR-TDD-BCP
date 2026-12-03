# Testing, TDD and BDD in Python

A hands-on class: you test a small calculator, then build it test by test, then investigate a water meter that
somebody wants to have certified.

**Start here: [Lesson 0 · Get ready](lessons/l00_setup/lesson_0.ipynb)** (a notebook: you can read it before anything is installed)

## Lessons

Do them in order. Every lesson is a guide you follow at your own speed.

| # | Lesson | You do |
|---|---|---|
| 0 | [Get ready](lessons/l00_setup/lesson_0.ipynb) (notebook) | install Python, VS Code and pytest; run one green and one red test |
| 1 | [Testing](lessons/l01_testing/lesson_1.ipynb) (notebook) | write your first tests, read a red one, catch a bug |
| 2 | [Test driven development](lessons/l02_tdd/lesson_2.ipynb) (notebook) | first the test, then the code: build the calculator |
| 3 | [TDD with a test list](lessons/l03_test_list/lesson_3.ipynb) (notebook) | a list of empty tests; write each one, see it red, make it green: the memory buttons |
| 4 | [BDD: tests in plain words](lessons/l04_bdd/lesson_4.ipynb) (notebook) | Gherkin scenarios, Python generated from them with pytest-bdd, a table of examples |
| 5 | [Advanced testing](lessons/l05_advanced/lesson_5.ipynb) (notebook) | fixtures, `approx`, error messages, printed text, fakes and mocks, files, unittest |
| 6 | [The water meter](lessons/l06_water_meter/README.md) | a Sherlockina investigation: write your own tests of a meter against its certification requirements |
| 7 | [pre-commit and GitHub Actions](lessons/l07_github_actions/README.md) (3 notebooks) | your own repository: a gate with black and flake8 that stops your mistakes, the same checks on GitHub, documentation on GitHub Pages |
| 10 | [Allure: install it, first report](lessons/l10_allure_setup/README.md) | install Node and Allure (Windows, macOS, Linux), make a report, check that its history works; tools that need no browser |
| 11 | [Allure on the calculator](lessons/l11_allure_calculator/lesson_11.ipynb) (notebook) | titles, features, severity, steps and attachments in the report |
| 12 | [Allure on the water meter](lessons/l12_allure_water_meter/README.md) (2 notebooks) | your water meter tests as a report with pictures of the evidence; run them again and again and watch the history graph |
| bonus | [How airplane software is tested](lessons/l13_bonus_do178c/README.md) | trace tests to requirements, measure coverage, MC/DC (DO-178C) |

Lessons 8 and 9 are being written: decorators. Lessons 6 and 7 need only lessons 1 and 2 (lesson 5 helps with 6);
lessons 10 to 12 need lessons 1, 2 and 6.

## How to work

1. Read the step in the guide.
2. Fill the blanks `____`: in the file of the step (save it), or in a notebook cell (**Shift+Enter**).
3. Run the tests: the flask icon in VS Code, or in a notebook the cell that starts with `%%ipytest`.
4. Compare with **You should see**.
5. Check the step: **Ctrl+Shift+B** (Mac: **Cmd+Shift+B**), or in a notebook the cell `check("1.3")`. You get
   `[PASS]` or `[FAIL]` with a hint.

Lessons 1 to 5 are notebooks: open them in VS Code and pick the `.venv` kernel
([lesson 0, part B](lessons/l00_setup/lesson_0.ipynb)). Stuck for 10 minutes? Look into `solutions`, then write it
yourself.

| Command | What it does |
|---|---|
| `python check.py setup` | is my computer ready? |
| `python check.py 1.3` | check step 1.3 (in a notebook: the saved notebook) |
| `python check.py 1` | check all steps of lesson 1 |
| `python check.py --reset 1.3` | a fresh copy of the files, or the notebook cells, of step 1.3 |
| `pytest lessons/l00_setup/step_1` | run the tests of step 0.1 |

## What is where

| Folder | What is in it |
|---|---|
| `lessons` | the guides and the files you work in |
| `solutions` | the answers, in folders with the same names |
| `tools` | makes and checks the class material; you do not need it |
| `instructor` | notes for the teacher |
| `slides`, `legacy` | older material |

## For the maintainer

Edit the sources in `tools/src/*.src`, never the `.py` files in `lessons` and `solutions`: they are generated. The
guides (`lessons/*/README.md`) are written by hand.

| Command | What it does |
|---|---|
| `python tools/build.py` | writes the student and solution files from the sources |
| `python tools/verify.py` | checks everything, including that every "You should see" is what really comes out |

The notebooks (`lessons/*/*.ipynb`) are generated too, from `tools/notebooks/src/*.py`:
`python tools/notebooks/nb.py` writes them, `python tools/notebooks/run.py` runs them in a real kernel (lessons 11
and 12 need Node and `npm install` for Allure 3; their checks are in `tools/allure_kit.py`). The checks
of lessons 1 to 5 live in `tools/steps.py` (`NOTEBOOK_STEPS`) and run through `tools/notebook_kit.py`; lessons 4
and 5 (`runner="pytest"`) are checked by writing their cells as files and running pytest and pytest-bdd on them.

A new step needs a folder in `tools/src`, an entry in `tools/steps.py` and a heading in its guide. A file in a
lesson folder itself, such as `water_meter.py`, is shared by all steps of the lesson (`pytest.ini` puts it on the path). Names carry the
step number (`calculator_2_1.py`, `test_2_1.py`): with equal names in two folders, pytest mixes the folders up.
Lesson 6 has no steps: students write their own tests, and `python check.py 6` (`tools/meter_check.py`) judges them.
