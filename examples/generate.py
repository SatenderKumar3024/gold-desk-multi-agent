"""Build a synthetic intraday tape with a reversal, a spread shock and scheduled news."""

from datetime import datetime, UTC, timedelta
from pathlib import Path
import random
import json

rng = random.Random(3024)
t = datetime(2026, 1, 7, 10, tzinfo=UTC)
rows = []
price = 2640.0
for i in range(80):
    o = price
    price = round(o + (0.64 if i < 44 else -0.78) + rng.uniform(-1.2, 1.2), 2)
    b = dict(
        time=(t + timedelta(minutes=5 * i)).isoformat(),
        open=o,
        high=round(max(o, price) + 0.55, 2),
        low=round(min(o, price) - 0.5, 2),
        close=price,
        volume=rng.randint(200, 900),
    )
    rows.append(
        dict(
            spot=b,
            gc={
                **b,
                **{k: round(b[k] + 4, 2) for k in ("open", "high", "low", "close")},
                "volume": 2 * b["volume"],
            },
            dxy=round(104 - (price - 2640) * 0.02, 4),
            tips=round(2.1 - (price - 2640) * 0.003, 5),
            spread=0.9 if i == 35 else 0.2,
        )
    )
Path("data/sample/bars.json").write_text(json.dumps(rows, indent=2) + "\n")
