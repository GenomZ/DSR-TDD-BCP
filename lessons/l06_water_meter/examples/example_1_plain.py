"""Example 1 · Plain pytest: no decorators, no Allure. A start for your case, not the whole case.

    pytest lessons/l06_water_meter/examples/example_1_plain.py

Every test here does three things: record telegrams, keep the ones a requirement talks about, assert what the
requirement promises. Copy what you like into your own test_water_meter.py, then ask: python check.py 6.

Example 2 does the same with pytest's decorators (a fixture, parametrize). Example 3 adds Allure.
"""

from datetime import datetime

from water_meter import record_telegrams

MINUTES = 25 * 60  # 25 hours: every hour of the day at least once. Is a shorter recording enough? Example 2 asks.


# ============================================================ the detective's tools: one telegram (a text) -> a value
def time_of(telegram):
    """'Mobile telegram at 2026-12-07 09:01:04 Volume: 123.4' -> datetime(2026, 12, 7, 9, 1, 4)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    """'Mobile telegram at 2026-12-07 09:01:04 Volume: 123.4' -> 123.4"""
    return float(telegram.split("Volume: ")[1])


def status_of(telegram):
    """'Static telegram at 2026-12-07 10:00:31 STATUS: OK' -> 'OK'"""
    return telegram.split("STATUS: ")[1]


# ============================================================ test the tools first: a wrong tool makes every test lie
def test_the_tools_read_a_mobile_telegram():
    telegram = "Mobile telegram at 2026-12-07 09:01:04 Volume: 123.4"
    assert time_of(telegram) == datetime(2026, 12, 7, 9, 1, 4)
    assert volume_of(telegram) == 123.4


def test_the_tools_read_a_static_telegram():
    telegram = "Static telegram at 2026-12-07 10:00:31 STATUS: OK"
    assert time_of(telegram) == datetime(2026, 12, 7, 10, 0, 31)
    assert status_of(telegram) == "OK"


# ============================================================ the requirements
def test_r2_the_status_is_always_ok():
    telegrams = record_telegrams(duration_minutes=MINUTES)
    static = [t for t in telegrams if t.startswith("Static")]
    not_ok = [t for t in static if status_of(t) != "OK"]
    assert not_ok == []  # red? pytest prints the whole list: every clue at once


def test_r4_the_volume_is_counted_from_zero():
    telegrams = record_telegrams(duration_minutes=MINUTES)
    mobile = [t for t in telegrams if t.startswith("Mobile")]
    first = volume_of(mobile[0])
    assert 0 <= first <= 11  # at most one minute of water: 10 dm³, plus the 10% timing tolerance


# Your turn. The pieces are in "Your toolbox" of the lesson's README.
#   R1  one Static telegram every hour:        the hour of each Static telegram, time_of(t).hour; how often: .count
#   R3  a Mobile telegram every 54 to 66 s:    the times of the Mobile telegrams, zip(times, times[1:])
#   R5  exactly 10 dm³ per minute:             the volume, and the time it took to flow
