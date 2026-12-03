"""Example 3 · R1: a Static telegram in every hour.

    pytest solutions/l06_water_meter/test_03_static_every_hour.py

New: the time of a telegram as a datetime, so that hours can be listed and compared.
"""

from datetime import datetime, timedelta

from water_meter import record_telegrams


def time_of(telegram):
    """'Static telegram at 2026-12-03 08:00:11 STATUS: OK' -> datetime(2026, 12, 3, 8, 0, 11)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def full_hours(first, last):
    """Every full hour from first to last: 07:41 and 10:15 give 08:00, 09:00 and 10:00."""
    hour = first.replace(minute=0, second=0) + timedelta(hours=1)
    hours = []
    while hour <= last:
        hours.append(hour.strftime("%Y-%m-%d %H:00"))
        hour += timedelta(hours=1)
    return hours


def test_a_static_telegram_in_every_hour():
    telegrams = record_telegrams(duration_minutes=1500)
    first, last = time_of(telegrams[0]), time_of(telegrams[-1])
    hours_with_static = [time_of(t).strftime("%Y-%m-%d %H:00") for t in telegrams if t.startswith("Static")]
    missing = [hour for hour in full_hours(first, last) if hour not in hours_with_static]
    assert missing == []
