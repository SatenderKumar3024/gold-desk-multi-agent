"""Gate 3 recomputes the memo, then asks which line price would touch first."""

from src.validation.math_checks import validate
from src.validation.first_touch import estimate


def check(m, s, a, c, log):
    matched = validate(m, s, a, c, log)
    if not c.first_touch:
        return matched
    touch = estimate(m, s, c)
    log("first_touch", touch.model_dump())
    if touch.ev <= 0:
        raise ValueError(f"first-touch EV {touch.ev:.2f} USD/oz is not positive")
    return f"{matched}, first-touch EV {touch.ev:.2f} USD/oz"
