"""Sample Python application for testing embeddings."""


def hello_world():
    """Print hello world message."""
    print("Hello, World!")


def calculate_sum(a, b):
    """
    Calculate sum of two numbers.

    Args:
        a: First number
        b: Second number

    Returns:
        Sum of a and b
    """
    return a + b


class Calculator:
    """A simple calculator class."""

    def __init__(self):
        """Initialize calculator."""
        self.history = []

    def add(self, a, b):
        """Add two numbers."""
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result

    def subtract(self, a, b):
        """Subtract b from a."""
        result = a - b
        self.history.append(f"{a} - {b} = {result}")
        return result

    def get_history(self):
        """Get calculation history."""
        return self.history


if __name__ == "__main__":
    hello_world()
    print(f"2 + 3 = {calculate_sum(2, 3)}")

    calc = Calculator()
    calc.add(5, 3)
    calc.subtract(10, 4)
    print(calc.get_history())
