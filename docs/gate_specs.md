# Gate reference

![Failure paths](architecture/gates.svg)

The first failure emits a stderr alert and JSONL reason, records HOLD and skips all later gates. A warning alone permits evaluation to continue.

| Gate | Pass example | Fail example |
|---|---|---|
| 0 · Data | All five envelopes aligned with 31 closed bars | Missing GLD, stale wire, malformed OHLC, future bar, or futures minus spot moving more than USD 2 within the window |
| 1 · Reports | Exactly five typed roles, each confidence ≥ 0.55 | Confidence 0.54 or missing role |
| 2 · Consensus | Verified 100% support and directional memo | 60% support below 70%, mismatched count or HOLD |
| 3 · Math | Net payoff ratio 1.707, matching fields and first-touch EV of USD 3.97 | Misstated size, ratio below 1.5, stop outside 1–3 ATR or nonpositive [first-touch EV](research/README.md) |
| 4 · Risk | 25 oz, planned stopped loss USD 76.77 and no breach | At index 36 CPI is 30 minutes away. Calendar blocks even with full agreement. |
| 5 · Execution | Paper mode with no approval required and nonempty fill | Missing required confirmation, rejected fill or any live request |

## Default limits

Block within 30 minutes on either side of a high-impact event, including endpoints. Warn out to 60 minutes. Other red lines warn at 80% and breach at 100% of their thresholds. Spread is 0.50 USD/oz, ATR/price 0.004, absolute one-bar DXY move 0.5%, real yield change 10 bp.

Limit size to 25 oz, planned stopped loss to 0.2% of equity, gross exposure to USD 85,000 and one-bar VaR to USD 350. Reject if a projected stopped loss reaches 2% of opening equity lost for the day or 5% below peak. Only one position may be open. A gap through the stop can exceed the planned budget. The broker does not guarantee a price.
