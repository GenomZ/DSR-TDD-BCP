"""The calculator of step 13.2. Nothing to do here."""


class Calculator:
    """A simple calculator class."""

    def divide(self, a, b):
        """Return the division of a by b.

        Raises:
            ValueError: If b is zero.
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
