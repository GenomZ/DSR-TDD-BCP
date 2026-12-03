"""Example 6 · R4 and R5: the volume. From zero, and 10 dm³ for every minute.

    pytest solutions/l06_water_meter/test_06_volume.py

Three tests: one stays green (a requirement that holds is a result too), two are red.
"""

from datetime import datetime

from water_meter import record_telegrams


def time_of(telegram):
    """'Mobile telegram at 2026-12-03 07:42:09 Volume: 19.8' -> datetime(2026, 12, 3, 7, 42, 9)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    """'Mobile telegram at 2026-12-03 07:42:09 Volume: 19.8' -> 19.8"""
    return float(telegram.split("Volume: ")[1])


def test_the_volume_starts_from_zero():
    mobile = [t for t in record_telegrams(duration_minutes=60) if t.startswith("Mobile")]
    assert 0 <= volume_of(mobile[0]) <= 10           # at most one minute of water in the first telegram (R4)


def test_10_dm3_with_every_telegram():
    mobile = [t for t in record_telegrams(duration_minutes=60) if t.startswith("Mobile")]
    volumes = [volume_of(t) for t in mobile]
    steps = {round(after - before, 1) for before, after in zip(volumes, volumes[1:])}
    assert steps == {10.0}                           # one telegram a minute, 10 dm³ a minute (R5)


def test_the_volume_keeps_counting_when_no_telegram_arrives():
    """Telegrams may get lost on the way, the water does not: after a silence the volume must have grown by about
    10 dm³ for every minute of it."""
    mobile = [t for t in record_telegrams(duration_minutes=1500) if t.startswith("Mobile")]
    wrong = []
    for before, after in zip(mobile, mobile[1:]):
        minutes = (time_of(after) - time_of(before)).total_seconds() / 60
        grown = volume_of(after) - volume_of(before)
        if minutes > 1.1 and grown < 9 * minutes:                # a silence, and less than 90% of the water
            wrong.append(f"{time_of(before)}: {minutes:.1f} minutes of silence, the volume grew {grown:.1f} dm3")
    assert wrong == []
