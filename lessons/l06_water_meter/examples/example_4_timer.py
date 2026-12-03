"""Example 4 · A timer decorator on a simple sleep function: every call prints how long it took.

    python lessons/l06_water_meter/examples/example_4_timer.py
"""

import functools
import time


def timer(function):
    """Wrap function in a stopwatch. The result comes back unchanged."""

    @functools.wraps(function)  # the new function keeps the name and the docstring of the old one
    def wrapper(*args, **kwargs):  # whatever the old function takes, pass it on
        start = time.perf_counter()
        result = function(*args, **kwargs)
        seconds = time.perf_counter() - start
        print(f"{function.__name__} took {seconds:.3f} s")
        return result

    return wrapper

@timer
def sleepy_time(seconds):
    time.sleep(seconds)
    return f"slept {seconds} s"


@timer  # the same as: nap = timer(nap)
def nap(seconds):
    """Sleep for some seconds, then say so."""
    time.sleep(seconds)
    return f"slept {seconds} s"


if __name__ == "__main__":
    # nap(0.1)  # nap took 0.1 s, a few ms more: sleep never wakes up early, often a bit late
    # nap(0.5)  # nap took 0.5 s
    # nap(seconds=1)  # keyword arguments pass through too: nap took 1.0 s

    # print(nap(0.2))  # the result comes back unchanged: nap took 0.2 s, then: slept 0.2 s

    # print(nap.__name__)  # nap, thanks to functools.wraps (without it: wrapper)
    # print(nap.__doc__)  # Sleep for some seconds, then say so.

    sleepy_time(1)

    nap(1)
