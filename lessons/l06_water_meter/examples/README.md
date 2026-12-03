# Lesson 6 · Examples to start your case

Three files with the same first tests, written three ways. They are a start, not the whole case: each one checks
R2 and R4 and leaves R1, R3 and R5 to you. Copy what you like into your own `test_water_meter.py`, then check it
with `python check.py 6`.

| File | Shows | Run it |
|---|---|---|
| [example_1_plain.py](example_1_plain.py) | plain pytest: helpers that read a telegram, tests for the helpers, one test per requirement | `pytest lessons/l06_water_meter/examples/example_1_plain.py` |
| [example_2_decorators.py](example_2_decorators.py) | pytest's decorators: `@pytest.fixture` (record once, judge many times), `@pytest.mark.parametrize` (a table of examples; recordings of different lengths), `@pytest.mark.skip` (starts for R1, R3 and R5) | `pytest lessons/l06_water_meter/examples/example_2_decorators.py` |
| [example_3_allure.py](example_3_allure.py) | the tests of example 2 with Allure: `feature`, `story`, `title` (with a parameter in it), `severity`, `description`, steps, and the telegrams attached as evidence | see below |

Example 3, as a report (lesson 10 installs Allure):

```bash
pytest lessons/l06_water_meter/examples/example_3_allure.py --alluredir=allure-results --clean-alluredir
npx allure generate allure-results --clean
```

Then open `allure-report/index.html`. Without `--alluredir` the Allure decorators do nothing: the file runs as plain
pytest.

**Name the file in the command.** The examples are called `example_*.py`, not `test_*.py`, so that
`pytest lessons/l06_water_meter` and `python check.py 6` run only your own tests. pytest runs a file you name, whatever
it is called.

**Red is fine.** The examples record the real meter. A red test here is a clue, the same as in your own file. Run a
red test twice: is it red every time?
