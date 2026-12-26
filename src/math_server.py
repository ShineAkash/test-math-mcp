"""
Math MCP Server — built with the official MCP Python SDK
Run with: uv run main.py
"""

import math
import statistics as stats_module
import json
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    name="math-mcp",
    instructions="A Math MCP server providing arithmetic, algebra, trigonometry, number theory, and statistics tools.",
)


# ── Basic Arithmetic ────────────────────────────────────────────────────────

@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b. Raises an error if b is zero."""
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return a / b


# ── Advanced Math ───────────────────────────────────────────────────────────

@mcp.tool()
def power(base: float, exponent: float) -> float:
    """Raise base to the given exponent (base ^ exponent)."""
    return math.pow(base, exponent)


@mcp.tool()
def sqrt(n: float) -> float:
    """Calculate the square root of a non-negative number."""
    if n < 0:
        raise ValueError("Cannot take the square root of a negative number.")
    return math.sqrt(n)


@mcp.tool()
def factorial(n: int) -> int:
    """Calculate the factorial of a non-negative integer (n!)."""
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers.")
    if n > 1000:
        raise ValueError("n is too large (maximum allowed: 1000).")
    return math.factorial(n)


@mcp.tool()
def log(n: float, base: float | None = None) -> float:
    """
    Calculate the logarithm of n.
    If base is omitted, returns the natural logarithm (base e).
    """
    if n <= 0:
        raise ValueError("Logarithm requires a positive number.")
    if base is None:
        return math.log(n)
    if base <= 0 or base == 1:
        raise ValueError("Logarithm base must be positive and not equal to 1.")
    return math.log(n, base)


@mcp.tool()
def absolute(n: float) -> float:
    """Return the absolute value of n."""
    return abs(n)


@mcp.tool()
def floor(n: float) -> int:
    """Return the largest integer less than or equal to n."""
    return math.floor(n)


@mcp.tool()
def ceil(n: float) -> int:
    """Return the smallest integer greater than or equal to n."""
    return math.ceil(n)


@mcp.tool()
def round_number(n: float, decimals: int = 2) -> float:
    """Round n to the given number of decimal places (default: 2)."""
    return round(n, decimals)


# ── Trigonometry ────────────────────────────────────────────────────────────

@mcp.tool()
def sin(degrees: float) -> float:
    """Calculate the sine of an angle given in degrees."""
    return math.sin(math.radians(degrees))


@mcp.tool()
def cos(degrees: float) -> float:
    """Calculate the cosine of an angle given in degrees."""
    return math.cos(math.radians(degrees))


@mcp.tool()
def tan(degrees: float) -> float:
    """Calculate the tangent of an angle given in degrees."""
    if degrees % 180 == 90:
        raise ValueError("tan is undefined at 90° + 180°k.")
    return math.tan(math.radians(degrees))


# ── Number Theory ───────────────────────────────────────────────────────────

@mcp.tool()
def gcd(a: int, b: int) -> int:
    """Calculate the Greatest Common Divisor (GCD) of two integers."""
    return math.gcd(a, b)


@mcp.tool()
def lcm(a: int, b: int) -> int:
    """Calculate the Least Common Multiple (LCM) of two integers."""
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // math.gcd(a, b)


@mcp.tool()
def is_prime(n: int) -> str:
    """Check whether a given integer is a prime number."""
    if n < 2:
        return f"{n} is not a prime number."
    if n < 4:
        return f"{n} is a prime number."
    if n % 2 == 0 or n % 3 == 0:
        return f"{n} is not a prime number."
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return f"{n} is not a prime number."
        i += 6
    return f"{n} is a prime number."


@mcp.tool()
def prime_factors(n: int) -> list[int]:
    """Return the prime factors of a positive integer."""
    if n < 1:
        raise ValueError("n must be a positive integer.")
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors


# ── Statistics ──────────────────────────────────────────────────────────────

@mcp.tool()
def statistics(numbers: list[float]) -> dict:
    """
    Calculate descriptive statistics for a list of numbers.
    Returns mean, median, mode, variance, standard deviation, min, max, and count.
    """
    if not numbers:
        raise ValueError("The list of numbers cannot be empty.")
    result = {
        "mean": stats_module.mean(numbers),
        "median": stats_module.median(numbers),
        "min": min(numbers),
        "max": max(numbers),
        "count": len(numbers),
        "sum": sum(numbers),
    }
    if len(numbers) > 1:
        result["variance"] = stats_module.variance(numbers)
        result["std_dev"] = stats_module.stdev(numbers)
    try:
        result["mode"] = stats_module.mode(numbers)
    except stats_module.StatisticsError:
        result["mode"] = None  # no unique mode
    return result


# ── Algebra ─────────────────────────────────────────────────────────────────

@mcp.tool()
def quadratic(a: float, b: float, c: float) -> str:
    """
    Solve the quadratic equation ax² + bx + c = 0.
    Returns real or complex roots.
    """
    if a == 0:
        if b == 0:
            return "Error: Not a valid equation (both a and b are 0)."
        return f"Linear equation solution: x = {-c / b}"
    discriminant = b ** 2 - 4 * a * c
    if discriminant > 0:
        x1 = (-b + math.sqrt(discriminant)) / (2 * a)
        x2 = (-b - math.sqrt(discriminant)) / (2 * a)
        return f"Two real roots: x1 = {x1:.6g}, x2 = {x2:.6g}"
    elif discriminant == 0:
        x = -b / (2 * a)
        return f"One repeated real root: x = {x:.6g}"
    else:
        real = -b / (2 * a)
        imag = math.sqrt(-discriminant) / (2 * a)
        return f"Two complex roots: x1 = {real:.6g}+{imag:.6g}i, x2 = {real:.6g}-{imag:.6g}i"


# ── Utility ──────────────────────────────────────────────────────────────────

@mcp.tool()
def percentage(part: float, whole: float) -> str:
    """Calculate what percentage 'part' is of 'whole'."""
    if whole == 0:
        raise ValueError("'whole' cannot be zero.")
    return f"{(part / whole) * 100:.4f}%"


@mcp.tool()
def fibonacci(n: int) -> list[int]:
    """Generate the first n Fibonacci numbers (max 100)."""
    if n <= 0:
        raise ValueError("n must be a positive integer.")
    if n > 100:
        raise ValueError("n is too large (maximum allowed: 100).")
    fib = [0, 1]
    for _ in range(2, n):
        fib.append(fib[-1] + fib[-2])
    return fib[:n]


@mcp.tool()
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32


@mcp.tool()
def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert a temperature from Fahrenheit to Celsius."""
    return (fahrenheit - 32) * 5 / 9


@mcp.tool()
def remainder(a: int, b: int) -> int:
    """Calculate the remainder when a is divided by b (a % b)."""
    if b == 0:
        raise ValueError("Divisor cannot be zero.")
    return a % b


if __name__ == "__main__":
    mcp.run()
