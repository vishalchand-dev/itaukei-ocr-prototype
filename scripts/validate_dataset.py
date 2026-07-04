from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description="Validate a JSONL language corpus before model experiments.")
parser.add_argument("--corpus", default="data/corpus/itaukei_corpus.jsonl")
args = parser.parse_args()

path = Path(args.corpus)
if not path.exists():
    print(f"Corpus not found: {path}")
    raise SystemExit(1)

records = []
errors = []
for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
    if not line.strip():
        continue
    try:
        item = json.loads(line)
    except json.JSONDecodeError as exc:
        errors.append(f"Line {line_number}: invalid JSON ({exc.msg})")
        continue
    if not item.get("text", "").strip():
        errors.append(f"Line {line_number}: empty text")
    if item.get("review_status") != "approved":
        errors.append(f"Line {line_number}: review_status is not approved")
    records.append(item)

text_lengths = [len(item.get("text", "")) for item in records]
source_counts = Counter(item.get("source_id", "unknown") for item in records)
summary = {
    "corpus": str(path),
    "records": len(records),
    "characters": sum(text_lengths),
    "average_characters_per_record": round(sum(text_lengths) / len(text_lengths), 1) if text_lengths else 0,
    "unique_sources": len(source_counts),
    "validation_errors": errors,
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
if errors:
    raise SystemExit(1)
