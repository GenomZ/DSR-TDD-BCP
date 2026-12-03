"""Pictures of the water meter's evidence, for Allure reports (lesson 12).

Each chart takes the telegrams of a recording (the list of text that record_telegrams gives back) and returns a
matplotlib Figure. png(figure) turns a figure into the bytes that allure.attach wants:

    from evidence_12 import png, per_hour_chart

    telegrams = record_telegrams(duration_minutes=1500)
    allure.attach(png(per_hour_chart(telegrams)), name="Static telegrams per hour",
                  attachment_type=allure.attachment_type.PNG)

| Chart | Shows | Next to the requirement |
|---|---|---|
| status_chart | the status of every Static telegram | R2 |
| per_hour_chart | how many Static telegrams arrived in each full hour | R1 |
| gaps_chart | the seconds from each Mobile telegram to the next | R3 |
| volume_chart | the water the pump gave (10 dm3 a minute) minus the water the meter counted | R4, R5 |

The charts draw what is in the telegrams, nothing more: what it means is the detective's job. They use Figure() and
not pyplot: no window opens, and nothing is left over between tests.
"""

from __future__ import annotations

import io
from datetime import datetime, timedelta

from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
from matplotlib.figure import Figure

INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"     # text, quiet text, grid, axis lines
SERIES = "#257de0"                                                       # the data
GOOD, CRITICAL = "#0aac23", "#dc3c3d"                                    # as the requirement wants / not as it wants
FORMAT = "%Y-%m-%d %H:%M:%S"


def png(figure: Figure) -> bytes:
    """The figure as a PNG picture, for allure.attach."""
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=100)
    return buffer.getvalue()


# ------------------------------------------------------------------------------------------------- reading telegrams
def _time(telegram: str) -> datetime:
    return datetime.strptime(telegram.split(" at ")[1][:19], FORMAT)


def _mobile(telegrams: list[str]) -> list[tuple[datetime, float]]:
    return [(_time(t), float(t.split("Volume: ")[1])) for t in telegrams if t.startswith("Mobile")]


def _static(telegrams: list[str]) -> list[tuple[datetime, str]]:
    return [(_time(t), t.split("STATUS: ")[1]) for t in telegrams if t.startswith("Static")]


# ------------------------------------------------------------------------------------------------- drawing
def _chart(title: str, requirement: str, height: float = 3.4):
    """A white figure with one plot: a title, the requirement below it, quiet axes, a hairline grid, a time axis."""
    figure = Figure(figsize=(8, height), dpi=100, layout="constrained", facecolor="white")
    ax = figure.subplots()
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=20)
    ax.text(0, 1.03, requirement, transform=ax.transAxes, fontsize=9, color=INK_2, va="bottom")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=8, length=0)
    ax.grid(color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    locator = AutoDateLocator(minticks=4, maxticks=10)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(ConciseDateFormatter(locator))
    return figure, ax


def _legend(figure) -> None:
    """The legend below the plot, where it never covers the data. Only what is drawn is in it."""
    figure.legend(loc="outside lower center", fontsize=8, frameon=False, labelcolor=INK_2, ncols=4)


def _empty(figure, ax, what: str) -> Figure:
    ax.text(0.5, 0.5, f"no {what} in this recording", transform=ax.transAxes, ha="center", fontsize=10, color=INK_2)
    return figure


# ------------------------------------------------------------------------------------------------- the charts
def status_chart(telegrams: list[str]) -> Figure:
    """R2: every Static telegram on one line, OK on top, anything else below with its time."""
    figure, ax = _chart("Status of every Static telegram", "R2: the status says OK the whole time")
    points = _static(telegrams)
    if not points:
        return _empty(figure, ax, "Static telegram")
    ok = [time for time, status in points if status == "OK"]
    wrong = [(time, status) for time, status in points if status != "OK"]
    if ok:
        ax.scatter(ok, [1] * len(ok), s=64, color=GOOD, edgecolors="white", linewidths=2, label="OK", zorder=3)
    if wrong:
        ax.scatter([t for t, _ in wrong], [0] * len(wrong), s=90, marker="X", color=CRITICAL, edgecolors="white",
                   linewidths=1, label="not OK", zorder=3)
    for time, status in wrong[:3]:
        ax.annotate(f"{time:%H:%M} {status}", (time, 0), xytext=(8, 6), textcoords="offset points", fontsize=9,
                    color=INK)
    ax.set_yticks([0, 1], ["not OK", "OK"])
    ax.set_ylim(-0.7, 1.9)
    ax.grid(axis="y", visible=False)
    _legend(figure)
    return figure


def per_hour_chart(telegrams: list[str]) -> Figure:
    """R1: how many Static telegrams arrived in each full hour of the recording. The requirement is exactly one."""
    figure, ax = _chart("Static telegrams per hour", "R1: exactly one Static telegram every hour")
    if not telegrams:
        return _empty(figure, ax, "telegram")
    first, last = _time(telegrams[0]), _time(telegrams[-1])
    hours = []
    hour = first.replace(minute=0, second=0) + timedelta(hours=1)
    while hour <= last:
        hours.append(hour)
        hour += timedelta(hours=1)
    arrived = [time.replace(minute=0, second=0) for time, status in _static(telegrams)]
    counts = [arrived.count(hour) for hour in hours]
    width = timedelta(minutes=36)                                     # 60% of an hour
    one = [h for h, n in zip(hours, counts) if n == 1]
    more = [(h, n) for h, n in zip(hours, counts) if n > 1]
    none = [h for h, n in zip(hours, counts) if n == 0]
    if one:
        ax.bar(one, [1] * len(one), width=width, color=SERIES, label="one")
    if more:
        ax.bar([h for h, _ in more], [n for _, n in more], width=width, color=CRITICAL, label="more than one")
    if none:
        ax.scatter(none, [0] * len(none), s=64, marker="x", color=CRITICAL, linewidths=2, label="none", zorder=3,
                   clip_on=False)
    ax.axhline(1, color=INK_2, linewidth=1)
    top = max([2, *counts])
    ax.set_yticks(range(top + 1))
    ax.set_ylim(0, top + 0.6)
    ax.grid(axis="x", visible=False)
    _legend(figure)
    return figure


def gaps_chart(telegrams: list[str]) -> Figure:
    """R3: the seconds from each Mobile telegram to the next one. Allowed: 54 to 66.

    The axis stops at 130 seconds, so that the allowed band stays visible. A longer gap is drawn as a triangle at
    the top, and its label gives the real number.
    """
    figure, ax = _chart("Seconds from one Mobile telegram to the next",
                        "R3: a Mobile telegram every minute, 10% tolerance: 54 to 66 seconds")
    times = [time for time, volume in _mobile(telegrams)]
    if len(times) < 2:
        return _empty(figure, ax, "two Mobile telegrams")
    top = 130
    pairs = [(a, (b - a).total_seconds()) for a, b in zip(times, times[1:])]
    ax.axhspan(54, 66, color=GOOD, alpha=0.15, linewidth=0, label="allowed: 54 to 66")
    ax.plot([t for t, _ in pairs], [min(s, top - 6) for _, s in pairs], color=SERIES, linewidth=1,
            label="seconds to the next")
    wrong = [(time, seconds) for time, seconds in pairs if not 54 <= seconds <= 66]
    inside = [(time, seconds) for time, seconds in wrong if seconds < top - 6]
    above = [(time, top - 6) for time, seconds in wrong if seconds >= top - 6]
    for points, marker, label in ((inside, "o", "outside"), (above, "^", "outside, off the scale")):
        if points:
            ax.scatter([t for t, _ in points], [s for _, s in points], s=80, marker=marker, color=CRITICAL,
                       edgecolors="white", linewidths=2, label=label, zorder=3, clip_on=False)
    groups: list[list[tuple[datetime, float]]] = []                  # gaps less than an hour apart share a label
    for time, seconds in wrong:
        if groups and time - groups[-1][-1][0] < timedelta(hours=1):
            groups[-1].append((time, seconds))
        else:
            groups.append([(time, seconds)])
    long = times[-1] - times[0] > timedelta(days=2)                  # labels of many nights would cover each other
    for group in groups[:1] if long else groups[:3]:
        time, seconds = group[0]
        ax.annotate(", ".join(f"{t:%H:%M}: {s:.0f} s" for t, s in group[:3]), (time, min(seconds, top - 6)),
                    xytext=(10, 0), textcoords="offset points", ha="left", va="center", fontsize=9, color=INK)
    ax.set_ylim(0, top)
    ax.set_yticks(range(0, top, 30))
    ax.set_ylabel("seconds", fontsize=8, color=INK_2)
    _legend(figure)
    return figure


def volume_chart(telegrams: list[str]) -> Figure:
    """R4, R5: the water the pump gave (10 dm3 every minute since the recording started) minus the water the meter
    counted. A meter that counts every dm3 stays near 0."""
    figure, ax = _chart("Water the pump gave minus water the meter counted",
                        "R5: the pump gives exactly 10 dm³ per minute. A meter that counts it all stays near 0")
    points = _mobile(telegrams)
    if not points:
        return _empty(figure, ax, "Mobile telegram")
    start = points[0][0] - timedelta(minutes=1)                       # the first telegram holds one minute of water
    times = [time for time, volume in points]
    difference = [10 * (time - start).total_seconds() / 60 - volume for time, volume in points]
    ax.axhline(0, color=INK_2, linewidth=1)
    ax.plot(times, difference, color=SERIES, linewidth=2)
    ax.scatter(times[-1:], difference[-1:], s=64, color=SERIES, edgecolors="white", linewidths=2, zorder=3)
    ax.annotate(f"{difference[-1]:.0f} dm³", (times[-1], difference[-1]), xytext=(-8, 8), textcoords="offset points",
                ha="right", fontsize=9, color=INK)
    low, high = min([-20, *difference]), max([20, *difference])
    ax.set_ylim(low * 1.15, high * 1.15)
    ax.set_ylabel("dm³", fontsize=8, color=INK_2)
    return figure
