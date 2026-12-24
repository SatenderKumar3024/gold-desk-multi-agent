# Gold Desk v0.2.0 · verification and publication

## Scope
This release provides the synthetic XAUUSD desk, local MCP server, typed analyst reports, risk controls and a reproducible replay. The original guided tour is preserved in docs/index.html. Run its engine from legacy/. The complete current workflow runs from the project root.

## Reproduce the review

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
make check
make demo
python -m src.pipeline --stdio
python -m src.pipeline --index 36
make replay
python -m examples.dashboard
git diff --exit-code -- examples/desk.html docs/desk.html
python -m src.drills
python -m src.research --check revert
```

The release tests cover the five tool calls, malformed envelopes, time alignment, per-role contracts, prior-only voting weights, independent economics, approval, vetoes, audit tampering, future-bar isolation and replay counts. The project has 45 current tests and 15 preserved walkthrough tests. The default replay has 4 trades. The v0.1.0 settings still give 20 fills. The event example must stop at G4. Negative cases deliberately print alerts.

## Maintainer commands

Use a GitHub CLI session authorized for the repository and a checkout of the published branch. The commands below apply the requested metadata and publish the reviewed commit. Verify that the branch still contains the intended code before publication.

```sh
set -eu
repo=SatenderKumar3024/gold-desk-multi-agent
gh auth status
gh repo edit "$repo" --description "Gold Desk | Offline XAUUSD research with five analysts, MCP, six deterministic gates and audited paper replay" --add-topic quant-trading,gold,xauusd,multi-agent,mcp,llm,algorithmic-trading
git fetch origin main
test "$(git rev-parse HEAD)" = "$(git rev-parse FETCH_HEAD)"
test -z "$(git status --porcelain)"
make check
gh release create v0.2.0 --repo "$repo" --target "$(git rev-parse HEAD)" --title "Gold Desk v0.2.0" --notes-file CHANGELOG.md
```

These commands never merge the branch or overwrite an existing tag. The LLM topic identifies the persona prompts and future adapter work. All current inference is deterministic Python.
