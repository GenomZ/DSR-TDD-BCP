"""The calculator of step 13.3. Nothing to do here."""


class Calculator:
    """A simple calculator class."""

    def divide_or_zero(self, a, b):
        """Return the division of a by b, or 0 when b is zero."""
        result = 0
        if b != 0:
            result = a / b
        return result
