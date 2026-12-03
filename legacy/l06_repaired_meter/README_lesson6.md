# Lesson 6 · The water meter: a Sherlockina investigation

**About 90 minutes.** A factory wants its new water meter certified. Sherlockina, the best test detective in town, has
been called to the lab. You write the tests. Every red test is a **clue**. At the end you decide: certified, or not?

You need lessons 1 and 2. You do not need to open `meter_lab.py`. (Its last part tells the whole story. Don't spoil it.)

## The case

The meter sends its readings by radio, as short messages called **telegrams**. A receiver in the lab, the **gateway**,
collects them. There are two kinds:

| Telegram | Looks like this |
|---|---|
| **Mobile** | `Mobile telegram at 2026-12-07 09:01:04 Volume: 10.6` |
| **Static** | `Static telegram at 2026-12-07 09:00:04 STATUS: OK` |

The **certification requirements**, from the factory:

| | Requirement | Case |
|---|---|---|
| R1 | Every hour the meter sends **one** Static telegram with its status. | 6.3, 6.4 |
| R2 | The status says **OK** the whole time. | 6.2 |
| R3 | Every minute the meter sends a Mobile telegram. Timing tolerance 10%: **54 to 66 seconds** apart. | 6.5 |
| R4 | A Mobile telegram carries the volume of water that has passed, in dm³, counted from zero at the start. | 6.1, 6.6 |
| R5 | The pump pushes exactly **10 dm³ per minute** through the meter. | 6.6 |

**Your tools.** The lab can record what arrives. Every recording starts on Monday at 9:00:

```python
from meter_lab import record_telegrams, mobile, static

telegrams = record_telegrams(minutes=60)       # a list of telegrams, as text

for time, volume in mobile(telegrams):         # the Mobile telegrams: when, and the volume so far
    ...
for time, status in static(telegrams):         # the Static telegrams: when, and the status
    ...
```

**Your case file.** Open [case_file.md](case_file.md). After every case, write one line in it.

### A new trick: make a list of what is wrong

Every case uses the same pattern. Read it once, slowly:

```python
not_ok = [str(time) for time, status in static(telegrams) if status != "OK"]
assert not_ok == []
```

| Part | Means |
|---|---|
| `[ ... ]` | make a list |
| `str(time)` | of the times, as text |
| `for time, status in static(telegrams)` | look at every Static telegram |
| `if status != "OK"` | but keep only those whose status is not OK (`!=` means "is not equal to") |
| `assert not_ok == []` | the list must be empty |

If the test is red, pytest shows the list: **all the clues at once**.

## Step 6.1 · Look at the evidence

**Why.** A detective looks before judging. Open `lessons/l06_water_meter/step_1/look_6_1.py`.

**Your turn.** Two blanks.

| Blank | Type |
|---|---|
| minutes in one hour | `60` |
| count the Static telegrams, like the line above it | `static(telegrams)` |

Run the file with the play triangle.

**You should see:**

<!-- verify: 6.1 solution run -->
```text
Mobile telegram at 2026-12-07 09:00:01 Volume: 0.2
Static telegram at 2026-12-07 09:00:04 STATUS: OK
Mobile telegram at 2026-12-07 09:01:04 Volume: 10.6
Telegrams in one hour: 61
Mobile telegrams: 60
Static telegrams: 1
```

60 Mobile, one a minute. One Static, at the full hour. The volume starts near zero. Looks perfect.

**Check:** Ctrl+Shift+B, or `python check.py 6.1`

## Step 6.2 · Does the meter always say OK?

**Why.** Requirement R2: the status says OK **the whole time**. Open `lessons/l06_water_meter/step_2/test_6_2.py`. Two
tests: one for an hour, one for a whole day.

**Your turn.** Two blanks.

| Test | Blank | Type |
|---|---|---|
| `test_status_is_ok_for_one_hour` | the status R2 wants | `"OK"` (with the quotes) |
| `test_status_is_ok_for_one_day` | the minutes in one day | `1440` (that is 24 * 60) |

Run the tests.

**You should see:** the hour is green. The day is red.

<!-- verify: 6.2 solution pytest -->
```text
lessons/l06_water_meter/step_2/test_6_2.py::test_status_is_ok_for_one_hour PASSED [ 50%]
lessons/l06_water_meter/step_2/test_6_2.py::test_status_is_ok_for_one_day FAILED [100%]
...
E       AssertionError: assert ['2026-12-07 13:00:04'] == []
...
```

**Your first clue.** At 13:00 the meter did not say OK. And a test of one hour would have certified it!
**A short test hides problems.**

**Case file.** Write: what (status not OK), when (13:00), and your guess: who is to blame? The meter? The gateway? The lab?

**Check:** Ctrl+Shift+B, or `python check.py 6.2`

<!-- verify: 6.2 solution check -->
```text
Step 6.2: Is the status always OK?
  [PASS] test_status_is_ok_for_one_hour is green
  [PASS] test_status_is_ok_for_one_day is RED: the bug is caught
  [PASS] the same test is green in a perfect lab: it is not wrong itself
  All done. Go on to the next step.
```

The last line: the check ran your test in a perfect lab too. There it was green. So your test is right, and the red is
a real clue. A test that is red everywhere would prove nothing.

## Step 6.3 · A Static telegram every hour?

**Why.** R1: every hour one Static telegram. A day has 24 hours, numbered 0 to 23. Which hours had none?
Open `test_6_3.py` in `lessons/l06_water_meter/step_3`.

**Your turn.** One blank: keep the hours in which nothing arrived.

| Blank | Type |
|---|---|
| the hour is not in the list `hours` | `hour not in hours` |

**You should see:**

<!-- verify: 6.3 solution pytest -->
```text
lessons/l06_water_meter/step_3/test_6_3.py::test_a_static_telegram_in_every_hour FAILED [100%]
...
E       AssertionError: assert [0, 6, 7, 15, 16] == []
...
```

**Clue.** Five hours are missing: 0:00, 6:00, 7:00, 15:00, 16:00. Look closely: is 0:00 like the others? Keep that in mind
for case 6.5.

**Case file.** One line. **Check:** Ctrl+Shift+B, or `python check.py 6.3`

## Step 6.4 · Only one Static telegram each hour?

**Why.** R1 says **one**. Did any hour get two? Open `test_6_4.py` in `lessons/l06_water_meter/step_4`.

**Your turn.** One blank: keep the hours that are in the list more than once.

| Blank | Type |
|---|---|
| how often the hour is in `hours`, more than 1 | `hours.count(hour) > 1` |

**You should see:**

<!-- verify: 6.4 solution pytest -->
```text
lessons/l06_water_meter/step_4/test_6_4.py::test_no_static_telegram_twice FAILED [100%]
...
E       assert [3, 4] == []
...
```

**Clue.** At 3:00 and 4:00 the same telegram arrived **twice**, with the very same second. Can a meter send the same
second twice? Or did somebody else repeat it?

**Case file.** One line. **Check:** Ctrl+Shift+B, or `python check.py 6.4`

## Step 6.5 · A Mobile telegram every minute?

**Why.** R3: Mobile telegrams 60 seconds apart, give or take 10%. Open `test_6_5.py` in `lessons/l06_water_meter/step_5`.
`gaps(times)` gives every time together with the seconds until the next telegram.

| | seconds |
|---|---|
| exactly | 60 |
| 10% less | 54 |
| 10% more | 66 |

**Your turn.** Two blanks: the shortest and the longest gap allowed.

**You should see:**

<!-- verify: 6.5 solution pytest -->
```text
lessons/l06_water_meter/step_5/test_6_5.py::test_mobile_telegrams_54_to_66_seconds_apart FAILED [100%]
...
E       AssertionError: assert ['2026-12-07 23:59:05 +419 s'] == []
...
```

**Clue.** At 23:59 a telegram arrived, and the next one 419 seconds later: 7 minutes of silence, right after midnight.
Remember the missing 0:00 from case 6.3? Same night, same silence.

**Case file.** One line. **Check:** Ctrl+Shift+B, or `python check.py 6.5`

## Step 6.6 · Exactly 10 dm³ per minute?

**Why.** R5: the pump gives exactly 10 dm³ per minute. The last Mobile telegram says how much water has passed in total,
and when. Total divided by minutes is the **flow**. Open `test_6_6.py` in `lessons/l06_water_meter/step_6`.

**Your turn.** Two blanks.

| Blank | Type |
|---|---|
| the flow: dm³ per minute | `volume / minutes` |
| the flow of the pump | `10.0` |

**You should see:**

<!-- verify: 6.6 solution pytest -->
```text
lessons/l06_water_meter/step_6/test_6_6.py::test_flow_is_10_per_minute FAILED [100%]
...
E       assert 9.9 == 10.0
...
```

**Clue.** 9.9, not 10. Every minute, 0.1 dm³ is missing. Where does it go? Notice something too: the volume after the
midnight silence went on as if nothing happened. So the meter kept counting during those 7 minutes.

**Case file.** One line. **Check:** Ctrl+Shift+B, or `python check.py 6.6`

## The verdict

Run all the cases together:

```bash
pytest lessons/l06_water_meter/step_2 lessons/l06_water_meter/step_3 lessons/l06_water_meter/step_4 lessons/l06_water_meter/step_5 lessons/l06_water_meter/step_6
```

Five red tests, five requirements broken. **Not certified.** Fill in the last column of your case file: what would you
do about each clue? Then compare with Sherlockina.

<details><summary>Sherlockina's notes (open after your case file is complete)</summary>

"The meter is innocent. The lab is guilty."

| Case | Clue | Whose fault | Why | What to do |
|---|---|---|---|---|
| 6.2 | ERROR at 13:00 | the lab | lunch: everybody leaves at the same time, and the doors, the lift and the people disturb the meter | don't run tests next to the canteen rush, or test again |
| 6.3 | hours 6, 7, 15, 16 missing | the lab | the radio is full: a whole batch of new meters is tested in the same room, and telegrams collide | test in a **shield box**: a metal box (a Faraday cage) that keeps all other radio signals out |
| 6.4 | 3:00 and 4:00 twice | the gateway | a bug in the gateway's software: the same telegram, to the second, can't be sent twice by the meter | report it to the people who make the gateway |
| 6.3, 6.5 | silence after midnight, 0:00 missing | the lab's IT | every night the network is restarted automatically; the gateway loses power for 5 to 10 minutes | switch the restart off during tests, or give the gateway its own power |
| 6.6 | 9.9 instead of 10 | the pipes | a leak of 0.1 dm³ per minute between the pump and the meter. From the telegrams alone you can't tell a leak from a meter that counts 1% too little. A second, trusted meter in the same pipe told them apart: the floor was wet | fix the leak, and keep a second meter in the pipe |

**A red test says that something is wrong. It does not say who.** That is the detective's job.
</details>

## Step 6.7 · Case closed: the fixed lab

**Why.** The lab got a shield box, the gateway got new software, the night restart was switched off, and the leak was
fixed. Same meter, same five tests. Open `test_6_7.py` in `lessons/l06_water_meter/step_7`: the five tests from your
cases, together. Run them first as they are: five red.

**Your turn.** In `one_day`, change the lab.

| Now | Make it |
|---|---|
| `lab="test lab"` | `lab="shield box"` |

**You should see:** five green ticks. **Certified.**

<!-- verify: 6.7 solution pytest -->
```text
lessons/l06_water_meter/step_7/test_6_7.py::test_r2_status_is_ok PASSED  [ 20%]
lessons/l06_water_meter/step_7/test_6_7.py::test_r1_a_static_telegram_in_every_hour PASSED [ 40%]
lessons/l06_water_meter/step_7/test_6_7.py::test_r1_no_static_telegram_twice PASSED [ 60%]
lessons/l06_water_meter/step_7/test_6_7.py::test_r3_mobile_telegrams_54_to_66_seconds_apart PASSED [ 80%]
lessons/l06_water_meter/step_7/test_6_7.py::test_r5_flow_is_10_per_minute PASSED [100%]
```

The same tests that hunted for problems (tests to fail) now guard the result (tests to pass). Run them after every change
to the lab, and nobody can break it unnoticed.

**Check:** Ctrl+Shift+B, or `python check.py 6.7`

## Case 6.8 · Bonus: one week in the shield box

There is no table, no check and no answer for this case in the class material.

The meter is certified after one day in the shield box. The customer runs it for a week. Open `test_6_8.py` in
`lessons/l06_water_meter/step_8` and run it: the flow test is red again.

* What happened? Look at the evidence first (step 6.1 shows you how).
* When did it happen?
* Write a test that points right at the problem, not only at the flow.
* Whose fault is it this time?

Found it? Tell your teacher, in a private message. Don't tell the others.

## New words

| Word | Meaning |
|---|---|
| telegram | a short radio message from the meter |
| gateway | the receiver that collects the telegrams |
| requirement | what the product must do, written down before testing |
| certification | an official check that a product meets its requirements |
| tolerance | how far off a value may be and still count as right (here 10%) |
| tests to fail | tests that hunt for problems in a finished product |
| shield box | a metal box that keeps other radio signals out (a Faraday cage) |

Next: lesson 7, documentation and GitHub Actions.
