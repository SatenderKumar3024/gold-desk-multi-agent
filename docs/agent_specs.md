# Specialist contracts

Each analyst persona has 25 fictional years of experience. This wording has no numerical effect. Every report includes a role, BUY/SELL/HOLD vote, confidence in [0,1], rationale, sources and invalidations. Confidence is a heuristic.

| Worker and view | Calculation and outputs | Example at index 30 |
|---|---|---|
| News and events · NewsView | Clip mean wire score plus 0.01 per official tonne and 0.03 per GLD tonne to ±1. Emit events and symmetric high-impact windows. Rescore after revisions. | 0.60 + 0.03 + 0.036 = 0.666. CPI window starts 13:00 UTC. |
| Macro red lines · Lines | Compare event distance, spread, ATR fraction, DXY and real yield shocks against policy. Data outage aborts at G0. Refresh every bar. | CPI in 60 minutes gives WARNING. At 30 minutes it becomes BREACHED. |
| Quant · Factors | Eight-bar mean spot return minus half mean DXY return, a yield-change penalty and a basis proxy equal to relative GC premium divided by 288. Also return 30-bar sample volatility, dollar correlation and a two-sided exact binomial sign test excluding ties. | Alpha about 0.000266 per bar, BUY. A factor reversal invalidates it. |
| Probability · View | Start with one count per class. Classify successive close changes outside ±0.15 USD as up or down. Score each prediction before updating using the sum of three squared errors. Report clipped approximate 95% marginal bands. | Counts 25, 6, 2 give 75.76%, 18.18%, 6.06%. Reconsider after distribution shifts. |
| Price action · View | Six-bar momentum outside 0.25 ATR selects direction. Report 12-bar extrema, relative volume, fixed 13–16 UTC session proxy, bracket and ±0.10 ATR zones. | Entry 2658.39 with 1.5 ATR stop. A reversal invalidates the setup. |
| Manager · reports, spread, account and history | Combine the four directional votes. Include abstentions in total weight. Require a strict majority, configured agreement, chart alignment and greater probability on the winning side. | Four BUY votes give 100% support. If the chart votes SELL the manager holds. |

Accuracy weight is (correct + 2)/(settled + 4) times confidence. A 3-of-4 record and 0.8 confidence give 0.5. Gate 2 independently recounts support. The macro report is cited but excluded from the vote. Historical accuracy measures direction against the same flat band, independently of net profitability.

Trend probability is an illustrative score |p_up − p_down| with range complement. The normal bands use posterior standard deviation sqrt(p(1−p)/(n+1)). The Brier score measures forecast error, not calibration alone. Serial dependence undermines simple sign-test inference. The score coefficients, fixed UTC overlap and basis divisor are teaching assumptions, not fitted parameters or exchange rules.
