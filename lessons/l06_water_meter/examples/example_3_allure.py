"""Example 3 · The tests of example 2 with Allure: a report anybody can read, with the evidence next to each test.

    pytest lessons/l06_water_meter/examples/example_3_allure.py --alluredir=allure-results --clean-alluredir
    npx allure generate allure-results --clean                  # the report: allure-report/index.html

Without --alluredir the Allure decorators do nothing: the file runs as plain pytest, green and red the same.
Lesson 10 installs Allure, lesson 11 explains its decorators, lesson 12 does this for your whole case file.

    @allure.feature, @allure.story    where the test sits in the report (the tab Behaviors): here, one requirement each
    @allure.title                     a name people can read. {minutes} puts in the value of a parameter
    @allure.severity                  how bad it is when this test is red
    @allure.description               a longer text: what the test checks, and why
    @allure.step                      on a function: every call is a step in the report, with its values
    with allure.step(...)             a step inside a test
    allure.attach(...)                evidence next to the test: the telegrams, what was found
"""

from datetime import datetime

import allure
import pytest

from water_meter import record_telegrams

TEXT = allure.attachment_type.TEXT
CRITICAL, NORMAL, MINOR = allure.severity_level.CRITICAL, allure.severity_level.NORMAL, allure.severity_level.MINOR


# ============================================================ the detective's tools, as steps of the report
@allure.step("Record {minutes} minutes of telegrams")  # {minutes}: the value the function was called with
def record(minutes):
    telegrams = record_telegrams(duration_minutes=minutes)
    allure.attach("\n".join(telegrams), name=f"All {len(telegrams)} telegrams", attachment_type=TEXT)
    return telegrams


def keep(telegrams, kind):
    with allure.step(f"Keep the {kind} telegrams"):  # @allure.step would show a text with quotes: 'Static'
        return [t for t in telegrams if t.startswith(kind)]


@allure.step("Read the volume of {telegram}")
def volume_of(telegram):
    return float(telegram.split("Volume: ")[1])


def time_of(telegram):  # no step: a test may call it a thousand times, and the report would show every call
    return datetime.strptime(telegram.split(" at ")[1][:19], "%Y-%m-%d %H:%M:%S")


def status_of(telegram):
    return telegram.split("STATUS: ")[1]


def found(wrong):
    """What a test found, as text next to it: readable in the report without pytest's E lines."""
    allure.attach("\n".join(wrong) or "nothing", name=f"What the test found: {len(wrong)}", attachment_type=TEXT)


# ============================================================ test the tools first, with parametrize
@allure.feature("The detective's tools")
@allure.title("status_of reads {status} from a Static telegram")
@allure.severity(MINOR)
@pytest.mark.parametrize(
    "telegram, status",
    [
        pytest.param("Static telegram at 2026-12-07 10:00:31 STATUS: OK", "OK", id="ok"),
        pytest.param("Static telegram at 2026-12-07 11:00:12 STATUS: BROKEN", "BROKEN", id="not ok"),
    ],
)
def test_status_of(telegram, status):
    assert status_of(telegram) == status


# ============================================================ a fixture: one recording, shared by the tests below
@pytest.fixture(scope="module")
def day():
    """25 hours of telegrams. In the report: under Set up of every test that uses it."""
    return record(25 * 60)


@allure.feature("R2: the status says OK")
@allure.story("One day of recording")
@allure.title("The status says OK the whole day")
@allure.severity(CRITICAL)
@allure.description("Every Static telegram of 25 hours of recording must say STATUS: OK. Each hour of the day once.")
def test_r2_the_status_is_always_ok(day):
    static = keep(day, "Static")
    with allure.step("List the Static telegrams that do not say OK"):
        not_ok = [t for t in static if status_of(t) != "OK"]
        found(not_ok)
    assert not_ok == []


@allure.feature("R4: the volume, counted from zero")
@allure.title("The first volume is at most one minute of water")
@allure.severity(NORMAL)
def test_r4_the_volume_is_counted_from_zero(day):
    first = volume_of(keep(day, "Mobile")[0])
    allure.dynamic.description(f"The first Mobile telegram says {first} dm³.")  # a text made while the test runs
    assert 0 <= first <= 11


# ============================================================ parametrize: the same requirement, different recordings
@allure.feature("R2: the status says OK")
@allure.story("Short and long recordings")
@allure.title("The status says OK in a recording of {minutes} minutes")
@allure.severity(CRITICAL)
@pytest.mark.parametrize("minutes", [60, 6 * 60, 25 * 60])
def test_r2_the_status_is_ok_in_a_recording_of(minutes):
    static = keep(record(minutes), "Static")
    with allure.step("List the Static telegrams that do not say OK"):
        not_ok = [t for t in static if status_of(t) != "OK"]
        found(not_ok)
    assert not_ok == []


# ============================================================ your turn: the report shows them as skipped, to do
@allure.feature("R1: one Static telegram every hour")
@allure.title("One Static telegram in every hour")
@allure.severity(CRITICAL)
@pytest.mark.skip(reason="your turn: example 2 has a start")
def test_r1_one_static_telegram_every_hour(day): ...


@allure.feature("R3: a Mobile telegram every minute")
@allure.title("Mobile telegrams 54 to 66 seconds apart")
@allure.severity(CRITICAL)
@pytest.mark.skip(reason="your turn: example 2 has a start")
def test_r3_mobile_telegrams_54_to_66_seconds_apart(day): ...


@allure.feature("R5: 10 dm³ per minute")
@allure.title("Exactly 10 dm³ per minute")
@allure.severity(CRITICAL)
@pytest.mark.skip(reason="your turn: example 2 has a start")
def test_r5_10_dm3_per_minute(day): ...
