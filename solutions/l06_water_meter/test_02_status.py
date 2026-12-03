"""Example 2 · R2: the status says OK the whole time.

    pytest solutions/l06_water_meter/test_02_status.py

The pattern of every test of this case: record, keep what is wrong, the list must be empty. When it is red, pytest
prints the list: all the clues at once.
"""

from water_meter import record_telegrams


def test_the_status_is_always_ok():
    telegrams = record_telegrams(duration_minutes=1500)          # 25 hours: every hour of the day at least once
    not_ok = [t for t in telegrams if t.startswith("Static") and not t.endswith("STATUS: OK")]
    assert not_ok == []
