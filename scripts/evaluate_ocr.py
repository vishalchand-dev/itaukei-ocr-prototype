from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pacific_ocr.evaluation.metrics import character_error_rate, word_error_rate

parser = argparse.ArgumentParser(description="Calculate OCR character and word error rates.")
parser.add_argument("--reference", required=True, help="Human-corrected gold-standard text file.")
parser.add_argument("--hypothesis", required=True, help="OCR output text file.")
args = parser.parse_args()

reference = Path(args.reference).read_text(encoding="utf-8").strip()
hypothesis = Path(args.hypothesis).read_text(encoding="utf-8").strip()
cer = character_error_rate(reference, hypothesis)
wer = word_error_rate(reference, hypothesis)
result = {
    "character_error_rate": round(cer.error_rate, 4),
    "character_edits": cer.edit_distance,
    "reference_characters": cer.reference_units,
    "word_error_rate": round(wer.error_rate, 4),
    "word_edits": wer.edit_distance,
    "reference_words": wer.reference_units,
}
print(json.dumps(result, indent=2))
