# Reproduce the memo

The validator works from raw bars and the account. Comparisons use absolute and relative tolerance 1e-8 for derived numbers. Exact entries and posterior values must match. All prices, gains and costs below are USD per troy ounce. Size is whole ounces.

| Check | Calculation | First decision |
|---|---|---|
| True range | Max of high minus low and both absolute gaps to prior close. Average 14 values. | ATR ≈ 1.84714 |
| Geometry | For sign +1 BUY or −1 SELL, L = sign × (entry − stop), G = sign × (target − entry). Require L = 1.5 ATR and G = 3 ATR. | L ≈ 2.77071, G ≈ 5.54143 |
| Probability consistency | Recount 30 moves plus three prior counts. Swap win and loss for SELL. Require win > loss and total 1. | BUY, win 25/33, loss 6/33, flat 2/33 |
| Costs | C = spread + 2 × slippage | 0.20 + 0.10 = 0.30 |
| Scenario EV | win × G − loss × L − C. Flat still pays friction. | 3.39429 per oz |
| Reward / risk | (G − C)/(L + C) | 1.70691 |
| Capped Kelly | Maximize weighted log growth over the three scenario payoffs, limited to 1%. | 1% cap |
| Position | Floor equity × min(0.002, Kelly)/(L + C), then cap at 25. | 65 before cap, 25 after |
| Planned loss | Size × (L + C) | USD 76.77 |
| Parametric VaR | 95th standard normal quantile × sample standard deviation of 30 simple returns × entry × size | USD 26.21 for one bar |

## First-touch check

After the table above matches, [first_touch.py](../src/validation/first_touch.py) answers a different question: which line is reached first?

1. Take the 30 bar-to-bar moves in the window, with each bar's worst and best point, signed toward the trade.
2. Let m be the mean move and e its standard error. Replace m with max(0, m − 2e).
3. Draw bars at random for up to 12 steps. The stop wins a tie. Repeat 1,000 times with a fixed seed.
4. EV = P(target) × G − P(stop) × L + average timed exit − C. Require EV > 0.

With no drift and no time limit, P(target) must equal L/(L + G). A test checks this. The draw treats bars as independent, so clustered volatility and gaps are understated. [The study](research/README.md) measures how honest the forecast is.

## The memo's scenario EV

**Interpretation matters.** Mapping direction to full bracket payoffs is a hypothetical stress scenario. Direction frequencies do not estimate target-before-stop probabilities. Kelly only optimizes the hypothetical payoffs. Let b = net reward/risk and d = C/(L+C). The manager solves win × b/(1+bf) − loss/(1−f) − flat × d/(1−df) = 0 by bisection, using zero for a nonpositive initial derivative. The validator clears denominators and solves the quadratic independently. Both enforce the cap before sizing. VaR assumes zero drift and Gaussian returns and excludes costs and gaps. It is not a maximum loss. With horizon 1 and first_touch false, the first v0.1.0 fill exits at 2659.66 and earns (2659.66 − 2658.39 − 0.30) × 25 = USD 24.25. By default the same order reaches its target at 2663.93 and earns (5.5414 − 0.30) × 25 = USD 131.04. Do not extrapolate fixture results to capital allocation.
