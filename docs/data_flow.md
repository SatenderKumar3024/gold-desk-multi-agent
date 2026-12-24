# Follow one decision

![Eight stages](architecture/flow.svg)

1. Generate 80 artificial five-minute bars using seed 3024. Bar 30 closes at 12:30 UTC on the fictional session date. The synthetic GC series is a basis reference only. Its fixed premium and DXY relationship are engineered and cannot establish an economic effect.
2. get_prices supplies spot and GC OHLCV plus spread. get_macro_series supplies aligned DXY and ten-year real yields, nominal Treasury yield and official buying. get_news supplies timestamped scored stories. get_calendar supplies CPI, NFP, PCE and FOMC. get_etf_flows supplies GLD net tonnes. Envelopes must match the requested tool and replay timestamp with healthy=true. Story age must be 0–300 seconds. Scheduled releases may occur later. The calendar is fictional.
3. Freeze the 31-bar window as Snapshot v1.0. Pass only role-specific views. DXY is an index level. Yield series use percentage points, so a change of 0.10 is ten basis points. See the [FRED real yield series definition](https://fred.stlouisfed.org/series/DFII10) for the intended concept. No historical FRED data is bundled.
4. Five workers analyze their inputs and emit schema-checked reports.
5. The manager resolves conflicts using historical accuracy and current confidence. A minority can lower agreement enough to force HOLD.
6. Reconstruct the bracket, probability vector and economics. A mismatch stops the pipeline. Then estimate which bracket line is touched first and stop if the average result after costs is not positive.
7. Enforce limits and approval. Gates 0–2 run as soon as their inputs exist. The remaining gates follow arithmetic validation in order.
8. Simulate entry at the decision close. Only after acceptance, read later bars one at a time. Resolve opening gaps first, then a stop before a target if both touched. If neither is touched within 12 bars, exit at that close. Charge full spread plus two slippage allowances. Update equity, drawdown and directional history for the next iteration.

Only the controller can reach the broker. A recorded BUY draft can end as HOLD. A rejected decision has no fill and contributes no training label. This selection effect biases observed accuracy. The replay assumes zero decision latency and no overnight positions.
