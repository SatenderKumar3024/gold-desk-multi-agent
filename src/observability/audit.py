"""Exclusive-create, hash-linked JSONL with an end marker and read-only local seal."""

from pathlib import Path
from uuid import uuid4
import hashlib
import json
import os


def encode(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(record):
    return hashlib.sha256(encode(record).encode()).hexdigest()


class Audit:
    def __init__(self, root=None):
        directory = Path(root or os.getenv("DESK_RUNS", "runs"))
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / (uuid4().hex + ".jsonl")
        self.file = self.path.open("x", encoding="utf-8")
        self.head = "0" * 64
        self.n = 0

    def __call__(self, event, data):
        row = dict(seq=self.n, prev=self.head, event=event, data=data)
        self.head = digest(row)
        self.file.write(encode(row | {"hash": self.head}) + "\n")
        self.file.flush()
        self.n += 1

    def __enter__(self):
        return self

    def __exit__(self, kind, value, tb):
        self("abort" if kind else "seal", self.n)
        os.fsync(self.file.fileno())
        self.file.close()
        self.path.chmod(0o444)


def verify(path, expected=None):
    head = "0" * 64
    rows = Path(path).read_text().splitlines()
    for i, line in enumerate(rows):
        row = json.loads(line)
        if (
            not isinstance(row, dict)
            or set(row) != {"seq", "prev", "hash", "event", "data"}
            or encode(row) != line
        ):
            raise ValueError("malformed audit record")
        if row["event"] in ("seal", "abort") and (
            i != len(rows) - 1 or row["data"] != i
        ):
            raise ValueError("unexpected terminal record")
        h = row.pop("hash")
        if row["seq"] != i or row["prev"] != head or digest(row) != h:
            raise ValueError("broken chain")
        head = h
    if (
        not rows
        or json.loads(rows[-1])["event"] != "seal"
        or (expected and expected != head)
    ):
        raise ValueError("unsealed or unexpected head")
    return head
