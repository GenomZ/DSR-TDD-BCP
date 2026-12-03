"""Example 5 · R3: a Mobile telegram every minute, 54 to 66 seconds apart (10% tolerance).

    pytest solutions/l06_water_meter/test_05_mobile_every_minute.py

New: the seconds between two times, and zip(times, times[1:]): every telegram together with the next one.
"""

from datetime import datetime

from water_meter import record_telegrams


def time_of(telegram):
    """'Mobile telegram at 2026-12-03 07:42:09 Volume: 19.8' -> datetime(2026, 12, 3, 7, 42, 9)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def test_mobile_telegrams_54_to_66_seconds_apart():
    telegrams = record_telegrams(duration_minutes=1500)
    times = [time_of(t) for t in telegrams if t.startswith("Mobile")]
    wrong = []
    for before, after in zip(times, times[1:]):                 # (1st, 2nd), (2nd, 3rd), (3rd, 4th) ...
        seconds = (after - before).total_seconds()
        if not 54 <= seconds <= 66:
            wrong.append(f"{before} +{seconds:.0f} s")
    assert wrong == []


def test_one_mobile_telegram_for_every_minute_recorded():
    telegrams = record_telegrams(duration_minutes=1500)
    mobile = [t for t in telegrams if t.startswith("Mobile")]
    assert len(mobile) == 1500
