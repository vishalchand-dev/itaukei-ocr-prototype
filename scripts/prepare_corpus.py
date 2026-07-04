from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pacific_ocr.corpus.builder import build_corpus

parser = argparse.ArgumentParser(description="Build a JSONL corpus from human-reviewed text files.")
parser.add_argument("--review-status", default="approved")
parser.add_argument("--corrected-dir", default="data/corrected")
parser.add_argument("--review-log", default="data/manifests/review_log.csv")
parser.add_argument("--output", default="data/corpus/itaukei_corpus.jsonl")
args = parser.parse_args()

summary = build_corpus(
    review_status=args.review_status,
    corrected_dir=args.corrected_dir,
    review_log=args.review_log,
    output_path=args.output,
)
for key, value in summary.items():
    print(f"{key}: {value}")
