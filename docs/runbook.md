# Operator runbook

Use the repository root for all commands. Install from the lock file in the README. No environment file or internet connection is required at runtime.

- Run **make demo** for a single decision, or **make replay** for 49 decisions. Expected alerts in replay are policy outcomes. Inspect the final decision separately from the draft.
- Run **python -m src.pipeline --index 36** for an event blackout. No order should appear. Use **python -m src.pipeline --stdio** to exercise the SDK. If the server fails, check the active environment and installed lock, then examine the last request in the log.
- Set require_approval to true in settings.yaml. Type APPROVE exactly after reviewing the displayed draft. Any other entry prevents the fill. Keep live_enabled false. An enabled live flag fails closed even after approval.
- Set DESK_RUNS to a writable local directory. Keep the printed receipt separately. To verify the most recent file, run the code below. For independent verification, supply the saved digest as the second argument to verify.
- Run **python -m src.drills** to attack the desk on purpose. Any line marked FAIL means a control changed.
- Run **python -m src.observability.reconcile runs/FILE.jsonl --receipt DIGEST** to rebuild the profit from the log alone.
- To reproduce v0.1.0, set horizon to 1 and first_touch to false in config/first_touch.yaml.
- Run **python -m examples.dashboard** to rebuild the standalone viewer from a fresh default replay. Rebuild the tape with **python examples/generate.py** only in a clean checkout. Check the diff before committing.
- A failed audit write is an operational fault. Stop the run, retain incomplete logs, restore disk space and permissions, and replay in a new directory. A new replay starts a fresh simulated account.

```sh
python - <<'PY'
from pathlib import Path
from src.observability.audit import verify
import os
p = max(Path(os.getenv('DESK_RUNS','runs')).glob("*.jsonl"), key=lambda x: x.stat().st_mtime_ns)
print(p, verify(p))
PY
```

## Offline installation

On a connected host with the same OS, CPU and Python version, run **python -m pip download -r requirements.lock -d wheels**. Transfer the wheel directory and checkout. Install with **python -m pip install --no-index --find-links wheels -r requirements.lock**. Keep wheels outside version control.
