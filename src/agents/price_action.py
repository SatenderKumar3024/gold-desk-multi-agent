"""Map recent structure into a symmetric long or short bracket."""

from statistics import mean
from src.schemas import View, Price
from .base_agent import direction


def atr(b):
    return mean(
        max(y.high, x.close) - min(y.low, x.close) for x, y in zip(b[-15:-1], b[-14:])
    )


def analyze(v: View) -> Price:
    b = v.spot
    a = atr(b)
    e = b[-1].close
    momentum = e - b[-7].close
    sign = 1 if momentum >= 0 else -1
    stop = e - sign * 1.5 * a
    target = e + sign * 3 * a
    volume = b[-1].volume / mean(x.volume for x in b[-12:])
    return Price(
        role="price_action",
        vote=direction(momentum, 0.25 * a),
        confidence=min(0.9, 0.55 + 0.1 * abs(momentum) / a),
        rationale=f"Six-bar change {momentum:.2f}, relative volume {volume:.2f}, {'NY overlap proxy' if 13 <= b[-1].time.hour < 16 else 'outside overlap'}",
        sources=("XAUUSD",),
        invalidation=(
            "Six-bar reversal",
            "Structure break",
        ),
        support=min(x.low for x in b[-12:]),
        resistance=max(x.high for x in b[-12:]),
        atr=a,
        entry=e,
        stop=stop,
        target=target,
        zones=tuple((x - 0.1 * a, x + 0.1 * a) for x in (e, stop, target)),
    )
