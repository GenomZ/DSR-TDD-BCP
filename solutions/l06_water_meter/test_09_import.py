"""Example 9 · Importing the meter must not run it.

    pytest solutions/l06_water_meter/test_09_import.py

`import water_meter` should only make record_telegrams available. Does it do more? The test starts a fresh Python,
imports the meter there, and catches what it prints.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent                                     # the folder of this test, and of water_meter.py


def test_importing_the_meter_prints_nothing():
    done = subprocess.run([sys.executable, "-c", "import water_meter"], cwd=HERE, capture_output=True, text=True)
    printed = done.stdout.splitlines()
    assert len(printed) == 0, f"import water_meter printed {len(printed)} lines, the first: {printed[0]}"
