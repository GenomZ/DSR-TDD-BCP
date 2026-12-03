"""Step 13.4: show that every condition matters (MC/DC)."""

from warning_13_4 import gear_warning


def rows():
    return [
        # gear_up  low    slow   warning?
        (True,  True,  False, True),
        (True,  False, False, False),
        (False, True,  False, False),
        (True,  False, False, False),     # YOUR CODE: change this row
    ]


def test_the_warning_is_right_in_every_row():
    for gear_up, low, slow, warning in rows():
        assert gear_warning(gear_up, low, slow) == warning


def matters(column):                      # given: are there two rows that differ in this column only ...
    for one in rows():
        for two in rows():
            different = [i for i in range(3) if one[i] != two[i]]
            if different == [column] and one[3] != two[3]:    # ... and have different warnings?
                return True
    return False


def test_gear_up_matters():
    assert matters(0)


def test_low_matters():
    assert matters(1)


def test_slow_matters():
    assert matters(2)
