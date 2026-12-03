"""Example 8 · Statistics: one recording of 30 days.

    pytest -s solutions/l06_water_meter/test_08_statistics.py      (-s shows the table of the month)

One day can be a lucky day. A month cannot: the rare problems become numbers. Two kinds of tests here:

    test_no_...        the requirement. Red: the meter cannot be certified.
    test_how_often_... the size of the problem, for the report. Green while the problem stays as big as measured.

New: a fixture with scope="module" records the month once for all tests of the file (lesson 4 has fixtures).
"""

from datetime import datetime, timedelta

import pytest

from water_meter import record_telegrams

DAYS = 30


def time_of(telegram):
    """'Static telegram at 2026-12-03 08:00:11 STATUS: OK' -> datetime(2026, 12, 3, 8, 0, 11)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    return float(telegram.split("Volume: ")[1])


def hour_of(time):
    return time.strftime("%Y-%m-%d %H:00")


@pytest.fixture(scope="module")
def month():
    """The month, sorted: per full hour the statuses of its Static telegrams, and every silence of the Mobile ones."""
    telegrams = record_telegrams(duration_minutes=DAYS * 24 * 60)
    mobile = [t for t in telegrams if t.startswith("Mobile")]
    first, last = time_of(telegrams[0]), time_of(telegrams[-1])
    per_hour = {}                                            # "2026-12-03 13:00" -> ["ERROR"], [], ["OK", "OK"] ...
    hour = first.replace(minute=0, second=0) + timedelta(hours=1)
    while hour <= last:
        per_hour[hour_of(hour)] = []
        hour += timedelta(hours=1)
    for t in telegrams:
        if t.startswith("Static"):
            per_hour[hour_of(time_of(t))].append(t.split("STATUS: ")[1])
    silences = {}                                            # night -> minutes without a Mobile telegram
    for before, after in zip(mobile, mobile[1:]):
        seconds = (time_of(after) - time_of(before)).total_seconds()
        if seconds > 66:
            night = time_of(after).strftime("%Y-%m-%d")
            silences[night] = silences.get(night, 0) + seconds / 60
    return {"telegrams": telegrams, "mobile": mobile, "per_hour": per_hour, "silences": silences}


def lost_hours(month):
    return [hour for hour, statuses in month["per_hour"].items() if not statuses]


def twice_hours(month):
    return [hour for hour, statuses in month["per_hour"].items() if len(statuses) > 1]


def at_13(month):
    return [statuses for hour, statuses in month["per_hour"].items() if hour.endswith("13:00")]


def test_the_table_of_the_month(month):
    """Always green: it prints the numbers (pytest -s)."""
    hours, lost, twice = len(month["per_hour"]), len(lost_hours(month)), len(twice_hours(month))
    days = at_13(month)
    nights = sorted(month["silences"].values())
    volumes = [volume_of(t) for t in month["mobile"]]
    steps = sorted({round(b - a, 1) for a, b in zip(volumes, volumes[1:])})
    minutes = (time_of(month["mobile"][-1]) - time_of(month["mobile"][0])).total_seconds() / 60
    print()
    print(f"Full hours recorded:            {hours}")
    print(f"  without a Static telegram:    {lost} ({lost / hours:.1%})")
    print(f"  with the same one twice:      {twice} ({twice / hours:.1%})")
    print(f"13:00 on {len(days)} days:               ERROR on {days.count(['ERROR'])}, "
          f"OK twice on {days.count(['OK', 'OK'])}")
    print(f"Nights without Mobile telegrams: {len(nights)}, silent {nights[0]:.1f} to {nights[-1]:.1f} minutes")
    print(f"Volume added per telegram:      {steps} dm3")
    print(f"Volume per minute, whole month: {(volumes[-1] - volumes[0]) / minutes:.3f} dm3")


def test_no_static_telegram_is_lost(month):
    lost = lost_hours(month)
    share = len(lost) / len(month["per_hour"])
    assert share == 0, f"{len(lost)} of {len(month['per_hour'])} hours had no Static telegram"


def test_how_often_a_static_telegram_is_lost(month):
    share = len(lost_hours(month)) / len(month["per_hour"])
    assert 0.14 <= share <= 0.26                             # about 1 hour in 5


def test_no_static_telegram_twice(month):
    twice = twice_hours(month)
    share = len(twice) / len(month["per_hour"])
    assert share == 0, f"{len(twice)} of {len(month['per_hour'])} hours had the same Static telegram twice"


def test_how_often_a_static_telegram_comes_twice(month):
    share = len(twice_hours(month)) / len(month["per_hour"])
    assert 0.05 <= share <= 0.15                             # about 1 hour in 10


def test_how_often_13_00_says_error(month):
    days = at_13(month)
    share = days.count(["ERROR"]) / len(days)
    assert 0.7 <= share <= 1                                 # most days (on the others: OK, twice; see the table)


def test_how_long_the_nights_are_silent(month):
    nights = month["silences"].values()
    assert len(nights) >= DAYS - 1                           # every night
    assert all(5 <= minutes <= 14 for minutes in nights)     # 5 to 14 minutes without a Mobile telegram
