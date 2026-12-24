# Gold Desk: a gated multi-agent trading desk for XAUUSD

**Offline research · Python 3.12 · MIT · v0.2.0**

Five analysts study a gold price. A manager drafts a trade. Six gates try to stop it. Every step is written to a sealed log.

**[Open the live dashboard](https://satenderkumar3024.github.io/gold-desk-multi-agent/desk.html)** · [Guided tour for beginners](https://satenderkumar3024.github.io/gold-desk-multi-agent/) · [Is the edge real?](docs/research/README.md) · [Attack drills](docs/drills.md)

![Gold Desk dashboard with the price window, six gates and first-touch odds](docs/desk.png)

> **Educational software, not financial advice.** All prices and trades are simulated. No real broker is connected. Nothing here shows that the desk would make money on real gold.

## The most useful thing it found

The desk tested its own promises and failed. Version 0.2.0 fixes the cause.

| Artificial market, 400 tapes each | Old memo promised | Trades earned | Trades before → after the new check |
|---|---:|---:|---:|
| No trend at all | +$1.58/oz | **−$0.48/oz** | 263 → 81 |
| Moves get undone | +$1.52/oz | **−$2.06/oz** | 59 → 0 |
| Long trends | +$2.55/oz | +$3.14/oz | 2,155 → 2,010 |

The old memo treated "the next bar usually rises" as "the target will be hit". Gate 3 now estimates which line is touched first, and believes a trend only after subtracting two standard errors. It is better, not perfect: [see the full results and limits](docs/research/README.md).

## Try it

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
make demo      # one decision
make replay    # 49 decisions
make drills    # attack the desk
make check     # every test
```

No API key is needed, and everything runs offline after installation. On Windows, activate with `.venv\Scripts\Activate.ps1` and run `python -m src.pipeline`, `python -m src.backtest` and `python -m src.drills`.

**See a veto:** `python -m src.pipeline --index 36`. All analysts agree on BUY, but CPI is 30 minutes away, so Gate 4 blocks the order.

## The six gates

| Gate | Question | Stops, for example |
|---|---|---|
| G0 | Are the feeds healthy and in agreement? | Stale data, or spot moving without futures |
| G1 | Are all five reports valid? | A missing role or low confidence |
| G2 | Do enough analysts agree? | A split vote, or a memo that misstates it |
| G3 | Is there still a profit after first-touch odds and costs? | A lucky-looking trend, or altered numbers |
| G4 | Is it inside the risk limits? | News, wide spread, a second open position |
| G5 | Is a paper order allowed? | Any live request, or a missing approval |

The first failure ends the decision with HOLD.

## Security

[22 attack drills](docs/drills.md) run in the tests. They cover fake prices, tools that pretend to be other tools, commands hidden in headlines, bribed analysts, forged memos and edited logs. Twenty-one are stopped or have no effect. One gap is documented and still open: spot and futures faked together.

Every run prints a receipt. Keep it, and you can later prove the log was not changed and rebuild the profit from it:

```sh
python -m src.observability.reconcile runs/FILE.jsonl --receipt DIGEST
```

## How it works

The analysts are plain Python rules, not language models. Data arrives through five MCP tools. The default route calls them in-process. `python -m src.pipeline --stdio` uses a real local MCP client and server and gives the same decision.

Read more: [one decision step by step](docs/data_flow.md) · [analysts](docs/agent_specs.md) · [gates and limits](docs/gate_specs.md) · [the maths](docs/math_validation.md) · [trust boundaries](docs/architecture.md) · [runbook](docs/runbook.md) · [notebook](notebooks/demo.ipynb)

Settings: [replay](config/settings.yaml) · [first touch](config/first_touch.yaml) · [red lines](config/redlines.yaml) · [risk](config/risk_limits.yaml) · [gates](config/gates.yaml)

## Diagrams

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
 E --> F["06 · Rebuild the economics and first-touch odds"]
 F --> G["07 · Apply risk limits and approvals"]
 G --> H["08 · Fill on paper and hold to stop, target or time limit"]
 H -. "Update future weights" .-> E
```

[Open SVG](docs/architecture/flow.svg)

</details>

<details>
<summary>Gate failure paths</summary>

```mermaid
%% Gold Desk gates
flowchart TD
 A{"G0 · Healthy, agreeing feeds?"} -->|Pass| B{"G1 · Valid reports?"}
 B -->|Pass| C{"G2 · Consensus?"}
 C -->|Pass| D{"G3 · First-touch profit?"}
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
 C --> L["research + drills · proof"]
```

[Open SVG](docs/architecture/tree.svg)

</details>

## Known limits

- All market data is artificial. The replay's four winning trades come from a trend built into the sample tape.
- First-touch odds treat bars as independent, which understates clustered volatility and gaps.
- With no trend, about one bad trade in three still passes Gate 3.

## Next

1. Test on licensed historical prices with real release times and holidays.
2. Add a second price vendor to close the known gap.
3. Send audit receipts to write-once storage.

The first version of the project is kept in [legacy](legacy/README.md). See the [changelog](CHANGELOG.md), [release checks](docs/release.md), [contributing guide](CONTRIBUTING.md) and [security policy](SECURITY.md). Licensed under [MIT](LICENSE).
