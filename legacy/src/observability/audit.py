"""Exclusive per-run JSONL, durable writes, linked hashes and final seal."""

import hashlib
import json
import os
import uuid
from pathlib import Path
from datetime import datetime, UTC


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, default=str)


def digest(row):
    return hashlib.sha256(encode(row).encode()).hexdigest()


class Audit:
    def __init__(self):
        root = Path(os.getenv("GOLD_RUNS", "runs"))
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / f"{uuid.uuid4().hex}.jsonl"
        self.handle = self.path.open("x")
        self.head = "genesis"

    def log(self, event, **data):
        row = dict(
            at=datetime.now(UTC).isoformat(), event=event, data=data, previous=self.head
        )
        self.head = digest(row)
        self.handle.write(encode(dict(row, hash=self.head)) + "\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())

    def close(self):
        self.log("seal")
        self.handle.close()
        self.path.chmod(0o444)


def verify(path):
    head = "genesis"
    event = None
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        h = row.pop("hash")
        if digest(row) != h or row["previous"] != head or event == "seal":
            raise ValueError("broken chain")
        event = row["event"]
        head = h
    if event != "seal":
        raise ValueError("missing seal")
    return head
