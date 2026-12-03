"""Example 7 · A short test hides problems.

    pytest solutions/l06_water_meter/test_07_short_tests.py

Example 2 again, for 1 hour, 10 hours, 25 hours and 3 days. New: @pytest.mark.parametrize runs one test with several
values (lesson 8 explains it; here it is "type it like this").

The recording starts at the moment the test runs (look at the times in the telegrams), so what a short test can see
depends on the time of day. Run this file in the morning and again in the afternoon, and compare which are red.
"""

import pytest

from water_meter import record_telegrams


@pytest.mark.parametrize("minutes", [60, 600, 1500, 3 * 1440])
def test_the_status_is_always_ok(minutes):
    telegrams = record_telegrams(duration_minutes=minutes)
    not_ok = [t for t in telegrams if t.startswith("Static") and not t.endswith("STATUS: OK")]
    assert not_ok == []
