# Change history

## 0.2.0 · 2026-12-24

### Fixed
- The memo's EV treated "the next bar rises" as "the target is hit". In 400 artificial markets with no trend it promised +$1.58 per ounce while trades earned −$0.48. Gate 3 now requires a positive first-touch EV. See the [study](docs/research/README.md).
- Orders closed after one bar, although the target is three ATR away. They now stay open until the stop, the target or a 12-bar limit.
- The guided tour's source links now point to the commit they describe.

### Added
- G0 stops the run when spot and futures disagree.
- G4 allows one open position and counts its exposure.
- 22 attack drills, including one known gap.
- Reconciliation that rebuilds every fill from the sealed log with separate code.
- A study across five artificial markets, with published numbers.
- Dashboard pages for the study and the drills, also published on GitHub Pages.

### Changed
- The default replay now has 4 longer trades instead of 20 one-bar trades. The v0.1.0 result (20 fills, USD 316.75) is still reproduced by a test.

## 0.1.0 · 2026-12-22

First offline research release. Includes five analysts, a portfolio manager, five MCP tools, six gates, deterministic replay, an interactive audit viewer and workflow checks. Live execution and live market providers are excluded.
