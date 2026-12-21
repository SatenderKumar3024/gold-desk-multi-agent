# Phase 02 · Portfolio manager

Run `python -m src.agents.portfolio_manager` from the checkout for a JSON memo
and sealed audit trail. Run `make test` for the suite. No orders are placed.

```mermaid
flowchart TD
  A[Validated snapshot] --> B[Four directional reports]
  A --> R[Red team]
  B --> C[Price candidate and agreement]
  C --> D[Scenario EV and risk]
  R --> E{Veto or failed limits?}
  D --> E
  E -->|Yes| H[HOLD · zero ounces]
  E -->|No| M[Paper proposal]
```

Use `evaluate(snapshot, account)` after G0. The lower-level `propose` assumes
reports and spread from the same validated snapshot. At least three of news,
quant, probability and price must agree with a directional price setup.
Confidence scales differ, so each gets one vote. Red breaches, missing red
checks, high news risk or spread above $1/oz block a proposal.

Phase 01 estimates hourly directions. For an illustrative scenario, a favorable
move pays the target distance, an adverse move loses the stop distance and a
flat move pays zero before costs. SELL reverses up and down. These frequencies
do not estimate actual barrier hits. EV in USD/oz equals win probability times
reward minus loss probability times risk minus one full spread on every outcome.
RR uses gross distances. Stop ATR divides stop distance by ATR.

Kelly is one quarter of the fraction maximizing expected log growth across
the three net payoffs normalized by stop loss including spread. Whole ounces
round down subject to the smallest of that allocation, 0.5% equity at risk,
remaining 2% daily loss budget and unlevered notional capacity. Exposure is
existing gross USD notional and daily loss is positive USD. Drawdown of 10%
blocks proposals. These are illustrative defaults. Existing positions' future
losses, gaps, slippage and fees are outside the model.

VaR95 is the nonnegative 95th percentile of proposed position loss in USD
under those discrete scenarios. HOLD retains candidate diagnostics and sets
size and VaR to zero. For neutral price bias the diagnostics use long orientation.
Independent authorization and execution belong downstream.
