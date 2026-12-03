"""Example 4 · R1 says ONE Static telegram an hour. Did any arrive twice?

    pytest solutions/l06_water_meter/test_04_static_twice.py

New: list.count(). Look at the red list: the same telegram, to the very second. Can a meter send one second twice?
"""

from water_meter import record_telegrams


def test_no_static_telegram_twice():
    telegrams = record_telegrams(duration_minutes=1500)
    static = [t for t in telegrams if t.startswith("Static")]
    twice = sorted({t for t in static if static.count(t) > 1})
    assert twice == []
