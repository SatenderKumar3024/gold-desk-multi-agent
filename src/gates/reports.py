"""Gate 1 enforces role identity, typed payload and minimum confidence."""

from src.schemas import Report, News, Red, Quant, Probability, Price

TYPES: dict[str, type[Report]] = dict(
    news_event=News,
    macro_redlines=Red,
    quant=Quant,
    probability=Probability,
    price_action=Price,
)


def check(reports, c):
    if reports.keys() != TYPES.keys():
        raise ValueError("incomplete desk")
    for name, cls in TYPES.items():
        r = cls.model_validate(reports[name].model_dump())
        if r.role != name or r.confidence < c.confidence:
            raise ValueError(name + " invalid identity or low confidence")
    return "all five contracts accepted"
