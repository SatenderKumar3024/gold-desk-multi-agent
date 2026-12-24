"""Construct reduced immutable inputs before dispatch to independent workers."""

from types import ModuleType
from concurrent.futures import ThreadPoolExecutor
from src.schemas import View, Lines, Factors, NewsView
from . import news_event, macro_redlines, quant, probability, price_action
from .base_agent import persona


def lines(s):
    return Lines(
        spot=s.prices.spot,
        gc=s.prices.gc,
        macro=s.macro,
        calendar=s.calendar,
        asof=s.asof,
        spread=s.prices.spread,
    )


def team(s, c):
    v = View(spot=s.prices.spot)
    tasks: list[tuple[ModuleType, *tuple[object, ...]]] = [
        (
            news_event,
            NewsView(
                asof=s.asof,
                news=s.news,
                calendar=s.calendar,
                buying_tonnes=s.macro.buying_tonnes,
                gld_tonnes=s.gld_tonnes,
            ),
            c.minutes,
        ),
        (macro_redlines, lines(s), c),
        (quant, Factors(spot=v.spot, macro=s.macro, gc=s.prices.gc)),
        (probability, v),
        (price_action, v),
    ]
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(mod.analyze, *args) for mod, *args in tasks]
        reports = [job.result() for job in futures]
    return {r.role: r for r in reports if persona(r.role)}
