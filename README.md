# Gold Desk: Gated Multi-Agent Quantitative Trading System

**XAUUSD · Offline research · Python 3.12 · MIT · v0.1.0**

Why can a unanimous BUY end in HOLD? Run the same desk at 12:30 and 13:00 UTC. At the second timestamp, a fictional CPI release is 30 minutes away. Gate 4 blocks the order even though the analysts agree.

![Gold Desk showing five reports, the 31-bar price window and six passed gates](docs/desk.png)

**Educational software, not financial advice. Trading involves risk of capital loss.** All observations, analyst tenure and trades are simulated. No real broker is connected. The results demonstrate control flow and cannot establish profitability.

## Try it

The [original guided walkthrough](https://satenderkumar3024.github.io/gold-desk-multi-agent/) remains available. Its [source and tests](legacy/README.md) run from the legacy directory and use a separate synthetic scenario. The full six-gate implementation below runs from the repository root.

Open [the offline dashboard](examples/desk.html) locally after downloading the repository. Use Next or drag the slider through 49 decisions. Expand any analyst to read the exact typed report. The chart stops at the decision time. The next bar outcome is shown separately.

From the checkout root, use Python 3.12 and Make.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
make demo
python -m src.pipeline --index 36
make replay
make check
```

After installation, all commands run offline. Windows users can activate .venv with Scripts/Activate.ps1 and run python -m src.pipeline or python -m src.backtest. See [air-gapped setup and troubleshooting](docs/runbook.md).

| Default fixture | Result |
|---|---|
| Draft and final decision | Paper BUY, 25 oz at USD 2658.39/oz |
| Planned protection | Stop 2655.62, target 2663.93 |
| Model estimates | Scenario EV 3.39 USD/oz, net reward/risk 1.71, capped Kelly 1%, one-bar VaR 26.21 USD |
| Gate report | G0–G5 PASS, planned stopped loss USD 76.77 |
| Next bar | Time exit at 2659.66, simulated net USD 24.25 |
| Full replay | 49 decisions, 20 fills, 29 holds. Every run starts with USD 100,000. |

## How decisions move

MCP is infrastructure. Five independent Python analysts use deterministic rules, each with a fictional 25-year persona. The prompt files describe their responsibilities for future LLM experiments. No hosted model, token or API key is needed.

![System context](docs/architecture/context.svg)

The client requests prices, news, calendar, macro series and ETF flows. After feed checks, the orchestrator freezes a versioned snapshot and dispatches filtered views concurrently. News, quant, probability and chart reports vote. The red-lines specialist flags vetoes. The manager cites all five, weights prior directional accuracy by confidence and resolves conflicts. Code separately reconstructs the economics. A single failed gate ends evaluation with an alert. Only approved paper fills receive a next-bar outcome and update future weights.

Use **python -m src.pipeline --stdio** for a real local MCP client and FastMCP server backed by the same fixtures. The default in-process route avoids startup overhead. Synthetic GC futures supply a basis input only.

## Controls and verification

| File | Controls |
|---|---|
| [settings](config/settings.yaml) | Replay offset, freshness, manual approval and disabled live switch |
| [red lines](config/redlines.yaml) | Event window, spread, volatility, USD and real-yield shocks |
| [risk](config/risk_limits.yaml) | Slippage, position, Kelly cap, VaR, exposure, daily and peak losses |
| [gates](config/gates.yaml) | Confidence, consensus, payoff and ATR boundaries |

Set require_approval to true for per-order paper confirmation. Live mode always fails closed, including after approval. Audit files in runs/ are hash-linked and locally read-only. Preserve the printed digest elsewhere. See [trust boundaries](docs/architecture.md) and [math assumptions](docs/math_validation.md) before interpreting any output.

## Visual reference

See [data flow](docs/data_flow.md), [analyst examples](docs/agent_specs.md), [gate pass and failure cases](docs/gate_specs.md) and the [notebook](notebooks/demo.ipynb). Mermaid sources and SVG exports live in [docs/architecture](docs/architecture).

<details>
<summary>System context</summary>

```mermaid
%% Gold Desk context
flowchart TD
 A["XAUUSD + GC · OHLCV"] --> D["Five MCP tools"]
 B["DXY · yields · GLD · official buying"] --> D
 C["Wire + calendar"] --> D
 D --> E["Orchestrator · snapshot v1"]
 E --> F["News"]
 E --> G["Red lines"]
 E --> H["Quant"]
 E --> I["Odds"]
 E --> J["Price"]
 F & G & H & I & J --> K["Portfolio manager"]
 K --> L["Math + risk + execution checks"]
 L --> M["Paper broker"]
 M --> N["Settlement + learning"]
 N -.-> K
 E -.-> O["Audit trail"]
 L -.-> O
 style E fill:#124e66,color:#fff
 style K fill:#573997,color:#fff
 style M fill:#116754,color:#fff
```

[Open SVG](docs/architecture/context.svg)

</details>

<details>
<summary>Eight stages</summary>

```mermaid
%% Gold Desk flow
flowchart TD
 A["01 · Read closed bars and point-in-time context"] --> B["02 · Validate five MCP responses"]
 B --> C["03 · Freeze snapshot and filter views"]
 C --> D["04 · Produce five reports concurrently"]
 D --> E["05 · Resolve conflicts and draft memo"]
 E --> F["06 · Rebuild odds, levels and economics"]
 F --> G["07 · Apply risk limits and approvals"]
 G --> H["08 · Fill on paper and settle on the next bar"]
 H -. "Update future weights" .-> E
```

[Open SVG](docs/architecture/flow.svg)

</details>

<details>
<summary>Gate failure paths</summary>

```mermaid
%% Gold Desk gates
flowchart TD
 A{"G0 · Healthy feeds?"} -->|Pass| B{"G1 · Valid reports?"}
 B -->|Pass| C{"G2 · Consensus?"}
 C -->|Pass| D{"G3 · Economics?"}
 D -->|Pass| E{"G4 · Within limits?"}
 E -->|Pass| F{"G5 · Authorized paper fill?"}
 F -->|Pass| G["Record order"]
 A -->|Fail| X["HOLD · alert + audit"]
 B -->|Fail| X
 C -->|Fail| X
 D -->|Fail| X
 E -->|Fail| X
 F -->|Fail| X
 style G fill:#126047,color:#fff
 style X fill:#932e35,color:#fff
```

[Open SVG](docs/architecture/gates.svg)

</details>

<details>
<summary>Call sequence</summary>

```mermaid
%% Gold Desk sequence
sequenceDiagram
 participant M as MCP
 participant O as Controller
 participant A as Analysts
 participant P as Manager
 participant G as Gates
 O->>M: Fetch five tool results
 M-->>O: Timestamped data
 O->>G: G0 check
 O->>A: Concurrent isolated views
 A-->>O: Five typed reports
 O->>G: G1 check
 O->>P: Reports and prior accuracy
 P-->>O: Decision memo
 O->>G: G2 support, G3 recomputation, G4 limits
 alt All checks pass
 G->>G: G5 approval and paper execution
 G-->>O: Fill and reflect
 else First failure at any gate
 G-->>O: Stop, alert, record HOLD
 end
```

[Open SVG](docs/architecture/sequence.svg)

</details>

<details>
<summary>Layered components</summary>

```mermaid
%% Gold Desk layers
flowchart TD
 A["Data · adapters and time checks"] --> B["Cognitive · specialists and manager"]
 B --> C["Validation · contracts and arithmetic"]
 C --> D["Risk · constraints and vetoes"]
 D --> E["Execution · simulated fills"]
 A & B & C & D & E -.-> F["Observability · JSONL chain and alerts"]
 style F fill:#185a71,color:#fff
```

[Open SVG](docs/architecture/layers.svg)

</details>

<details>
<summary>Repository map</summary>

```mermaid
%% Gold Desk tree
flowchart TD
 A["gold-desk-multi-agent"] --> B["mcp_servers + data · fixtures"]
 A --> C["src · runtime"]
 A --> D["config + prompts · policy"]
 A --> E["tests + .github · verification"]
 A --> F["docs + examples + notebooks · guides"]
 C --> G["mcp_client + schemas + data · contracts"]
 C --> H["agents + pipeline · decisions"]
 C --> I["validation + gates + risk · safeguards"]
 C --> J["execution + backtest · replay"]
 C --> K["observability · evidence"]
```

[Open SVG](docs/architecture/tree.svg)

</details>

See the [release checks and maintainer commands](docs/release.md) for verification and publication.

## Roadmap

1. Add release-time vintages and holiday-aware sessions for licensed data.
2. Replace direction-to-bracket assumptions with calibrated first-touch outcomes and walk-forward holdouts.
3. Evaluate persistent paper ledgers and external write-once audit retention.

This release is licensed under [MIT](LICENSE). Read the [contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md).
