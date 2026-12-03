"""The complete case file of the water meter: every clue the class knows about, in one file. The teacher's answer.

    pytest solutions/l06_water_meter/test_case_file.py
    python check.py solutions/l06_water_meter/test_case_file.py     (what the check of lesson 6 makes of it)

Red tests are findings. Green tests are requirements that hold, or the measured size of a problem. All tests share
one recording of a week: a week turns the rare problems into certain ones (example 8 has the numbers), so this file
is red in the same places on every run. Verdict and whose fault: README.md, "The answers".
"""

import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from water_meter import record_telegrams

HERE = Path(__file__).parent
WEEK = 7 * 24 * 60                                                 # minutes


# ------------------------------------------------------------------------------------------------- reading telegrams
def time_of(telegram):
    """'Mobile telegram at 2026-12-03 07:42:09 Volume: 19.8' -> datetime(2026, 12, 3, 7, 42, 9)"""
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    """'Mobile telegram at 2026-12-03 07:42:09 Volume: 19.8' -> 19.8"""
    return float(telegram.split("Volume: ")[1])


def hour_of(time):
    return time.strftime("%Y-%m-%d %H:00")


@pytest.fixture(scope="module")
def week():
    """One recording of a week, shared by every test below: the telegrams, the Mobile ones, the Static ones."""
    telegrams = record_telegrams(duration_minutes=WEEK)
    return {
        "all": telegrams,
        "mobile": [t for t in telegrams if t.startswith("Mobile")],
        "static": [t for t in telegrams if t.startswith("Static")],
    }


def full_hours(week):
    """Every full hour of the recording: the meter owes one Static telegram for each."""
    first, last = time_of(week["all"][0]), time_of(week["all"][-1])
    hour = first.replace(minute=0, second=0) + timedelta(hours=1)
    hours = []
    while hour <= last:
        hours.append(hour_of(hour))
        hour += timedelta(hours=1)
    return hours


# ------------------------------------------------------------------------------------------------- R2
def test_r2_the_status_is_always_ok(week):
    not_ok = [t for t in week["static"] if not t.endswith("STATUS: OK")]
    assert not_ok == []


# ------------------------------------------------------------------------------------------------- R1
def test_r1_a_static_telegram_in_every_hour(week):
    arrived = {hour_of(time_of(t)) for t in week["static"]}
    missing = [hour for hour in full_hours(week) if hour not in arrived]
    assert missing == []


def test_r1_never_the_same_static_telegram_twice(week):
    twice = sorted({t for t in week["static"] if week["static"].count(t) > 1})
    assert twice == []


# ------------------------------------------------------------------------------------------------- R3
def test_r3_mobile_telegrams_54_to_66_seconds_apart(week):
    times = [time_of(t) for t in week["mobile"]]
    wrong = [f"{a} +{(b - a).total_seconds():.0f} s" for a, b in zip(times, times[1:])
             if not 54 <= (b - a).total_seconds() <= 66]
    assert wrong == []


def test_r3_one_mobile_telegram_for_every_minute_recorded(week):
    assert len(week["mobile"]) == WEEK


# ------------------------------------------------------------------------------------------------- R4, R5
def test_r4_the_volume_starts_from_zero(week):
    assert 0 <= volume_of(week["mobile"][0]) <= 10


def test_r5_10_dm3_with_every_telegram(week):
    volumes = [volume_of(t) for t in week["mobile"]]
    steps = {round(b - a, 1) for a, b in zip(volumes, volumes[1:])}
    assert steps == {10.0}


def test_r5_the_volume_keeps_counting_when_no_telegram_arrives(week):
    wrong = []
    for a, b in zip(week["mobile"], week["mobile"][1:]):
        minutes = (time_of(b) - time_of(a)).total_seconds() / 60
        grown = volume_of(b) - volume_of(a)
        if minutes > 1.1 and grown < 9 * minutes:
            wrong.append(f"{time_of(a)}: {minutes:.1f} minutes of silence, the volume grew {grown:.1f} dm3")
    assert wrong == []


# ------------------------------------------------------------------------------------------------- the meter's file
def test_importing_the_meter_prints_nothing():
    done = subprocess.run([sys.executable, "-c", "import water_meter"], cwd=HERE, capture_output=True, text=True)
    printed = done.stdout.splitlines()
    assert len(printed) == 0, f"import water_meter printed {len(printed)} lines, the first: {printed[0]}"


# ------------------------------------------------------------------------------------------------- how big
def test_how_often_a_static_telegram_is_lost(week):
    arrived = {hour_of(time_of(t)) for t in week["static"]}
    hours = full_hours(week)
    share = sum(hour not in arrived for hour in hours) / len(hours)
    assert 0.1 <= share <= 0.3                                     # about 1 hour in 5


def test_how_often_a_static_telegram_comes_twice(week):
    twice = {t for t in week["static"] if week["static"].count(t) > 1}
    share = len(twice) / len(full_hours(week))
    assert 0.03 <= share <= 0.2                                    # about 1 hour in 10
