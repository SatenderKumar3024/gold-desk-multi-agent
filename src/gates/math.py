"""Gate 3 binds a memo to independently recomputed source metrics."""

from src.validation.math_checks import validate


def check(m, s, a, c, log):
    return validate(m, s, a, c, log)
