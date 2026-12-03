# Lesson 6 · The teacher's examples and answers

Nothing in `lessons/` links here. Students write their own tests in `lessons/l06_water_meter/test_water_meter.py`;
you show these examples during the lesson, one at a time, when the room is stuck or ready for the next idea. Each
example adds one new Python or pytest idea and finds one more clue. `water_meter.py` here is the same file the students
have: the original of the 2024 class, unchanged, without `if __name__ == "__main__":` on purpose.

```bash
python solutions/l06_water_meter/look_01.py                    # example 1 is a script
pytest solutions/l06_water_meter/test_02_status.py             # the others are tests
python check.py solutions/l06_water_meter/test_02_status.py    # what the students' check makes of an example
```

## The examples, in the order to show them

| # | File | New idea | Finds | Red how often (one run) |
|---|---|---|---|---|
| 1 | `look_01.py` | print, count, `startswith` | about 1,270 lines for "60 minutes": the import ran the meter (see example 9) | |
| 2 | `test_02_status.py` | the pattern: record, list what is wrong, `assert wrong == []` | ERROR at 13:00 | 89% (on the other days 13:00 says OK, twice) |
| 3 | `test_03_static_every_hour.py` | a telegram's time as a `datetime`; every full hour | hours without a Static telegram | almost always |
| 4 | `test_04_static_twice.py` | `list.count` | the same Static telegram twice, to the second | 93% |
| 5 | `test_05_mobile_every_minute.py` | seconds between times, `zip(times, times[1:])` | the silence after midnight; fewer Mobile telegrams than minutes | always (25 hours always hold a midnight) |
| 6 | `test_06_volume.py` | `float`, a green test is a result too | R4 holds; 9.9 dm³ per telegram, not 10; the volume stops during the silence | always |
| 7 | `test_07_short_tests.py` | `@pytest.mark.parametrize` | the same test is green for 1 hour and red for a day | depends on the time of day |
| 8 | `test_08_statistics.py` | `@pytest.fixture(scope="module")`, 30 days, shares | how big each problem is; `pytest -s` prints the table of the month | |
| 9 | `test_09_import.py` | `subprocess`: import in a fresh Python | `import water_meter` prints about 1,200 lines | always |
| 10 | `test_10_same_day.py` | `monkeypatch` the meter's clock, `random.seed` the dice | the same day on every laptop: Monday 7 December, seed 1 | green: it pins the evidence |
| | `test_case_file.py` | all of it, one recording of a week | every clue, red in the same places on every run | |

**Example 1, the teaching moment.** The starter asks for 60 minutes and prints about 1,270 lines, starting at the time
it was run and going on for 20 hours. Don't explain it. Wait until someone asks why, or ask the room: "How many lines
did you expect? Where do the others come from?" Only the students who look at the first line find it. Example 9 is
the test for it, and the fix is one line in their copy of the meter (they may fix their own copy, it is theirs):

```python
if __name__ == "__main__":          # run the example only when the file is started, not when it is imported
    duration_minutes = 1200
    ...
```

Then example 9 turns green on their computer: the test that found the bug now guards the fix. `python check.py --reset 6`
puts the original back (their version is kept as `water_meter.py.bak`), and the check always judges the original.

**Examples 2 and 4 can be green.** About one day in nine, 13:00 says OK (twice); about one day in fourteen, nothing
arrives twice. If it happens live, run it again, and keep the moment for example 7: a test that is red on some runs
and green on others is **flaky**, and here that is a clue.

**Example 7 depends on the clock.** A recording starts at the moment the test runs. In the morning, 10 hours hold 13:00;
in the afternoon they hold midnight instead. Run it before and after lunch.

## The answers

The 2024 story is in the docstring of `water_meter.py` ("NO PEAKING ... OK. YOu are a patient one."); students who scroll
that far find it. The meter is innocent; the lab is guilty, except for the last two rows.

| Clue | Evidence (measured over 2,000 days) | Whose fault | What to do |
|---|---|---|---|
| ERROR at 13:00 (R2) | 89% of days. On the other 11%, 13:00 says OK, twice | the lab: lunch, everybody leaves at once, and the doors, the lift and the people disturb the meter (bonus points for guessing it) | don't test next to the canteen rush |
| Static telegrams missing (R1) | 20% of the hours have none; 70% have exactly one (the docstring's "70% received") | the lab: the radio is full of telegrams from a new batch of meters tested in the same room | test in a **shield box**, a Faraday cage that keeps other signals out |
| the same Static telegram twice (R1) | 10% of the hours, identical to the second | the gateway: a firmware bug | report it to the gateway's developers |
| silence after midnight (R3) | every night, 6 to 13 minutes, on half of the nights with one stray telegram in the middle. The 00:00 Static telegram is not hit | the lab's IT: the network is restarted every night and the gateway loses power | switch the restart off during tests, or give the gateway its own power |
| 9.9 dm³ instead of 10 (R5) | every telegram adds exactly 9.9 | the pipes: a leak of 0.1 dm³ per minute after the meter | a closed test system, or a second, trusted meter later in the pipe |
| the volume stops during the silence (R5) | after 6 to 13 silent minutes the volume is only 9.9 higher: 50 to 120 dm³ never counted, every night | not in the 2024 story. Either the restart cuts the meter's power too, or the meter only counts while it can send | a good debate: the gateway's outage alone cannot explain it |
| `import water_meter` prints about 1,200 lines | always: the example at the end of the file has no `if __name__ == "__main__":` | the meter's software (the lab's tool) | the one-line fix above |

**Verdict: not certified.** Not because of the meter alone: the lab cannot produce trustworthy evidence yet.

## What else surprises the class

| Seen | Why |
|---|---|
| everybody has different evidence | the meter starts at `datetime.now()` and rolls `random` without a seed (example 10 fixes both for a test) |
| `record_telegrams(600)` lasts about 600 minutes, a few more or less | it counts telegrams, not minutes: each one is 54 to 66 seconds after the last |
| Static telegrams are not on the full hour | they come with the first Mobile telegram after it, up to 66 seconds late |
| "duration 1500" gives 1,488 to 1,495 Mobile telegrams | the silence after midnight |
| the flow over a whole day is 9.84, not 9.9 | the volume stops during the silence (the second-to-last row above) |
| the first volume is 9.9, not 0 | the first telegram already counts one minute of water: R4 holds |

## The check of the students (`python check.py 6`)

`tools/meter_check.py` runs every `test_*.py` of `lessons/l06_water_meter` on eight meters: the original (dice fixed,
so it says the same twice), a perfect meter with the same mechanics, and six meters with one problem each (the six rows
of the answers above, the import included). A test red on the original and green on the perfect meter is a real clue;
red on both is a wrong test, with the perfect meter's message as the hint. It counts how many of the six problems the
red tests point at and never names the ones that are left. It takes a few seconds. Run it on any example to see what
students see: `test_case_file.py` gets 6 of 6.
