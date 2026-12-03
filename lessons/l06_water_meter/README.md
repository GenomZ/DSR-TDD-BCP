# Lesson 6 · The water meter: a Sherlockina investigation

**About 90 minutes.** A factory wants its new water meter certified. Sherlockina, the best test detective in town, has
been called to the lab, and you work for her. **This time you write the tests yourself.** Every red test can be a
clue. At the end you decide: certified, or not?

Your teacher shows example tests during the lesson, one at a time. Try your own version first, then compare.

You need lessons 1 and 2.

## The case

The meter sends its readings by radio, as short messages called **telegrams**. A receiver in the lab, the **gateway**,
collects them. There are two kinds:

| Telegram | Carries |
|---|---|
| **Mobile** | the time, and the volume of water that has passed through the meter so far, in dm³ |
| **Static** | the time, and the status of the meter |

What they look like exactly: run the starter file (step 1 below) and see for yourself.

The **certification requirements**, from the factory:

| | Requirement |
|---|---|
| R1 | Every hour the meter sends **one** Static telegram with its status. |
| R2 | The status says **OK** the whole time the meter works. |
| R3 | Every minute the meter sends a Mobile telegram. Timing tolerance 10%: **54 to 66 seconds** apart. |
| R4 | A Mobile telegram carries the volume of water that has passed, counted from zero when you start recording. |
| R5 | The pump pushes exactly **10 dm³ per minute** through the meter, one way only. Assume the pump is never wrong. |

## Your files

| File | What it is |
|---|---|
| `water_meter.py` | the lab: `record_telegrams(duration_minutes)` switches the receiver on and gives back the telegrams that arrived, as a list of text. **Do not read it**: it spoils the mystery |
| `test_water_meter.py` | your case file in code. It has the requirements, a `TODO`, and the line that imports the lab |
| [case_file.md](case_file.md) | your notes: one line per clue |
| [examples/](examples/README.md) | stuck? Three starts: plain pytest, pytest's decorators and parametrize, the same with Allure |

## How a detective works

1. **Look before you judge.** Open `test_water_meter.py` and run it with the play triangle (top right of the editor).
   Look at **everything** that comes out, from the first line to the last. Is it what you asked for?
2. **Pick one requirement.** Write one test for it in `test_water_meter.py`: record telegrams, pick out what the
   requirement talks about, `assert` what it promises.
3. **Run your test** (the Testing panel, or `pytest lessons/l06_water_meter`). **Red:** a clue, or a mistake in your
   test. **Green:** the requirement holds, for this recording.
4. **Check your clue:** `python check.py 6`, or Ctrl+Shift+B in `test_water_meter.py` (below).
5. **Write the clue** into `case_file.md`: what, when, who might be to blame.
6. Next requirement. Then look again: is there something no requirement talks about, but a detective would write down?

**Detective's rules.** A recording can be long or short: does yours cover everything the requirement talks about? Run
a red test twice: is it red every time? One red line says *something* is wrong; it does not say *who* did it.

## Your toolbox

Python you may need. None of it is a test yet: putting the pieces together is your job.

| You want | Python |
|---|---|
| only the telegrams of one kind | `[t for t in telegrams if t.startswith("Static")]` |
| a piece of a text | `"Volume: 19.8".split("Volume: ")` gives `['', '19.8']` |
| a number from a text | `float("19.8")` |
| a time from a text | `datetime.strptime("2026-12-07 09:01:04", "%Y-%m-%d %H:%M:%S")` (`from datetime import datetime`) |
| the seconds between two times | `(later - earlier).total_seconds()` |
| the hour of a time | `time.hour` |
| how often something is in a list | `my_list.count(thing)` |
| every item together with the next one | `zip(items, items[1:])` gives (1st, 2nd), (2nd, 3rd), ... |
| a number with a tolerance | `assert flow == pytest.approx(10, rel=0.01)` (1%) |

**A trick: make a list of what is wrong.** The test is red, and pytest shows the whole list: all the clues at once.

```python
wrong = [t for t in telegrams if ...what is wrong with t...]
assert wrong == []
```

## The check: is my red test a real clue?

A red test can be a clue, or a test that is wrong itself. `python check.py 6` runs your tests on the meter of the lab,
on a **perfect meter** that does everything the requirements say, and on six meters that each have one problem. It
tells you which of your red tests are real clues and how many of the problems they point at, never which ones are
left. It looks like this:

```text
Lesson 6: are your clues real?
  3 tests in lessons/l06_water_meter/test_water_meter.py, each run on the meter, on a perfect meter, and on 6 meters with one problem each.
  [PASS] test_a is a real clue: red on the meter, green on a perfect meter
  [FAIL] test_b is red on a perfect meter too: the test itself is wrong
         On the perfect meter: AssertionError: assert 10.009 == 10.0
         Hint: the perfect meter does what the requirements say, with the same timing tolerance. ...
  [NOTE] test_c is green: no clue here, for this recording
  Your tests point at 1 of the 6 problems the class knows about.
  Not finished yet. Fix the first [FAIL], save the file, check again.
```

`test_b` expected exactly 10.0, but a meter that is allowed 10% timing tolerance is never exact to the third decimal.
A test that is red on a perfect meter proves nothing about this one.

## The verdict

When your teacher closes the case: is the meter certified? Fill in the last two columns of your case file, then
compare with the class. **A red test says that something is wrong. It does not say who.** That is the detective's job.

Found something the others did not? Tell your teacher, in a private message. Don't spoil it for the others.

## New words

| Word | Meaning |
|---|---|
| telegram | a short radio message from the meter |
| gateway | the receiver that collects the telegrams |
| requirement | what the product must do, written down before testing |
| certification | an official check that a product meets its requirements |
| tolerance | how far off a value may be and still count as right (here 10%) |
| tests to fail | tests that hunt for problems in a finished product |

Next: lesson 7, pre-commit and GitHub Actions.
