"""Example 2 · The tests of example 1 with pytest's decorators. Still no Allure.

    pytest lessons/l06_water_meter/examples/example_2_decorators.py

A decorator is the line with @ above a function. It changes how pytest runs the function:

    @pytest.fixture(scope="module")     one recording, shared by every test that asks for it by name. Recording takes
                                        time, and every test then judges the same evidence
    @pytest.mark.parametrize            one test, run once for every value in a list: each value is green or red alone
    @pytest.mark.skip                   a test that is not ready yet: pytest reports it as skipped, not green
"""

from datetime import datetime

import pytest

from water_meter import record_telegrams


# ============================================================ the detective's tools (the same as in example 1)
def time_of(telegram):
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    return float(telegram.split("Volume: ")[1])


def status_of(telegram):
    return telegram.split("STATUS: ")[1]


# ============================================================ parametrize: one test, a table of examples
# Every row is its own test. A new kind of telegram turns up? Add a row, not a test.
@pytest.mark.parametrize(
    "telegram, volume",
    [
        ("Mobile telegram at 2026-12-07 09:01:04 Volume: 0.0", 0.0),
        ("Mobile telegram at 2026-12-07 09:02:03 Volume: 123.4", 123.4),
        ("Mobile telegram at 2026-12-08 23:59:59 Volume: 100000.0", 100000.0),
    ],
)
def test_volume_of(telegram, volume):
    assert volume_of(telegram) == volume

# pytest.param(..., id="...") gives every row a name: test_status_of[ok], test_status_of[not ok]
@pytest.mark.parametrize(
    "telegram, status",
    [
        pytest.param("Static telegram at 2026-12-07 10:00:31 STATUS: OK", "OK", id="ok"),
        pytest.param("Static telegram at 2026-12-07 11:00:12 STATUS: BROKEN", "BROKEN", id="not ok"),
    ],
)
def test_status_of(telegram, status):
    assert status_of(telegram) == status


# ============================================================ a fixture: record once, judge many times
@pytest.fixture(scope="module")  # "module": once for this file. Without it: once for every test that asks
def day():
    """25 hours of telegrams: every hour of the day at least once."""
    return record_telegrams(duration_minutes=25 * 60)


def test_r2_the_status_is_always_ok(day):  # the argument "day": pytest runs the fixture day() and passes its result
    not_ok = [t for t in day if t.startswith("Static") and status_of(t) != "OK"]
    assert not_ok == []


def test_r4_the_volume_is_counted_from_zero(day):
    first = volume_of(next(t for t in day if t.startswith("Mobile")))  # next(...): the first that fits
    assert 0 <= first <= 11


# A fixture and parametrize together: the same recording, a test for each kind of telegram.
@pytest.mark.parametrize("kind", ["Mobile", "Static"])
def test_the_recording_holds_telegrams_of_each_kind(day, kind):
    assert any(t.startswith(kind) for t in day)


# ============================================================ parametrize: the same requirement, different recordings
# Each length records its own telegrams, starting now. Run the file in the morning and again in the afternoon:
# which lengths are red? What does that tell you about a short test?
@pytest.mark.parametrize("minutes", [60, 6 * 60, 25 * 60], ids=["1 hour", "6 hours", "25 hours"])
def test_r2_the_status_is_ok_in_a_recording_of(minutes):
    telegrams = record_telegrams(duration_minutes=minutes)
    not_ok = [t for t in telegrams if t.startswith("Static") and status_of(t) != "OK"]
    assert not_ok == []


# ============================================================ your turn: delete the @pytest.mark.skip line, fill in
@pytest.mark.skip(reason="your turn: R1, one Static telegram every hour")
def test_r1_one_static_telegram_every_hour(day):
    static_hours = [time_of(t).strftime("%Y-%m-%d %H") for t in day if t.startswith("Static")]
    ...  # every full hour of the recording: how often is it in static_hours?


@pytest.mark.skip(reason="your turn: R3, a Mobile telegram every 54 to 66 seconds")
def test_r3_mobile_telegrams_54_to_66_seconds_apart(day):
    times = [time_of(t) for t in day if t.startswith("Mobile")]
    ...  # zip(times, times[1:]), (after - before).total_seconds()


@pytest.mark.skip(reason="your turn: R5, exactly 10 dm³ per minute")
def test_r5_10_dm3_per_minute(day):
    mobile = [t for t in day if t.startswith("Mobile")]
    ...  # how much water, in how many minutes? pytest.approx(10, rel=0.01)
