"""Example 1 · Look at the evidence before you test it.

    python solutions/l06_water_meter/look_01.py

Records one hour, prints it, and counts. Look at EVERYTHING that comes out, not only the last line.
Teacher's notes: README.md, example 1.
"""

from water_meter import record_telegrams

telegrams = record_telegrams(duration_minutes=60)
for telegram in telegrams:
    print(telegram)

mobile = [t for t in telegrams if t.startswith("Mobile")]
static = [t for t in telegrams if t.startswith("Static")]
print(f"Asked for 60 minutes. Telegrams: {len(telegrams)}, Mobile: {len(mobile)}, Static: {len(static)}")
