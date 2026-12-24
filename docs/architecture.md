# Architecture and trust boundaries

The controller in [src/pipeline](../src/pipeline/__init__.py) owns each transition. The five workers share frozen observations but no mutable decisions. Their futures are gathered in a fixed order so scheduling cannot change the manager's inputs. The prompts describe simulated roles. Deterministic Python implements them without inference fees, model downloads or network calls.

![System](architecture/context.svg)

## Data and policy

The MCP registry is infrastructure. The fast path invokes the same functions in-process. Running with --stdio spawns a FastMCP server, initializes an SDK session and calls all five tools over local pipes. A failed transport never substitutes a successful mock. The client times out the stdio session after 25 seconds. The [official Python SDK](https://github.com/modelcontextprotocol/python-sdk) defines the transport.

The red-lines analyst has veto responsibilities and zero directional voting power. Gate 4 evaluates the same policy from the source snapshot even if the report is ignored. Changing a shared rule affects both evaluations. The separate arithmetic checker independently reconstructs odds, ATR and realized volatility.

## Execution and evidence

A paper order is an in-memory fill record. No network broker exists. Only settled orders update the simulated account. One run covers a single UTC date and a single position at a time. Orders stay open until the stop, target or 12-bar limit. While one is open, Gate 4 sees its exposure and rejects another. Every new invocation resets equity and weights.

Audit records contain the run inputs, requests, responses, derived reports, memo, independently calculated metrics, gates, decision and any settlement or reflection. Sequence numbers and SHA-256 link canonical JSON to the previous row. The file is opened exclusively, sealed, synced and marked read-only. Compare the terminal digest with an independently retained receipt to detect wholesale replacement. Owners can change local permissions. For regulated retention, archive externally under a write-once policy.

## Change boundaries

A production feed needs point-in-time observation and release metadata, instrument-specific units, contractual redistribution rights and dedicated freshness policies. The mock deliberately assumes synchronous snapshots. A production broker would additionally need duplicate suppression, reconciliation, margin checks, kill switches and separate human authorization. No setting activates such a broker here.
