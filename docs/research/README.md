# Is the edge real?

Version 0.1.0 of the desk promised a profit on every trade it took. This study asks whether that promise was true.

**Short answer: no.** In artificial markets with no trend at all, the memo promised **+$1.58** per ounce. The trades earned **−$0.48**. The trading cost alone is $0.30.

## Why the memo was wrong

The probability analyst counts how often the *next bar* rises. The memo used that count as the chance that the *target* is reached before the stop. Those are different questions. The target is three ATR away, usually many bars later.

There is a second problem. The desk trades only when recent prices look strong. Some of that strength is always luck, so the window it learns from is flattering by design.

## What version 0.2.0 does

Gate 3 now plays the trade forward 1,000 times, using shuffled bars from the decision window, until the stop, the target or a one-hour limit is reached. It believes the recent drift only after subtracting two standard errors. If the average result after costs is not above zero, the order is blocked.

## How it was tested

- Five kinds of artificial market with known behaviour, 400 separate tapes each.
- Every tape ran through the real pipeline: five analysts, manager, six gates and settlement.
- The two-standard-error rule was chosen on seeds 1000 to 1149. A 100-tape pilot on seeds 5000 to 5099 gave too few trades in quiet markets, so the study was enlarged. The numbers below use seeds 20000 to 20399, which nothing had seen before. Nothing was tuned afterwards.
- Ranges are 95% intervals that resample whole tapes, because trades on one tape are related.

## Results, in USD per ounce after costs

| Market | First-touch check | Trades | Memo promised | First-touch forecast | Earned | 95% range |
|---|---|---:|---:|---:|---:|---|
| No trend | Off | 263 | +$1.58 | — | −$0.48 | −$0.73 to −$0.19 |
| No trend | On | 81 | +$1.80 | +$0.50 | −$0.28 | −$0.80 to +$0.21 |
| No trend, violent bars | Off | 81 | +$1.52 | — | −$0.22 | −$0.78 to +$0.34 |
| No trend, violent bars | On | 35 | +$1.66 | +$0.52 | −$0.14 | −$0.96 to +$0.64 |
| Moves get undone | Off | 59 | +$1.52 | — | −$2.06 | −$2.31 to −$1.76 |
| Moves get undone | On | 0 | — | — | — | — |
| Short trends | Off | 1,373 | +$2.23 | — | +$1.72 | +$1.53 to +$1.90 |
| Short trends | On | 1,045 | +$2.39 | +$1.70 | +$1.67 | +$1.47 to +$1.86 |
| Long trends | Off | 2,155 | +$2.55 | — | +$3.14 | +$3.03 to +$3.26 |
| Long trends | On | 2,010 | +$2.62 | +$2.60 | +$3.14 | +$3.01 to +$3.26 |

## What this shows

1. **The memo cannot tell skill from luck.** It promises about $1.50 or more in every market, including those with nothing to find.
2. **The new check removes most bad trades.** With no trend, trades fall from 263 to 81. Where moves get undone, all 59 losing trades disappear.
3. **It keeps the good ones.** In long trends, 2,010 of 2,155 trades remain.

## What it does not show

- **The check is not perfect.** With no trend it still lets 81 trades through and forecasts +$0.50 for them, while they earned −$0.28.
- **It is too cautious about targets in trends.** It forecast a 49% chance of reaching the target. The real figure was 75%.
- **It improves selection, not skill.** Where a trend exists, average earnings per trade did not change.
- **These markets are invented.** The trend markets contain a trend because the code puts one there. Nothing here is evidence that the desk would make money on real gold.

## Repeat it

```sh
python -m src.research                 # about eight minutes on two cores
python -m src.research --check revert  # one market, compared with results.json
```

The code is in [src/research](../../src/research) and the raw numbers are in [results.json](results.json).
