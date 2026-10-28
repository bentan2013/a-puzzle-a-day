"""Solver for the A-Puzzle-A-Day calendar puzzle (month + day + weekday)."""

from .solver import Solution, Solver, is_valid_solution, solve

__version__ = "1.0.0"

__all__ = ["Solution", "Solver", "__version__", "is_valid_solution", "solve"]
