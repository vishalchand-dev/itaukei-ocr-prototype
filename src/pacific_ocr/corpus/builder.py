from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from pacific_ocr.config import resolve_project_path
from pacific_ocr.utils.files import ensure_dir


def _load_review_records(review_log: Path) -> dict[str, dict[str, str]]:
    if not review_log.exists():
        return {}
    with review_log.open("r", encoding="utf-8", newline="") as handle:
        return {row["file_name"]: row for row in csv.DictReader(handle) if row.get("file_name")}


def build_corpus(
    *,
    review_status: str = "approved",
    corrected_dir: str | Path = "data/corrected",
    review_log: str | Path = "data/manifests/review_log.csv",
    output_path: str | Path = "data/corpus/itaukei_corpus.jsonl",
) -> dict[str, object]:
    corrected_path = resolve_project_path(corrected_dir)
    review_log_path = resolve_project_path(review_log)
    output = resolve_project_path(output_path)
    ensure_dir(output.parent)

    records = _load_review_records(review_log_path)
    files = sorted(corrected_path.glob("*.txt"))
    included = 0
    excluded = 0

    with output.open("w", encoding="utf-8") as handle:
        for text_file in files:
            review = records.get(text_file.name, {})
            if review.get("review_status") != review_status:
                excluded += 1
                continue
            text = text_file.read_text(encoding="utf-8").strip()
            if not text:
                excluded += 1
                continue
            item = {
                "id": text_file.stem,
                "text": text,
                "language": "iTaukei",
                "source_id": review.get("source_id", "unknown"),
                "page_number": review.get("page_number", ""),
                "review_status": review.get("review_status", ""),
                "reviewer_initials": review.get("reviewer_initials", ""),
                "rights_status": review.get("rights_status", "not_recorded"),
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
            }
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            included += 1

    return {
        "output_path": str(output),
        "included_documents": included,
        "excluded_documents": excluded,
        "required_review_status": review_status,
        "review_log_found": review_log_path.exists(),
    }
