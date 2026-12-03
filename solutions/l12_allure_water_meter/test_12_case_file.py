"""Lesson 12: the water meter's case file as an Allure report. The teacher's answer to notebook 12a; the solution of
notebook 12b runs it again and again.

    pytest solutions/l12_allure_water_meter/test_12_case_file.py --alluredir=allure-results --clean-alluredir

The tests of solutions/l06_water_meter/test_case_file.py, each with its requirement (feature), a title, a severity,
its steps, and its evidence attached: a chart of evidence_12, or the text it found. One recording per run, of one day
(25 hours): every run is another day, so the history of notebook 12b shows which findings come back every day and
which only on some days.
"""

import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import allure
import pytest

import water_meter
from evidence_12 import gaps_chart, per_hour_chart, png, status_chart, volume_chart
from water_meter import record_telegrams

METER = Path(water_meter.__file__).parent                         # the folder of water_meter.py
DAY = 25 * 60                                                      # minutes: every hour of the day at least once
PNG = allure.attachment_type.PNG
CRITICAL, NORMAL = allure.severity_level.CRITICAL, allure.severity_level.NORMAL


def time_of(telegram):
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def volume_of(telegram):
    return float(telegram.split("Volume: ")[1])


@pytest.fixture(scope="module")
def day():
    """One day of telegrams, shared by the tests (Allure shows it under Set up)."""
    return record_telegrams(duration_minutes=DAY)


def evidence(figure, name):
    allure.attach(png(figure), name=name, attachment_type=PNG)


def found(wrong, name="What the test found"):
    """The list of what is wrong, as text next to the test: readable without the E line of pytest."""
    allure.attach("\n".join(map(str, wrong)) or "nothing", name=name, attachment_type=allure.attachment_type.TEXT)


@allure.feature("R2: the status says OK")
@allure.title("The status says OK the whole day")
@allure.severity(CRITICAL)
def test_r2_the_status_is_always_ok(day):
    with allure.step("Draw the status of every Static telegram"):
        evidence(status_chart(day), "Status of every Static telegram")
    with allure.step("Keep the Static telegrams that are not OK"):
        not_ok = [t for t in day if t.startswith("Static") and not t.endswith("STATUS: OK")]
        found(not_ok)
    assert not_ok == []


@allure.feature("R1: one Static telegram every hour")
@allure.title("A Static telegram in every hour")
@allure.severity(CRITICAL)
def test_r1_a_static_telegram_in_every_hour(day):
    with allure.step("Draw the Static telegrams of each hour"):
        evidence(per_hour_chart(day), "Static telegrams per hour")
    with allure.step("List the full hours without a Static telegram"):
        arrived = {time_of(t).strftime("%Y-%m-%d %H:00") for t in day if t.startswith("Static")}
        hour = time_of(day[0]).replace(minute=0, second=0) + timedelta(hours=1)
        missing = []
        while hour <= time_of(day[-1]):
            if hour.strftime("%Y-%m-%d %H:00") not in arrived:
                missing.append(hour.strftime("%Y-%m-%d %H:00"))
            hour += timedelta(hours=1)
        found(missing)
    assert missing == []


@allure.feature("R1: one Static telegram every hour")
@allure.title("Never the same Static telegram twice")
@allure.severity(NORMAL)
def test_r1_never_the_same_static_telegram_twice(day):
    with allure.step("Draw the Static telegrams of each hour"):
        evidence(per_hour_chart(day), "Static telegrams per hour")
    with allure.step("Keep the Static telegrams that arrived more than once"):
        static = [t for t in day if t.startswith("Static")]
        twice = sorted({t for t in static if static.count(t) > 1})
        found(twice)
    assert twice == []


@allure.feature("R3: a Mobile telegram every minute")
@allure.title("Mobile telegrams 54 to 66 seconds apart")
@allure.severity(CRITICAL)
def test_r3_mobile_telegrams_54_to_66_seconds_apart(day):
    with allure.step("Draw the seconds from one Mobile telegram to the next"):
        evidence(gaps_chart(day), "Seconds between Mobile telegrams")
    with allure.step("Keep the gaps outside 54 to 66 seconds"):
        times = [time_of(t) for t in day if t.startswith("Mobile")]
        wrong = [f"{a} +{(b - a).total_seconds():.0f} s" for a, b in zip(times, times[1:])
                 if not 54 <= (b - a).total_seconds() <= 66]
        found(wrong)
    assert wrong == []


@allure.feature("R3: a Mobile telegram every minute")
@allure.title("One Mobile telegram for every minute recorded")
@allure.severity(NORMAL)
def test_r3_one_mobile_telegram_for_every_minute_recorded(day):
    with allure.step("Count the Mobile telegrams"):
        mobile = [t for t in day if t.startswith("Mobile")]
        found([f"{len(mobile)} Mobile telegrams for {DAY} minutes recorded"], "The count")
    assert len(mobile) == DAY


@allure.feature("R4, R5: the volume")
@allure.title("The volume starts from zero")
@allure.severity(NORMAL)
def test_r4_the_volume_starts_from_zero(day):
    with allure.step("Read the volume of the first Mobile telegram"):
        first = next(t for t in day if t.startswith("Mobile"))
        found([first], "The first Mobile telegram")
    assert 0 <= volume_of(first) <= 10


@allure.feature("R4, R5: the volume")
@allure.title("10 dm³ with every telegram")
@allure.severity(CRITICAL)
def test_r5_10_dm3_with_every_telegram(day):
    with allure.step("Draw the water the pump gave minus the water the meter counted"):
        evidence(volume_chart(day), "Pump minus meter")
    with allure.step("List how much the volume grows from one telegram to the next"):
        volumes = [volume_of(t) for t in day if t.startswith("Mobile")]
        grows = sorted({round(b - a, 1) for a, b in zip(volumes, volumes[1:])})
        found(grows, "The volume grows by (dm³)")
    assert grows == [10.0]


@allure.feature("R4, R5: the volume")
@allure.title("The volume keeps counting when no telegram arrives")
@allure.severity(NORMAL)
def test_r5_the_volume_keeps_counting_when_no_telegram_arrives(day):
    with allure.step("Draw the water the pump gave minus the water the meter counted"):
        evidence(volume_chart(day), "Pump minus meter")
    with allure.step("Keep the silences after which less than 90% of the water was counted"):
        mobile = [t for t in day if t.startswith("Mobile")]
        wrong = []
        for a, b in zip(mobile, mobile[1:]):
            minutes = (time_of(b) - time_of(a)).total_seconds() / 60
            grown = volume_of(b) - volume_of(a)
            if minutes > 1.1 and grown < 9 * minutes:
                wrong.append(f"{time_of(a)}: {minutes:.1f} minutes of silence, the volume grew {grown:.1f} dm3")
        found(wrong)
    assert wrong == []


@allure.feature("The meter's software")
@allure.title("Importing the meter prints nothing")
@allure.severity(NORMAL)
def test_importing_the_meter_prints_nothing():
    with allure.step("Import water_meter in a fresh Python"):
        done = subprocess.run([sys.executable, "-c", "import water_meter"], cwd=METER, capture_output=True, text=True)
        printed = done.stdout.splitlines()
        found([f"{len(printed)} lines printed", *printed[:5]], "What the import printed (the first lines)")
    assert len(printed) == 0
