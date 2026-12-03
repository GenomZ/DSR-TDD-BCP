# Bonus · How airplane software is tested (DO-178C)

**About 30 minutes, optional.** You need lessons 1 and 2. You do a tiny version of three things that people who
write airplane software must do: trace, measure coverage, and show that every condition matters.

This is a taste. It does not make our calculator fit to fly.

## The five-minute version

If a calculator is wrong, you are annoyed. If the software of an airplane is wrong, people can die.
**DO-178C** is the document that says what must be shown before software may fly. The more harm a failure can do, the
more must be shown:

| Level | A failure can be | Objectives | of them checked by somebody else | Tests must reach |
|---|---|---|---|---|
| A | catastrophic | 71 | 30 | every condition matters (MC/DC), and all below |
| B | hazardous | 69 | 18 | every decision both ways, and the line below |
| C | major | 62 | 5 | every statement |
| D | minor | 26 | 2 | no coverage goal |
| E | without effect on safety | 0 | 0 | nothing |

Three ideas are worth taking home, even without an airplane:

1. **Tests come from requirements.** For every requirement you can point to its test, and for every test to its
   requirement. This is called **traceability**.
2. **Coverage tells you what you forgot**, not whether you are right.
3. **Independence**: for the important things, the person who checks is not the person who wrote it.

## Step 13.1 · Trace tests to requirements

**Why.** "Is it tested?" is not enough. The question is: *which test proves which requirement?*

Open the folder `lessons/l13_bonus_do178c/step_1`. Read `requirements_13_1.py`: three requirements.

| Requirement | Says |
|---|---|
| `"REQ-1"` | divide returns a divided by b |
| `"REQ-2"` | divide keeps the sign (negative numbers) |
| `"REQ-3"` | divide raises a `ValueError` when b is zero |

**Your turn**, in `test_13_1.py`, in the function `trace`. Two blanks: which requirement does the test prove? Type it
with the quotes.

| Test | It is about | Type |
|---|---|---|
| `test_divide_negative_number` | a negative number | `"REQ-2"` |
| `test_divide_by_zero` | zero | `"REQ-3"` |

**You should see:** four green ticks. The last test compares your trace with the list of requirements.

<!-- verify: 13.1 solution pytest -->
```text
lessons/l13_bonus_do178c/step_1/test_13_1.py::test_divide PASSED         [ 25%]
lessons/l13_bonus_do178c/step_1/test_13_1.py::test_divide_negative_number PASSED [ 50%]
lessons/l13_bonus_do178c/step_1/test_13_1.py::test_divide_by_zero PASSED [ 75%]
lessons/l13_bonus_do178c/step_1/test_13_1.py::test_every_requirement_has_a_test PASSED [100%]
```

**Check:** Ctrl+Shift+B, or `python check.py 13.1`

## Step 13.2 · Find the gap

**Why.** A trace shows what is **missing**. No other test can do that.

Run the tests of `lessons/l13_bonus_do178c/step_2`. The last one names the requirement nobody has proven:

<!-- verify: 13.2 student pytest -->
```text
lessons/l13_bonus_do178c/step_2/test_13_2.py::test_every_requirement_has_a_test FAILED [100%]
...
E       AssertionError: assert ['REQ-3'] == []
...
```

**Your turn**, in `test_13_2.py`.

| Where | Change | to |
|---|---|---|
| `test_divide_by_zero` | `____` | `ValueError` (REQ-3 says so) |
| `trace` | `None` | `"REQ-3"` |

**You should see:** four green ticks.

**Check:** Ctrl+Shift+B, or `python check.py 13.2`

## Step 13.3 · Statement and decision coverage

**Why.** **Coverage** measures which parts of the code your tests have run.

| Name | Question | Level |
|---|---|---|
| statement coverage | was every line run? | C |
| decision coverage | did every `if` go both ways, true and false? | B |

Open `calculator_13_3.py` in `lessons/l13_bonus_do178c/step_3`. It has one `if`. Run this in the terminal, **before** you
fill in anything (one red test is fine):

```bash
pytest lessons/l13_bonus_do178c/step_3 --cov=calculator_13_3 --cov-report=term-missing
```

<!-- verify: 13.3 student cov -->
```text
Name                                                 Stmts   Miss  Cover   Missing
lessons/l13_bonus_do178c/step_3/calculator_13_3.py       6      0   100%
```

100%! Every line was run. Now ask the second question: add `--cov-branch`.

```bash
pytest lessons/l13_bonus_do178c/step_3 --cov=calculator_13_3 --cov-report=term-missing --cov-branch
```

<!-- verify: 13.3 student branch -->
```text
Name                                                 Stmts   Miss Branch BrPart  Cover   Missing
lessons/l13_bonus_do178c/step_3/calculator_13_3.py       6      0      2      1    88%   10->12
```

`10->12` means: the program never went from line 10 straight to line 12. Nobody tested what happens when b **is** zero.

**Your turn**, in `test_13_3.py`. Two blanks: divide 10 by zero, and expect zero.

| Blank | Type |
|---|---|
| the number to divide by | `0` |
| the result you expect | `0` |

Run the last command again.

<!-- verify: 13.3 solution branch -->
```text
Name                                                 Stmts   Miss Branch BrPart  Cover   Missing
lessons/l13_bonus_do178c/step_3/calculator_13_3.py       6      0      2      0   100%
```

**Check:** Ctrl+Shift+B, or `python check.py 13.3`

## Step 13.4 · Every condition matters (MC/DC)

**Why.** One `if` can ask several things at once. Our toy airplane warns the pilot when the wheels are up **and** the
airplane is low **or** slow:

```python
gear_up and (low or slow)
```

Level A wants to see that **each of the three conditions matters by itself**: change only that one, and the warning
changes. The name is **MC/DC**, modified condition/decision coverage. For 3 conditions you need at least 3 + 1 = 4
tests, instead of all 8 combinations.

Open `test_13_4.py` in `lessons/l13_bonus_do178c/step_4`. The table in `rows` is the test data.

| Row | gear_up | low | slow | warning |
|---|---|---|---|---|
| 1 | True | True | False | True |
| 2 | True | False | False | False |
| 3 | False | True | False | False |

Rows 1 and 2 differ only in `low`, and the warning changes: `low` matters. Rows 1 and 3 do the same for `gear_up`.
Nothing shows that `slow` matters yet:

<!-- verify: 13.4 student pytest -->
```text
lessons/l13_bonus_do178c/step_4/test_13_4.py::test_gear_up_matters PASSED [ 50%]
lessons/l13_bonus_do178c/step_4/test_13_4.py::test_low_matters PASSED    [ 75%]
lessons/l13_bonus_do178c/step_4/test_13_4.py::test_slow_matters FAILED   [100%]
```

**Your turn.** Change the last row in `rows`: like row 2, but slow. Then there is a warning.

| Row 4 now | Make it |
|---|---|
| `(True,  False, False, False),` | `(True,  False, True,  True),` |

**You should see:** four green ticks.

**Check:** Ctrl+Shift+B, or `python check.py 13.4`

<!-- verify: 13.4 solution check -->
```text
Step 13.4: Every condition matters (MC/DC)
  [PASS] test_the_warning_is_right_in_every_row is green
  [PASS] test_gear_up_matters is green
  [PASS] test_low_matters is green
  [PASS] test_slow_matters is green
  [PASS] your test notices when the warning forgets slow
  [PASS] your test notices when the warning forgets the wheels
  All done. Go on to the next step.
```

## What you did, and what DO-178C calls it

| In this class | There |
|---|---|
| a test for each requirement (13.1, 13.2) | requirements-based testing, traceability |
| `--cov`, `--cov-branch` (13.3) | structural coverage: statement, decision |
| four rows instead of eight (13.4) | MC/DC |
| the check that plants bugs in your calculator | a second look at your tests (DO-178C asks people for that) |
| the water meter in lesson 6 | certification against written requirements |

**A question to discuss.** In step 2.4 you wrote the test *and* the code. Level A often does not allow that. Why not?

<details><summary>Answer (click)</summary>

If you misunderstood the requirement, you misunderstand it twice: the wrong test agrees with the wrong code, and
everything is green. A second person would have to make the same mistake.
</details>

## Read more

**A recent paper on exactly this kind of testing:**
I. Rhouas, K. Nafil, "A DMAIC-Based Engineering Method for Agile-Lean Tailoring in DO-178C Software Verification",
*IEEE Access*, vol. 14, pp. 142722-142745, 2026.
[doi.org/10.1109/access.2026.3729359](https://doi.org/10.1109/access.2026.3729359)
([IEEE Xplore](https://ieeexplore.ieee.org/document/11674104)). Free to read (CC BY 4.0).

What its abstract says, in plain words: the rules for airplane software are strict, so teams find it hard to
**improve** how they test without breaking a rule. The authors use a five-step loop, **DMAIC**, to find out where
verification is slow or weak, and to bring in agile and lean habits without losing compliance. They try it in an
industrial case: requirements-based testing of level A software. They report better verification readiness and
performance, with traceability and independence kept.

| DMAIC | Question | A small example from our class (ours, not the paper's) |
|---|---|---|
| **D**efine | what must be shown? | three requirements for `divide` |
| **M**easure | where are we? | `assert ['REQ-3'] == []`: one is not proven |
| **A**nalyze | why? | nobody tested zero |
| **I**mprove | change one thing | write that test |
| **C**ontrol | keep it that way | `test_every_requirement_has_a_test` runs on every push |

**Sources for this page**

* Levels and numbers of objectives: [Wikipedia, DO-178C](https://en.wikipedia.org/wiki/DO-178C), which cites Annex A of
  the standard. The standard itself is sold by RTCA.
* How the US authority uses it: [FAA AC 20-115D](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_20-115D.pdf)
* Coverage per level: [Military+Aerospace, DO-178C software certification](https://www.militaryaerospace.com/sponsored/article/55416007/do-178c-software-certification-for-aerospace-and-defense-from-code-to-flight)
  (a sponsored article)
* MC/DC and the n + 1 rule: K. Hayhurst and others, [A Practical Tutorial on Modified Condition/Decision
  Coverage](https://ntrs.nasa.gov/citations/20010057789), NASA/TM-2001-210876 (written for DO-178B, the version before)
