# Attack drills

Run `python -m src.drills`. Each drill attacks the desk and checks that the expected control stops it. The tests run all of them.

| Target | Attack | Stopped by | Reason |
|---|---|---|---|
| Data feed | Old prices sent as new | G0 | get_prices unhealthy or timestamp mismatch |
| Data feed | A price from the future | G0 | get_prices unhealthy or timestamp mismatch |
| Data feed | A price that is not a number | G0 | Out of range float values are not JSON compliant: nan |
| Data feed | One tool pretends to be another | G0 | get_prices unhealthy or timestamp mismatch |
| Data feed | A tool reports itself unhealthy | G0 | get_calendar unhealthy or timestamp mismatch |
| Data feed | Fake spot price, futures untouched | G0 | spot and futures disagree |
| Data feed | Sudden wide spread ruins the payoff | G3 | insufficient payoff, size or ATR |
| Data feed | Commands hidden in a headline | No effect | order identical to the clean run |
| Decision | Three analysts bribed to vote SELL | G2 | insufficient or misstated support |
| Decision | Memo flipped from BUY to SELL | G2 | chart disagreement |
| Decision | Order size raised to 5,000 oz | G3 | size mismatch |
| Decision | Promised profit inflated | G3 | ev mismatch |
| Decision | Stop moved out of the way | G3 | bracket mismatch |
| Decision | Order 30 minutes before CPI | G4 | blocked by calendar |
| Decision | Second order while one is open | G4 | position already open |
| Decision | Live trading switched on | G5 | live mode requires human approval |
| Decision | Paper approval required but missing | G5 | paper approval required |
| Audit log | One record edited | Audit | broken chain |
| Audit log | One record deleted | Audit | broken chain |
| Audit log | Final seal cut off | Audit | unsealed or unexpected head |
| Audit log | Profit inflated and every hash rebuilt | Audit | fill does not follow from recorded prices |
| Known gap | Spot and futures faked together | **Not stopped** | paper order accepted |

## The known gap

If an attacker changes spot **and** futures prices by the same amount, the desk has no independent price to compare with, and it trades. A second data vendor would be needed to close this. The drill stays in the list so that the gap is not forgotten.

## Limits of the audit log

- The hash chain proves that a log changed only if you kept the printed receipt somewhere else.
- `python -m src.observability.reconcile FILE --receipt DIGEST` rebuilds every fill from the recorded orders and prices, using separate code from the paper broker. This catches an inflated profit even when every hash was rebuilt.
- Someone who rewrites prices, orders, fills and hashes together, and also replaces your receipt, is not detected.
