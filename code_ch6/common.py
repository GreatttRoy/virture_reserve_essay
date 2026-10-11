"""Paths, provenance, progress, and explicit computation limits."""
from __future__ import annotations

import csv
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "outputs/results/ch6"
FIGURES = ROOT / "outputs/Figures/ch6"
LOGS = ROOT / "outputs/logs/ch6"
CONFIG = ROOT / "code_ch6/config.json"


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def exported_csv_matches(path, recorded_sha256):
    """Check solver-export bytes or the exact LF normalization performed by Git.

    csv.writer emits CRLF. A Git checkout can normalize each CRLF to LF; the
    reverse substitution must reconstruct the recorded original byte hash.
    No whitespace, numeric content or row ordering is otherwise ignored.
    """
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() == recorded_sha256:
        return True
    if b'\r' in raw:
        return False
    restored = raw.replace(b'\n', b'\r\n')
    return hashlib.sha256(restored).hexdigest() == recorded_sha256


def write_csv(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    fields = fields or (list(rows[0]) if rows else [])
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


class Progress:
    def __init__(self, total, stage):
        self.total, self.stage, self.done = total, stage, 0
        self.start = time.monotonic()
        print(f"[{stage}] 0/{total} 开始", flush=True)

    def step(self, current):
        self.done += 1
        n = int(20 * self.done / max(1, self.total))
        print(f"[{self.stage}] [{'#' * n}{'-' * (20-n)}] {self.done}/{self.total} {current} 用时={time.monotonic()-self.start:.1f}s", flush=True)


class Budget:
    def __init__(self, seconds=7200):
        self.started = time.monotonic()
        self.seconds = seconds

    def check(self, remaining, times):
        elapsed = time.monotonic() - self.started
        estimate = (sum(times) / len(times) * remaining) if times else 0.0
        if elapsed + estimate > self.seconds:
            raise RuntimeError(f"SERVER_MIGRATION_REQUIRED: 已用{elapsed:.1f}s，剩余预计{estimate:.1f}s，预算{self.seconds}s")
