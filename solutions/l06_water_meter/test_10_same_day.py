"""Example 10 · The same day on every laptop: give the meter a fixed clock and fixed dice.

    pytest solutions/l06_water_meter/test_10_same_day.py

Why does every student see other evidence, and why is a test red now and green a minute later? The meter takes its
start from datetime.now() and rolls random numbers without a seed. A test can replace both for a moment, without
changing water_meter.py: monkeypatch (a pytest fixture, lesson 4) swaps the meter's clock for one that always says
Monday 9:00, and random.seed(1) makes the dice roll the same way every time. Then a test can name the exact evidence,
and the whole room sees the same thing.

These tests pin down the evidence of one day. They stay green while the meter behaves the same; the requirement tests
(examples 2 to 6) are the ones that say it is wrong.
"""

import random
from datetime import datetime

import pytest

import water_meter


class Monday9(datetime):
    """A clock that always says Monday 7 December 2026, 9:00."""

    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 7, 9, 0, 0)


@pytest.fixture
def monday(monkeypatch):
    """Monday 9:00 to Tuesday 10:00, the same every run."""
    monkeypatch.setattr(water_meter, "datetime", Monday9)          # the meter's clock, only during this test
    random.seed(1)                                                 # the meter's dice
    return water_meter.record_telegrams(duration_minutes=1500)


def test_the_same_day_every_run(monday):
    random.seed(1)
    assert water_meter.record_telegrams(duration_minutes=1500) == monday


def test_monday_13_00_says_error(monday):
    not_ok = [t for t in monday if t.startswith("Static") and not t.endswith("STATUS: OK")]
    assert not_ok == ["Static telegram at 2026-12-07 13:00:04 STATUS: ERROR"]


def test_monday_two_static_telegrams_came_twice(monday):
    static = [t for t in monday if t.startswith("Static")]
    assert sorted({t for t in static if static.count(t) > 1}) == [
        "Static telegram at 2026-12-07 14:00:12 STATUS: OK",
        "Static telegram at 2026-12-08 05:00:10 STATUS: OK",
    ]


def test_monday_three_hours_without_a_static_telegram(monday):
    hours = [t[19:32] for t in monday if t.startswith("Static")]       # "2026-12-07 13"
    every_hour = [f"2026-12-07 {h:02d}" for h in range(10, 24)] + [f"2026-12-08 {h:02d}" for h in range(0, 11)]
    assert [h for h in every_hour if h not in hours] == ["2026-12-07 16", "2026-12-07 19", "2026-12-08 09"]


def test_monday_night_the_gateway_is_silent_twice(monday):
    times = [datetime.strptime(t[19:38], "%Y-%m-%d %H:%M:%S") for t in monday if t.startswith("Mobile")]
    silences = [f"{a} +{(b - a).total_seconds():.0f} s" for a, b in zip(times, times[1:])
                if (b - a).total_seconds() > 66]
    assert silences == ["2026-12-07 23:59:21 +552 s", "2026-12-08 00:09:39 +118 s"]
