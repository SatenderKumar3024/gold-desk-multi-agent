# Gold Desk · XAUUSD

**[▶ Watch the interactive walkthrough](https://satenderkumar3024.github.io/gold-desk-multi-agent/)**

Follow one simulated gold price. Try a wide spread to see why the manager can decline a unanimous vote, or stale data to stop the run early.

```mermaid
flowchart LR
  A[Five feeds] --> B{Fresh?}
  B -->|Yes| C[Four analysts]
  B -->|Yes| D[Red team]
  B -->|No| E[Stop]
  C --> F[Portfolio manager]
  D --> F
  F --> G[Paper proposal or HOLD]
```

The self-contained [HTML tour](docs/index.html) replays recorded Python outputs. Open it offline in a browser or rebuild with `python -m tour.build` after changing the engine. The display groups feed checks for clarity.

[Portfolio manager](docs/portfolio.md) · Run `python -m src.agents.portfolio_manager` for a fresh offline proposal. Run `make test` for the tests.

Educational synthetic research only. No live orders or financial advice.
